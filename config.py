"""
Configuration File for Multiplayer Tic-Tac-Toe
Centralized settings for easy customization.
"""

# Network Settings
NETWORK_CONFIG = {
    'default_port': 5000,
    'host_address': '0.0.0.0',  # Listen on all interfaces
    'client_default_host': '127.0.0.1',  # Default to localhost
    'heartbeat_interval': 5.0,  # Seconds between heartbeat messages
    'connection_timeout': 30.0,  # Seconds before disconnection detected
    'socket_timeout': 1.0,  # Socket accept timeout (for non-blocking)
    'max_message_size': 4096,  # Maximum message size in bytes
}

# Room Code Settings
ROOM_CONFIG = {
    'code_length': 8,  # Length of room codes
    'code_characters': 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789',  # Exclude similar chars (0/O, 1/I)
}

# Game Settings
GAME_CONFIG = {
    'board_size': 3,  # Size of the game board (3x3)
    'starting_player': 'X',  # Player who goes first
    'enable_rematch': True,  # Allow rematch after game ends
}

# UI Settings
UI_CONFIG = {
    'window_width': 450,
    'window_height': 550,
    'window_title': 'Multiplayer Tic-Tac-Toe',
    'resizable': False,
    
    # Colors
    'background_color': '#2C3E50',
    'button_color': '#3498DB',
    'button_hover': '#2980B9',
    'x_color': '#E74C3C',
    'o_color': '#2ECC71',
    'board_background': '#ECF0F1',
    'board_cell_color': 'white',
    
    # Fonts
    'title_font': ('Segoe UI', 32, 'bold'),
    'subtitle_font': ('Segoe UI', 11),
    'button_font': ('Segoe UI', 14, 'bold'),
    'board_font': ('Segoe UI', 36, 'bold'),
    'status_font': ('Segoe UI', 14, 'bold'),
}

# Logging Settings
LOGGING_CONFIG = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file_output': None,  # Set to filename to enable file logging
}

# Testing Settings
TEST_CONFIG = {
    'enable_verbose': True,
    'coverage_threshold': 80,  # Minimum coverage percentage
}


def get_network_config():
    """Get network configuration dictionary."""
    return NETWORK_CONFIG.copy()


def get_room_config():
    """Get room code configuration dictionary."""
    return ROOM_CONFIG.copy()


def get_game_config():
    """Get game configuration dictionary."""
    return GAME_CONFIG.copy()


def get_ui_config():
    """Get UI configuration dictionary."""
    return UI_CONFIG.copy()


def get_logging_config():
    """Get logging configuration dictionary."""
    return LOGGING_CONFIG.copy()


def get_test_config():
    """Get test configuration dictionary."""
    return TEST_CONFIG.copy()


# Example usage in other modules:
# from config import get_network_config
# config = get_network_config()
# port = config['default_port']
