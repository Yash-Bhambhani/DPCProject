"""
Main Application Module for Multiplayer Tic-Tac-Toe
Integrates game logic, network communication, and UI.

=== SETUP INSTRUCTIONS ===
1. Requirements: Python 3.7+ with standard library (no pip installs needed)
2. Run: python main.py
3. Usage:
   - Host: Click "Create Game" -> Share the 8-digit code -> Wait for joiner
   - Client: Click "Join Game" -> Enter code and host IP -> Connect
4. Test: Run two instances (two terminals or computers on same network)

=== ARCHITECTURE ===
- game_logic.py: Core Tic-Tac-Toe rules, board state, validation
- network.py: TCP socket communication, room management, JSON protocol
- ui.py: Tkinter GUI with dashboard, waiting, and game screens
- main.py: Controller coordinating all modules

=== EXTENSIONS ===
- Add authentication: Extend NetworkManager with password validation
- Multiple games: Create GameRoomManager to handle multiple concurrent rooms
- Different games: Abstract TicTacToeBoard into GameBoard interface
- Replay system: Log moves and add replay functionality
- AI opponent: Implement minimax algorithm for single-player mode
- Matchmaking: Add server-side matchmaking instead of room codes

=== ASSUMPTIONS ===
- Localhost for testing (override with IP entry in join dialog)
- Port 5000 available (configurable in code)
- Single game per instance (can be extended)
- In-memory room registry (use DB for production)
"""

import tkinter as tk
from tkinter import messagebox
from typing import Optional
import logging
import sys

