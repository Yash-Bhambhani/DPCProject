"""
Quick Start Script for Testing Multiplayer Tic-Tac-Toe
This script helps you quickly test the game on a single machine.
"""

import subprocess
import sys
import time

print("=" * 70)
print("Multiplayer Tic-Tac-Toe - Quick Test Setup")
print("=" * 70)
print()
print("This will launch TWO instances of the game for testing.")
print("You can play against yourself to test the network functionality.")
print()
print("Instructions:")
print("1. Instance 1 (Host) will open first")
print("   - Click 'Create Game'")
print("   - Note the 8-digit room code")
print()
print("2. Instance 2 (Client) will open second")
print("   - Click 'Join Game'")
print("   - Enter the room code from Instance 1")
print("   - Use default IP (127.0.0.1)")
print()
print("3. Play the game!")
print("   - Instance 1 is Player X (goes first)")
print("   - Instance 2 is Player O (goes second)")
print()
print("=" * 70)
print()

response = input("Ready to start? (y/n): ")

if response.lower() != 'y':
    print("Cancelled.")
    sys.exit(0)

print()
print("Launching instances...")
print()

try:
    # Launch first instance
    print("Starting Instance 1 (Host)...")
    subprocess.Popen([sys.executable, "main.py"])
    
    time.sleep(2)
    
    # Launch second instance
    print("Starting Instance 2 (Client)...")
    subprocess.Popen([sys.executable, "main.py"])
    
    print()
    print("✓ Both instances launched successfully!")
    print()
    print("Follow the instructions above to test the game.")
    print("Close this window when done testing.")
    print()
    
    # Keep script running
    input("Press Enter to exit...")
    
except Exception as e:
    print(f"Error launching instances: {e}")
    print("Please launch main.py manually in two separate terminals.")
    sys.exit(1)
