"""
Unit Tests for Tic-Tac-Toe Game Logic
Comprehensive test coverage for core game functionality.
Run with: python -m pytest test_game_logic.py -v
Or: python test_game_logic.py
"""

import unittest
from game_logic import TicTacToeBoard


class TestTicTacToeBoard(unittest.TestCase):
    """Test cases for TicTacToeBoard class."""
    
    def setUp(self):
        """Set up a fresh board before each test."""
        self.board = TicTacToeBoard()
    
    def test_initialization(self):
        """Test board initializes correctly."""
        self.assertEqual(self.board.current_player, 'X')
        self.assertIsNone(self.board.winner)
        self.assertFalse(self.board.game_over)
        self.assertEqual(len(self.board.board), 3)
        self.assertEqual(len(self.board.board[0]), 3)
        self.assertTrue(all(cell == ' ' for row in self.board.board for cell in row))
    
    def test_valid_move(self):
        """Test making a valid move."""
        result = self.board.make_move(0, 0, 'X')
        self.assertTrue(result)
        self.assertEqual(self.board.board[0][0], 'X')
        self.assertEqual(self.board.current_player, 'O')
    
    def test_invalid_move_occupied_cell(self):
        """Test move on occupied cell fails."""
        self.board.make_move(0, 0, 'X')
        result = self.board.make_move(0, 0, 'O')
        self.assertFalse(result)
        self.assertEqual(self.board.board[0][0], 'X')
    
    def test_invalid_move_out_of_bounds(self):
        """Test move out of bounds fails."""
        result = self.board.make_move(3, 3, 'X')
        self.assertFalse(result)
        result = self.board.make_move(-1, 0, 'X')
        self.assertFalse(result)
    
    def test_invalid_move_wrong_player(self):
        """Test move by wrong player fails."""
        result = self.board.make_move(0, 0, 'O')
        self.assertFalse(result)
        self.assertEqual(self.board.current_player, 'X')
    
    def test_win_horizontal(self):
        """Test horizontal win detection."""
        self.board.make_move(0, 0, 'X')
        self.board.make_move(1, 0, 'O')
        self.board.make_move(0, 1, 'X')
        self.board.make_move(1, 1, 'O')
        self.board.make_move(0, 2, 'X')
        
        self.assertTrue(self.board.game_over)
        self.assertEqual(self.board.winner, 'X')
    
    def test_win_vertical(self):
        """Test vertical win detection."""
        self.board.make_move(0, 0, 'X')
        self.board.make_move(0, 1, 'O')
        self.board.make_move(1, 0, 'X')
        self.board.make_move(1, 1, 'O')
        self.board.make_move(2, 0, 'X')
        
        self.assertTrue(self.board.game_over)
        self.assertEqual(self.board.winner, 'X')
    
    def test_win_diagonal(self):
        """Test diagonal win detection."""
        self.board.make_move(0, 0, 'X')
        self.board.make_move(0, 1, 'O')
        self.board.make_move(1, 1, 'X')
        self.board.make_move(0, 2, 'O')
        self.board.make_move(2, 2, 'X')
        
        self.assertTrue(self.board.game_over)
        self.assertEqual(self.board.winner, 'X')
    
    def test_win_anti_diagonal(self):
        """Test anti-diagonal win detection."""
        self.board.make_move(0, 2, 'X')
        self.board.make_move(0, 1, 'O')
        self.board.make_move(1, 1, 'X')
        self.board.make_move(0, 0, 'O')
        self.board.make_move(2, 0, 'X')
        
        self.assertTrue(self.board.game_over)
        self.assertEqual(self.board.winner, 'X')
    
    def test_draw(self):
        """Test draw detection."""
        # Fill board without winner (alternating X and O properly)
        # Final board:  X | X | O
        #               O | O | X
        #               X | O | X
        moves = [
            (0, 0, 'X'), (0, 2, 'O'), (1, 2, 'X'),
            (1, 0, 'O'), (2, 0, 'X'), (1, 1, 'O'),
            (0, 1, 'X'), (2, 1, 'O'), (2, 2, 'X')
        ]
        for row, col, player in moves:
            self.board.make_move(row, col, player)
        
        self.assertTrue(self.board.game_over)
        self.assertIsNone(self.board.winner)
        self.assertTrue(self.board.is_full())
    
    def test_no_moves_after_game_over(self):
        """Test moves rejected after game over."""
        # Create win condition
        self.board.make_move(0, 0, 'X')
        self.board.make_move(1, 0, 'O')
        self.board.make_move(0, 1, 'X')
        self.board.make_move(1, 1, 'O')
        self.board.make_move(0, 2, 'X')
        
        # Try to make move after game over
        result = self.board.make_move(2, 2, 'O')
        self.assertFalse(result)
    
    def test_reset_board(self):
        """Test board reset functionality."""
        self.board.make_move(0, 0, 'X')
        self.board.make_move(1, 1, 'O')
        
        self.board.reset_board()
        
        self.assertEqual(self.board.current_player, 'X')
        self.assertIsNone(self.board.winner)
        self.assertFalse(self.board.game_over)
        self.assertTrue(all(cell == ' ' for row in self.board.board for cell in row))
    
    def test_get_board_state(self):
        """Test getting board state copy."""
        self.board.make_move(0, 0, 'X')
        state = self.board.get_board_state()
        
        self.assertEqual(state[0][0], 'X')
        
        # Verify it's a copy, not reference
        state[1][1] = 'O'
        self.assertEqual(self.board.board[1][1], ' ')
    
    def test_set_board_state(self):
        """Test setting board state."""
        new_state = [
            ['X', 'O', 'X'],
            [' ', 'X', ' '],
            ['O', ' ', ' ']
        ]
        
        self.board.set_board_state(new_state, 'O')
        
        self.assertEqual(self.board.board, new_state)
        self.assertEqual(self.board.current_player, 'O')
    
    def test_alternating_turns(self):
        """Test players alternate correctly."""
        self.board.make_move(0, 0, 'X')
        self.assertEqual(self.board.current_player, 'O')
        
        self.board.make_move(0, 1, 'O')
        self.assertEqual(self.board.current_player, 'X')
        
        self.board.make_move(1, 1, 'X')
        self.assertEqual(self.board.current_player, 'O')