from game_logic import TicTacToeBoard
from network import NetworkManager
from ui import GameUI

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TicTacToeApp:
    """
    Main application controller.
    Coordinates game logic, network, and UI components.
    """
    
    def __init__(self, root: tk.Tk) -> None:
        """
        Initialize the application.
        
        Args:
            root (tk.Tk): Root Tkinter window
        """
        self.root = root
        self.game_board = TicTacToeBoard()
        self.network: Optional[NetworkManager] = None
        self.ui = GameUI(root)
        
        self.is_host = False
        self.my_player = None
        
        # Rematch state management
        # 0 = no rematch request, 1 = waiting for opponent response, 2 = both agreed (processing)
        self.rematch_state = 0
        self.game_over_dialog_shown = False
        
        # Set UI callbacks
        self.ui.set_callbacks(
            create_game=self.create_game,
            join_game=self.join_game,
            make_move=self.make_move,
            rematch=self.request_rematch,
            exit_game=self.exit_game
        )
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        logger.info("TicTacToeApp initialized")
    
    def create_game(self) -> None:
        """Create a new game as host."""
        try:
            self.is_host = True
            self.my_player = 'X'
            self.game_board.reset_board()
            
            # Initialize network as host
            self.network = NetworkManager(is_host=True, port=5000)
            self.network.set_message_callback(self.handle_network_message)
            self.network.set_disconnect_callback(self.handle_disconnect)
            
            room_code = self.network.start_host()
            self.ui.show_waiting_screen(room_code, is_host=True)
            
            logger.info(f"Game created with room code: {room_code}")
            
        except Exception as e:
            logger.error(f"Failed to create game: {e}")
            self.ui.show_error("Error", f"Failed to create game: {str(e)}")
    
    def join_game(self, room_code: str, host_ip: str) -> None:
        """
        Join an existing game as client.
        
        Args:
            room_code (str): Room code to join
            host_ip (str): Host IP address
        """
        try:
            self.is_host = False
            self.my_player = 'O'
            self.game_board.reset_board()
            
            # Initialize network as client
            self.network = NetworkManager(is_host=False, port=5000)
            self.network.set_message_callback(self.handle_network_message)
            self.network.set_disconnect_callback(self.handle_disconnect)
            
            self.ui.show_waiting_screen(room_code, is_host=False)
            
            # Attempt connection
            success = self.network.join_game(room_code, host_ip)
            
            if not success:
                self.ui.show_error(
                    "Connection Failed",
                    "Could not connect to the game.\nCheck the room code and IP address."
                )
                self.exit_game()
            else:
                logger.info(f"Joined game with code: {room_code}")
            
        except Exception as e:
            logger.error(f"Failed to join game: {e}")
            self.ui.show_error("Error", f"Failed to join game: {str(e)}")
            self.exit_game()
    
    def handle_network_message(self, message: dict) -> None:
        """
        Handle incoming network messages.
        
        Args:
            message (dict): Received message
        """
        msg_type = message.get('type')
        logger.info(f"Handling message type: {msg_type}")
        
        if msg_type == 'connected':
            # Opponent joined (host only)
            if self.my_player:
                player_sym = self.my_player
                self.root.after(0, lambda: self.ui.show_game_board(player_sym))
        
        elif msg_type == 'accept':
            # Join accepted (client only)
            if self.my_player:
                player_sym = self.my_player
                self.root.after(0, lambda: self.ui.show_game_board(player_sym))
        
        elif msg_type == 'move':
            # Opponent made a move
            row = message.get('row')
            col = message.get('col')
            player = message.get('player')
            
            if row is not None and col is not None and player:
                success = self.game_board.make_move(row, col, player)
                if success:
                    self.root.after(0, lambda: self.update_ui())
        
        elif msg_type == 'rematch_request':
            # Opponent wants rematch
            if self.rematch_state == 0:
                # No rematch in progress, show dialog
                def show_rematch_request():
                    if self.rematch_state == 2:
                        # Already processed, ignore
                        return
                    
                    result = messagebox.askyesno(
                        "Rematch Request",
                        "Your opponent wants a rematch. Accept?",
                        icon='question'
                    )
                    if result:
                        self.rematch_state = 2  # Both agreed
                        self.accept_rematch()
                    else:
                        self.rematch_state = 0  # Reset
                        if self.network:
                            self.network.send_message({"type": "rematch_declined"})
                        self.exit_game()
                
                # Schedule on main thread to avoid multiple dialogs
                self.root.after(0, show_rematch_request)
            elif self.rematch_state == 1:
                # We also requested rematch, both players want it
                self.rematch_state = 2  # Both agreed
                if self.network:
                    self.network.send_message({"type": "rematch_accept"})
                self.root.after(0, lambda: self.start_new_game())
        
        elif msg_type == 'rematch_accept':
            # Opponent accepted rematch
            if self.rematch_state == 1:
                self.rematch_state = 2  # Both agreed
                self.root.after(0, lambda: self.start_new_game())
        
        elif msg_type == 'rematch_declined':
            # Opponent declined rematch
            self.rematch_state = 0  # Reset
            def show_declined():
                self.ui.show_info("Rematch Declined", "Your opponent declined the rematch.")
                self.exit_game()
            self.root.after(0, show_declined)
    
    def handle_disconnect(self) -> None:
        """Handle opponent disconnection."""
        logger.warning("Opponent disconnected")
        self.root.after(0, lambda: self.ui.show_disconnected())
    
    def make_move(self, row: int, col: int) -> None:
        """
        Make a move on the board.
        
        Args:
            row (int): Row index
            col (int): Column index
        """
        try:
            if not self.my_player:
                logger.error("No player assigned")
                return
                
            success = self.game_board.make_move(row, col, self.my_player)
            
            if success:
                # Send move to opponent
                if self.network:
                    self.network.send_message({
                        "type": "move",
                        "row": row,
                        "col": col,
                        "player": self.my_player
                    })
                
                self.update_ui()
            else:
                logger.warning(f"Invalid move attempted: ({row}, {col})")
                
        except Exception as e:
            logger.error(f"Error making move: {e}")
    
    def update_ui(self) -> None:
        """Update UI with current game state."""
        board_state = self.game_board.get_board_state()
        current_player = self.game_board.current_player
        
        self.ui.update_board(board_state, current_player)
        
        # Check for game over
        if self.game_board.game_over and not self.game_over_dialog_shown:
            self.game_over_dialog_shown = True
            winner = self.game_board.winner
            is_draw = (winner is None)
            self.ui.show_game_over(winner, is_draw)
    
    def request_rematch(self) -> None:
        """Request a rematch with opponent."""
        if self.rematch_state != 0:
            # Already in rematch process
            logger.warning("Rematch already in progress")
            return
        
        self.rematch_state = 1  # Waiting for opponent
        if self.network:
            self.network.send_message({"type": "rematch_request"})
            logger.info("Rematch requested")
    
    def accept_rematch(self) -> None:
        """Accept rematch request from opponent."""
        if self.network:
            self.network.send_message({"type": "rematch_accept"})
            self.start_new_game()
    
    def start_new_game(self) -> None:
        """Start a new game (rematch)."""
        self.game_board.reset_board()
        self.rematch_state = 0  # Reset rematch state
        self.game_over_dialog_shown = False  # Reset dialog flag
        if self.my_player:
            self.ui.show_game_board(self.my_player)
        logger.info("New game started (rematch)")
    
    def exit_game(self) -> None:
        """Exit current game and return to dashboard."""
        if self.network:
            self.network.close()
            self.network = None
        
        self.game_board.reset_board()
        self.rematch_state = 0  # Reset rematch state
        self.game_over_dialog_shown = False  # Reset dialog flag
        self.is_host = False
        self.my_player = None
        
        # Return to dashboard - ensure we're on the main thread
        self.root.after(0, lambda: self.ui._show_dashboard())
        logger.info("Exited game")
    
    def on_closing(self) -> None:
        """Handle application close event."""
        logger.info("Application closing")
        if self.network:
            self.network.close()
        self.root.destroy()
        sys.exit(0)


def main():
    """Main entry point for the application."""
    try:
        root = tk.Tk()
        app = TicTacToeApp(root)
        
        logger.info("Application started")
        logger.info("=" * 50)
        logger.info("Multiplayer Tic-Tac-Toe")
        logger.info("Create a game or join with an 8-digit room code")
        logger.info("=" * 50)
        
        root.mainloop()
        
    except Exception as e:
        logger.critical(f"Application crashed: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
