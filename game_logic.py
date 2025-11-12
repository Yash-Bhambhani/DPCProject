"""
Game Logic Module for Tic-Tac-Toe
Handles board state, move validation, and win detection.
Follows PEP 8 with comprehensive docstrings and type hints.
"""

from typing import List, Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class TicTacToeBoard:
    """
    Encapsulates the core game logic for Tic-Tac-Toe.
    
    Attributes:
        board (List[List[str]]): 3x3 grid representing the game state
        current_player (str): Current player ('X' or 'O')
        winner (Optional[str]): Winner of the game or None
        game_over (bool): Whether the game has ended
    """
    
    def __init__(self) -> None:
        """Initialize an empty 3x3 board with X as the starting player."""
        self.board: List[List[str]] = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player: str = 'X'
        self.winner: Optional[str] = None
        self.game_over: bool = False
        logger.info("TicTacToeBoard initialized")
    
    def make_move(self, row: int, col: int, player: str) -> bool:
        """
        Attempt to make a move on the board.
        
        Args:
            row (int): Row index (0-2)
            col (int): Column index (0-2)
            player (str): Player making the move ('X' or 'O')
        
        Returns:
            bool: True if move was valid and executed, False otherwise
        
        Raises:
            ValueError: If indices are out of bounds
        """
        try:
            if not (0 <= row < 3 and 0 <= col < 3):
                raise ValueError(f"Invalid position: ({row}, {col})")
            
            if self.game_over:
                logger.warning(f"Attempted move after game over: ({row}, {col})")
                return False
            
            if self.board[row][col] != ' ':
                logger.warning(f"Cell ({row}, {col}) already occupied")
                return False
            
            if player != self.current_player:
                logger.warning(f"Wrong player turn. Expected {self.current_player}, got {player}")
                return False
            
            self.board[row][col] = player
            logger.info(f"Player {player} moved to ({row}, {col})")
            
            # Check for winner or draw
            if self.check_winner():
                self.winner = player
                self.game_over = True
                logger.info(f"Player {player} wins!")
            elif self.is_full():
                self.game_over = True
                logger.info("Game ended in a draw")
            else:
                self.current_player = 'O' if player == 'X' else 'X'
            
            return True
            
        except (ValueError, IndexError) as e:
            logger.error(f"Error making move: {e}")
            return False
    
    def check_winner(self) -> bool:
        """
        Check if there's a winner on the current board.
        
        Returns:
            bool: True if there's a winner, False otherwise
        """
        # Check rows
        for row in self.board:
            if row[0] == row[1] == row[2] != ' ':
                return True
        
        # Check columns
        for col in range(3):
            if self.board[0][col] == self.board[1][col] == self.board[2][col] != ' ':
                return True
        
        # Check diagonals
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != ' ':
            return True
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != ' ':
            return True
        
        return False
    
    def is_full(self) -> bool:
        """
        Check if the board is completely filled.
        
        Returns:
            bool: True if no empty cells remain, False otherwise
        """
        return all(cell != ' ' for row in self.board for cell in row)
    
    def reset_board(self) -> None:
        """Reset the board to initial empty state."""
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.winner = None
        self.game_over = False
        logger.info("Board reset")
    
    def get_board_state(self) -> List[List[str]]:
        """
        Get a copy of the current board state.
        
        Returns:
            List[List[str]]: Deep copy of the board
        """
        return [row[:] for row in self.board]
    
    def set_board_state(self, board_state: List[List[str]], current_player: str) -> None:
        """
        Set the board to a specific state (for synchronization).
        
        Args:
            board_state (List[List[str]]): New board state
            current_player (str): Current player
        """
        if len(board_state) != 3 or any(len(row) != 3 for row in board_state):
            raise ValueError("Invalid board state dimensions")
        
        self.board = [row[:] for row in board_state]
        self.current_player = current_player
        
        # Update game status
        if self.check_winner():
            self.game_over = True
            # Determine winner
            for row in range(3):
                for col in range(3):
                    if board_state[row][col] != ' ':
                        potential_winner = board_state[row][col]
                        break
        elif self.is_full():
            self.game_over = True
        
        logger.info(f"Board state updated, current player: {current_player}")
