"""
UI Module for Multiplayer Tic-Tac-Toe
Provides a clean, intuitive graphical interface using Tkinter.
Handles user interactions, board rendering, and real-time updates.
"""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional, Callable, Tuple
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class GameUI:
    """
    Main UI class for the Tic-Tac-Toe game.
    Manages dashboard, game board, and all user interactions.
    """
    
    def __init__(self, root: tk.Tk) -> None:
        """
        Initialize the game UI.
        
        Args:
            root (tk.Tk): Root Tkinter window
        """
        self.root = root
        self.root.title("Multiplayer Tic-Tac-Toe")
        self.root.geometry("450x550")
        self.root.resizable(False, False)
        self.root.configure(bg='#2C3E50')
        
        # Callbacks
        self.create_game_callback: Optional[Callable] = None
        self.join_game_callback: Optional[Callable] = None
        self.make_move_callback: Optional[Callable] = None
        self.rematch_callback: Optional[Callable] = None
        self.exit_callback: Optional[Callable] = None
        
        # UI state
        self.current_screen = "dashboard"
        self.player_symbol: Optional[str] = None
        self.board_buttons: list = []
        self.is_my_turn = False
        
        # Colors
        self.bg_color = '#2C3E50'
        self.button_color = '#3498DB'
        self.button_hover = '#2980B9'
        self.x_color = '#E74C3C'
        self.o_color = '#2ECC71'
        self.board_bg = '#ECF0F1'
        
        logger.info("GameUI initialized")
        self._show_dashboard()
    
    def set_callbacks(self, 
                     create_game: Callable,
                     join_game: Callable,
                     make_move: Callable,
                     rematch: Callable,
                     exit_game: Callable) -> None:
        """Set all callback functions for user actions."""
        self.create_game_callback = create_game
        self.join_game_callback = join_game
        self.make_move_callback = make_move
        self.rematch_callback = rematch
        self.exit_callback = exit_game
    
    def _clear_window(self) -> None:
        """Clear all widgets from the window."""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def _show_dashboard(self) -> None:
        """Display the main dashboard with Create/Join options."""
        self._clear_window()
        self.current_screen = "dashboard"
        
        # Title
        title_frame = tk.Frame(self.root, bg=self.bg_color)
        title_frame.pack(pady=40)
        
        title = tk.Label(
            title_frame,
            text="Multiplayer\nTic-Tac-Toe",
            font=('Segoe UI', 32, 'bold'),
            fg='white',
            bg=self.bg_color
        )
        title.pack()
        
        subtitle = tk.Label(
            title_frame,
            text="Play with friends over the network",
            font=('Segoe UI', 11),
            fg='#BDC3C7',
            bg=self.bg_color
        )
        subtitle.pack(pady=10)
        
        # Buttons
        button_frame = tk.Frame(self.root, bg=self.bg_color)
        button_frame.pack(pady=30)
        
        create_btn = tk.Button(
            button_frame,
            text="Create Game",
            font=('Segoe UI', 14, 'bold'),
            bg=self.button_color,
            fg='white',
            width=18,
            height=2,
            relief=tk.FLAT,
            cursor='hand2',
            command=self._on_create_game
        )
        create_btn.pack(pady=10)
        create_btn.bind('<Enter>', lambda e: create_btn.config(bg=self.button_hover))
        create_btn.bind('<Leave>', lambda e: create_btn.config(bg=self.button_color))
        
        join_btn = tk.Button(
            button_frame,
            text="Join Game",
            font=('Segoe UI', 14, 'bold'),
            bg='#27AE60',
            fg='white',
            width=18,
            height=2,
            relief=tk.FLAT,
            cursor='hand2',
            command=self._on_join_game
        )
        join_btn.pack(pady=10)
        join_btn.bind('<Enter>', lambda e: join_btn.config(bg='#229954'))
        join_btn.bind('<Leave>', lambda e: join_btn.config(bg='#27AE60'))
        
        # Instructions
        instructions = tk.Label(
            self.root,
            text="Create a game to host or join using an 8-digit room code",
            font=('Segoe UI', 9),
            fg='#95A5A6',
            bg=self.bg_color,
            wraplength=350
        )
        instructions.pack(pady=20)
        
        logger.info("Dashboard displayed")
    
    def _on_create_game(self) -> None:
        """Handle Create Game button click."""
        if self.create_game_callback:
            self.create_game_callback()
    
    def _on_join_game(self) -> None:
        """Handle Join Game button click - show input dialog."""
        self._show_join_dialog()
    
    def _show_join_dialog(self) -> None:
        """Display dialog for entering room code."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Join Game")
        dialog.geometry("350x200")
        dialog.configure(bg=self.bg_color)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (350 // 2)
        y = (dialog.winfo_screenheight() // 2) - (200 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(
            dialog,
            text="Enter 8-Digit Room Code",
            font=('Segoe UI', 14, 'bold'),
            fg='white',
            bg=self.bg_color
        ).pack(pady=20)
        
        code_entry = tk.Entry(
            dialog,
            font=('Segoe UI', 14),
            width=15,
            justify='center'
        )
        code_entry.pack(pady=10)
        code_entry.focus()
        
        # IP entry (optional - defaults to localhost)
        ip_frame = tk.Frame(dialog, bg=self.bg_color)
        ip_frame.pack(pady=5)
        
        tk.Label(
            ip_frame,
            text="Host IP (optional):",
            font=('Segoe UI', 9),
            fg='#BDC3C7',
            bg=self.bg_color
        ).pack(side=tk.LEFT, padx=5)
        
        ip_entry = tk.Entry(
            ip_frame,
            font=('Segoe UI', 9),
            width=15
        )
        ip_entry.insert(0, "127.0.0.1")
        ip_entry.pack(side=tk.LEFT)
        
        def submit():
            code = code_entry.get().strip().upper()
            host_ip = ip_entry.get().strip() or "127.0.0.1"
            
            if len(code) != 8:
                messagebox.showerror("Invalid Code", "Room code must be exactly 8 characters!")
                return
            
            dialog.destroy()
            if self.join_game_callback:
                self.join_game_callback(code, host_ip)
        
        tk.Button(
            dialog,
            text="Join",
            font=('Segoe UI', 12, 'bold'),
            bg='#27AE60',
            fg='white',
            width=12,
            relief=tk.FLAT,
            cursor='hand2',
            command=submit
        ).pack(pady=15)
        
        code_entry.bind('<Return>', lambda e: submit())
    
    def show_waiting_screen(self, room_code: str, is_host: bool) -> None:
        """
        Display waiting screen while waiting for opponent.
        
        Args:
            room_code (str): Room code to display
            is_host (bool): Whether this player is hosting
        """
        self._clear_window()
        self.current_screen = "waiting"
        
        frame = tk.Frame(self.root, bg=self.bg_color)
        frame.pack(expand=True)
        
        if is_host:
            tk.Label(
                frame,
                text="Waiting for Player to Join...",
                font=('Segoe UI', 18, 'bold'),
                fg='white',
                bg=self.bg_color
            ).pack(pady=20)
            
            tk.Label(
                frame,
                text="Share this room code:",
                font=('Segoe UI', 12),
                fg='#BDC3C7',
                bg=self.bg_color
            ).pack(pady=10)
            
            code_frame = tk.Frame(frame, bg='white', padx=20, pady=15)
            code_frame.pack(pady=10)
            
            tk.Label(
                code_frame,
                text=room_code,
                font=('Courier New', 24, 'bold'),
                fg=self.button_color,
                bg='white'
            ).pack()
        else:
            tk.Label(
                frame,
                text="Connecting to Game...",
                font=('Segoe UI', 18, 'bold'),
                fg='white',
                bg=self.bg_color
            ).pack(pady=20)
            
            tk.Label(
                frame,
                text=f"Room Code: {room_code}",
                font=('Segoe UI', 14),
                fg='#BDC3C7',
                bg=self.bg_color
            ).pack(pady=10)
        
        # Cancel button
        tk.Button(
            frame,
            text="Cancel",
            font=('Segoe UI', 10),
            bg='#E74C3C',
            fg='white',
            width=12,
            relief=tk.FLAT,
            cursor='hand2',
            command=self._on_cancel
        ).pack(pady=30)
        
        logger.info(f"Waiting screen displayed (host={is_host}, code={room_code})")
    
    def show_game_board(self, player_symbol: str) -> None:
        """
        Display the game board.
        
        Args:
            player_symbol (str): This player's symbol ('X' or 'O')
        """
        self._clear_window()
        self.current_screen = "game"
        self.player_symbol = player_symbol
        self.is_my_turn = (player_symbol == 'X')  # X starts first
        
        # Header
        header = tk.Frame(self.root, bg=self.bg_color)
        header.pack(pady=15)
        
        self.status_label = tk.Label(
            header,
            text=f"You are Player {player_symbol}",
            font=('Segoe UI', 14, 'bold'),
            fg='white',
            bg=self.bg_color
        )
        self.status_label.pack()
        
        self.turn_label = tk.Label(
            header,
            text="Your turn!" if self.is_my_turn else "Opponent's turn...",
            font=('Segoe UI', 11),
            fg='#F39C12' if self.is_my_turn else '#95A5A6',
            bg=self.bg_color
        )
        self.turn_label.pack(pady=5)
        
        # Board with fixed size for consistent appearance
        board_container = tk.Frame(self.root, bg=self.bg_color)
        board_container.pack(pady=10)
        
        board_frame = tk.Frame(board_container, bg=self.board_bg, padx=15, pady=15)
        board_frame.pack()
        
        self.board_buttons = []
        # Use fixed pixel-based button size for uniform appearance
        for row in range(3):
            button_row = []
            for col in range(3):
                btn = tk.Button(
                    board_frame,
                    text='',
                    font=('Segoe UI', 36, 'bold'),
                    bg='white',
                    fg=self.bg_color,
                    relief=tk.RAISED,
                    cursor='hand2',
                    bd=3,
                    command=lambda r=row, c=col: self._on_cell_click(r, c)
                )
                # Configure button with fixed pixel size
                btn.grid(row=row, column=col, padx=3, pady=3, ipadx=20, ipady=20)
                button_row.append(btn)
            self.board_buttons.append(button_row)
        
        # Make grid cells uniform size
        for i in range(3):
            board_frame.grid_rowconfigure(i, weight=1, uniform="row")
            board_frame.grid_columnconfigure(i, weight=1, uniform="col")
        
        self._update_board_state()
        
        logger.info(f"Game board displayed (player={player_symbol})")
    
    def _on_cell_click(self, row: int, col: int) -> None:
        """
        Handle cell click event.
        
        Args:
            row (int): Row index
            col (int): Column index
        """
        if not self.is_my_turn:
            messagebox.showwarning("Not Your Turn", "Please wait for your turn!")
            return
        
        if self.make_move_callback:
            self.make_move_callback(row, col)
    
    def update_board(self, board_state: list, current_player: str) -> None:
        """
        Update the board display with new state.
        
        Args:
            board_state (list): 3x3 board state
            current_player (str): Current player's turn
        """
        self.is_my_turn = (current_player == self.player_symbol)
        
        # Update turn label
        if hasattr(self, 'turn_label'):
            self.turn_label.config(
                text="Your turn!" if self.is_my_turn else "Opponent's turn...",
                fg='#F39C12' if self.is_my_turn else '#95A5A6'
            )
        
        # Update board cells
        for row in range(3):
            for col in range(3):
                cell = board_state[row][col]
                btn = self.board_buttons[row][col]
                btn.config(text=cell)
                
                if cell == 'X':
                    btn.config(fg=self.x_color, state=tk.DISABLED)
                elif cell == 'O':
                    btn.config(fg=self.o_color, state=tk.DISABLED)
                else:
                    btn.config(fg=self.bg_color, state=tk.NORMAL if self.is_my_turn else tk.DISABLED)
    
    def _update_board_state(self) -> None:
        """Update button states based on turn."""
        for row in self.board_buttons:
            for btn in row:
                if btn['text'] == '':
                    btn.config(state=tk.NORMAL if self.is_my_turn else tk.DISABLED)
    
    def show_game_over(self, winner: Optional[str], is_draw: bool) -> None:
        """
        Display game over message.
        
        Args:
            winner (Optional[str]): Winner symbol or None
            is_draw (bool): Whether game ended in draw
        """
        if is_draw:
            message = "Game Over - It's a Draw!"
            title = "Draw"
        elif winner == self.player_symbol:
            message = "Congratulations! You Win! 🎉"
            title = "You Win!"
        else:
            message = "Game Over - You Lost"
            title = "You Lost"
        
        # Disable all buttons
        for row in self.board_buttons:
            for btn in row:
                btn.config(state=tk.DISABLED)
        
        # Update status
        if hasattr(self, 'status_label'):
            self.status_label.config(text=message, fg='#F39C12')
        
        # Show dialog with options (store reference to prevent multiple dialogs)
        self.root.after(100, lambda: self._show_rematch_dialog(title, message))
    
    def _show_rematch_dialog(self, title: str, message: str) -> None:
        """
        Show rematch dialog (internal method to be called from main thread).
        
        Args:
            title (str): Dialog title
            message (str): Game over message
        """
        result = messagebox.askyesno(
            title,
            f"{message}\n\nWould you like a rematch?",
            icon='question'
        )
        
        if result:
            # Show waiting message
            self.show_waiting_for_rematch()
            if self.rematch_callback:
                self.rematch_callback()
        else:
            if self.exit_callback:
                self.exit_callback()
    
    def show_waiting_for_rematch(self) -> None:
        """Display waiting screen while waiting for opponent's rematch response."""
        if hasattr(self, 'status_label'):
            self.status_label.config(
                text="Waiting for opponent's response...",
                fg='#F39C12'
            )
        if hasattr(self, 'turn_label'):
            self.turn_label.config(
                text="Rematch request sent",
                fg='#95A5A6'
            )
    
    def show_error(self, title: str, message: str) -> None:
        """
        Display error message.
        
        Args:
            title (str): Error title
            message (str): Error message
        """
        messagebox.showerror(title, message)
        logger.error(f"Error shown: {title} - {message}")
    
    def show_info(self, title: str, message: str) -> None:
        """
        Display info message.
        
        Args:
            title (str): Info title
            message (str): Info message
        """
        messagebox.showinfo(title, message)
        logger.info(f"Info shown: {title} - {message}")
    
    def _on_cancel(self) -> None:
        """Handle cancel button in waiting screen."""
        if self.exit_callback:
            self.exit_callback()
        self._show_dashboard()
    
    def show_disconnected(self) -> None:
        """Display disconnection message."""
        messagebox.showwarning(
            "Disconnected",
            "Your opponent has disconnected.\nReturning to dashboard."
        )
        self._show_dashboard()
