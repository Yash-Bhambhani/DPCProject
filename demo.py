"""
Example Usage and Demo Script
Demonstrates how to use the Tic-Tac-Toe modules programmatically.
"""

from game_logic import TicTacToeBoard


def demo_basic_game():
    """Demonstrate a basic game with console output."""
    print("=" * 50)
    print("Demo: Basic Tic-Tac-Toe Game")
    print("=" * 50)
    
    board = TicTacToeBoard()
    
    def print_board():
        """Print the current board state."""
        print("\nCurrent Board:")
        print("  0   1   2")
        for i, row in enumerate(board.board):
            print(f"{i} {' | '.join(cell if cell != ' ' else ' ' for cell in row)}")
            if i < 2:
                print("  " + "-" * 11)
        print()
    
    # Simulate a game
    moves = [
        (0, 0, 'X', "X moves to top-left"),
        (1, 0, 'O', "O moves to middle-left"),
        (0, 1, 'X', "X moves to top-center"),
        (1, 1, 'O', "O moves to center"),
        (0, 2, 'X', "X moves to top-right - X WINS!"),
    ]
    
    print("\nStarting game...\n")
    print_board()
    
    for row, col, player, description in moves:
        print(f"{description}")
        success = board.make_move(row, col, player)
        
        if success:
            print_board()
            
            if board.game_over:
                if board.winner:
                    print(f"🎉 Game Over! Player {board.winner} wins!")
                else:
                    print("🤝 Game Over! It's a draw!")
                break
        else:
            print(f"❌ Invalid move: ({row}, {col})")
    
    print("\n" + "=" * 50 + "\n")


def demo_draw_game():
    """Demonstrate a game that ends in a draw."""
    print("=" * 50)
    print("Demo: Draw Game")
    print("=" * 50)
    
    board = TicTacToeBoard()
    
    # Moves that result in a draw
    moves = [
        (0, 0, 'X'), (0, 1, 'O'), (0, 2, 'X'),
        (1, 1, 'X'), (1, 0, 'O'), (1, 2, 'O'),
        (2, 1, 'X'), (2, 0, 'O'), (2, 2, 'X'),
    ]
    
    print("\nPlaying game that will end in draw...\n")
    
    for row, col, player in moves:
        board.make_move(row, col, player)
    
    print("Final Board:")
    print("  0   1   2")
    for i, row in enumerate(board.board):
        print(f"{i} {' | '.join(cell for cell in row)}")
        if i < 2:
            print("  " + "-" * 11)
    
    print(f"\n🤝 Game ended in a draw: {board.game_over and not board.winner}\n")
    print("=" * 50 + "\n")


def demo_error_handling():
    """Demonstrate error handling."""
    print("=" * 50)
    print("Demo: Error Handling")
    print("=" * 50)
    
    board = TicTacToeBoard()
    
    print("\n1. Attempting move on occupied cell:")
    board.make_move(0, 0, 'X')
    result = board.make_move(0, 0, 'O')
    print(f"   Result: {result} (Expected: False)")
    
    print("\n2. Attempting out-of-bounds move:")
    result = board.make_move(5, 5, 'O')
    print(f"   Result: {result} (Expected: False)")
    
    print("\n3. Attempting move by wrong player:")
    result = board.make_move(1, 1, 'X')  # X already moved, should be O's turn
    print(f"   Result: {result} (Expected: False)")
    
    print("\n4. Attempting move after game over:")
    # Complete the game
    board.make_move(1, 1, 'O')
    board.make_move(0, 1, 'X')
    board.make_move(2, 2, 'O')
    board.make_move(0, 2, 'X')  # X wins
    
    result = board.make_move(2, 0, 'O')  # Try to move after game over
    print(f"   Result: {result} (Expected: False)")
    
    print("\n" + "=" * 50 + "\n")


def demo_board_state():
    """Demonstrate board state management."""
    print("=" * 50)
    print("Demo: Board State Management")
    print("=" * 50)
    
    board1 = TicTacToeBoard()
    board1.make_move(0, 0, 'X')
    board1.make_move(1, 1, 'O')
    
    print("\nBoard 1 state:")
    print(board1.get_board_state())
    
    # Create new board and set to same state
    board2 = TicTacToeBoard()
    print("\nBoard 2 initial state:")
    print(board2.get_board_state())
    
    board2.set_board_state(board1.get_board_state(), board1.current_player)
    print("\nBoard 2 after copying Board 1 state:")
    print(board2.get_board_state())
    print(f"Current player: {board2.current_player}")
    
    print("\n✓ Board state synchronization successful!")
    print("=" * 50 + "\n")


def demo_all_win_conditions():
    """Demonstrate all possible win conditions."""
    print("=" * 50)
    print("Demo: All Win Conditions")
    print("=" * 50)
    
    win_scenarios = {
        "Horizontal - Row 0": [(0, 0), (0, 1), (0, 2)],
        "Horizontal - Row 1": [(1, 0), (1, 1), (1, 2)],
        "Horizontal - Row 2": [(2, 0), (2, 1), (2, 2)],
        "Vertical - Col 0": [(0, 0), (1, 0), (2, 0)],
        "Vertical - Col 1": [(0, 1), (1, 1), (2, 1)],
        "Vertical - Col 2": [(0, 2), (1, 2), (2, 2)],
        "Diagonal - TL to BR": [(0, 0), (1, 1), (2, 2)],
        "Diagonal - TR to BL": [(0, 2), (1, 1), (2, 0)],
    }
    
    for scenario, x_moves in win_scenarios.items():
        board = TicTacToeBoard()
        
        # X makes winning moves
        o_moves = []
        move_count = 0
        for x_move in x_moves:
            board.make_move(x_move[0], x_move[1], 'X')
            move_count += 1
            
            # O makes a move in between (not blocking)
            if move_count < 3:
                # Find empty cell that doesn't block
                for row in range(3):
                    for col in range(3):
                        if board.board[row][col] == ' ' and (row, col) not in x_moves:
                            board.make_move(row, col, 'O')
                            break
                    else:
                        continue
                    break
        
        winner_found = board.check_winner()
        print(f"✓ {scenario}: {winner_found}")
    
    print("\n" + "=" * 50 + "\n")


def main():
    """Run all demonstrations."""
    print("\n")
    print("*" * 50)
    print("*" + " " * 48 + "*")
    print("*  Multiplayer Tic-Tac-Toe - Module Demos     *")
    print("*" + " " * 48 + "*")
    print("*" * 50)
    print("\n")
    
    demos = [
        ("Basic Game", demo_basic_game),
        ("Draw Game", demo_draw_game),
        ("Error Handling", demo_error_handling),
        ("Board State Management", demo_board_state),
        ("All Win Conditions", demo_all_win_conditions),
    ]
    
    for name, demo_func in demos:
        try:
            demo_func()
        except Exception as e:
            print(f"❌ Error in {name} demo: {e}\n")
    
    print("*" * 50)
    print("*" + " " * 48 + "*")
    print("*  All demonstrations completed!              *")
    print("*" + " " * 48 + "*")
    print("*" * 50)
    print("\nTo run the full game with GUI:")
    print("  python main.py")
    print("\nTo run unit tests:")
    print("  python test_game_logic.py")
    print()


if __name__ == "__main__":
    main()