class TestGameScenarios(unittest.TestCase):
    """Test complete game scenarios."""
    
    def test_complete_game_x_wins(self):
        """Test complete game where X wins."""
        board = TicTacToeBoard()
        
        moves = [
            (0, 0, 'X', True),
            (1, 0, 'O', True),
            (0, 1, 'X', True),
            (1, 1, 'O', True),
            (0, 2, 'X', True)
        ]
        
        for row, col, player, expected in moves:
            result = board.make_move(row, col, player)
            self.assertEqual(result, expected)
        
        self.assertTrue(board.game_over)
        self.assertEqual(board.winner, 'X')
    
    def test_complete_game_draw(self):
        """Test complete game ending in draw."""
        board = TicTacToeBoard()
        
        # Proper alternating moves that result in draw
        # Final board:  X | X | O
        #               O | O | X
        #               X | O | X
        moves = [
            (0, 0, 'X'), (0, 2, 'O'), (1, 2, 'X'),
            (1, 0, 'O'), (2, 0, 'X'), (1, 1, 'O'),
            (0, 1, 'X'), (2, 1, 'O'), (2, 2, 'X')
        ]
        
        for row, col, player in moves:
            board.make_move(row, col, player)
        
        self.assertTrue(board.game_over)
        self.assertIsNone(board.winner)


def run_tests():
    """Run all tests and print results."""
    suite = unittest.TestLoader().loadTestsFromModule(__import__(__name__))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
