"""
Network Communication Module for Multiplayer Tic-Tac-Toe
Handles server-client communication, room management, and message serialization.
Uses TCP sockets with JSON protocol for reliable bidirectional communication.
"""

import socket
import json
import threading
import time
import random
import string
from typing import Optional, Callable, Dict, Any
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# Global registry for room codes (in-memory for simplicity)
ACTIVE_ROOMS: Dict[str, bool] = {}
ROOM_LOCK = threading.Lock()


def generate_room_code() -> str:
    """
    Generate a unique 8-digit alphanumeric room code.
    Uses base36 encoding with collision detection.
    
    Returns:
        str: Unique 8-character room code (uppercase)
    """
    with ROOM_LOCK:
        while True:
            # Generate random 8-char alphanumeric code
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if code not in ACTIVE_ROOMS:
                ACTIVE_ROOMS[code] = True
                logger.info(f"Generated unique room code: {code}")
                return code


def release_room_code(code: str) -> None:
    """
    Release a room code when game ends.
    
    Args:
        code (str): Room code to release
    """
    with ROOM_LOCK:
        if code in ACTIVE_ROOMS:
            del ACTIVE_ROOMS[code]
            logger.info(f"Released room code: {code}")


class NetworkManager:
    """
    Manages network communication for both host and client.
    Handles connection, message passing, and heartbeat.
    """
    
    def __init__(self, is_host: bool = False, port: int = 5000) -> None:
        """
        Initialize network manager.
        
        Args:
            is_host (bool): Whether this instance is hosting
            port (int): Port number for communication
        """
        self.is_host = is_host
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.connection: Optional[socket.socket] = None
        self.connected = False
        self.running = False
        self.room_code: Optional[str] = None
        self.message_callback: Optional[Callable] = None
        self.disconnect_callback: Optional[Callable] = None
        self.last_heartbeat = time.time()
        self.heartbeat_interval = 5.0  # seconds
        self.timeout = 30.0  # seconds
        logger.info(f"NetworkManager initialized (host={is_host}, port={port})")
    
    def set_message_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Set callback function for received messages."""
        self.message_callback = callback
    
    def set_disconnect_callback(self, callback: Callable[[], None]) -> None:
        """Set callback function for disconnection events."""
        self.disconnect_callback = callback
    
    def start_host(self) -> str:
        """
        Start hosting a game and generate room code.
        
        Returns:
            str: Generated room code
        
        Raises:
            RuntimeError: If unable to bind to port
        """
        try:
            self.room_code = generate_room_code()
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind(('0.0.0.0', self.port))
            self.socket.listen(1)
            self.socket.settimeout(1.0)  # Non-blocking accept
            self.running = True
            
            # Start listening thread
            threading.Thread(target=self._accept_connection, daemon=True).start()
            
            logger.info(f"Host started with room code: {self.room_code}")
            return self.room_code
            
        except Exception as e:
            logger.error(f"Failed to start host: {e}")
            raise RuntimeError(f"Failed to start host: {e}")
    
    def join_game(self, room_code: str, host_ip: str = '127.0.0.1') -> bool:
        """
        Join an existing game using room code.
        
        Args:
            room_code (str): 8-character room code
            host_ip (str): Host IP address (default localhost)
        
        Returns:
            bool: True if connection successful
        """
        try:
            if len(room_code) != 8:
                logger.warning(f"Invalid room code length: {room_code}")
                return False
            
            self.room_code = room_code.upper()
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(5.0)
            self.socket.connect((host_ip, self.port))
            self.connection = self.socket
            self.connected = True
            self.running = True
            
            # Send join request
            self.send_message({"type": "join", "code": self.room_code})
            
            # Start receive thread
            threading.Thread(target=self._receive_messages, daemon=True).start()
            threading.Thread(target=self._heartbeat_loop, daemon=True).start()
            
            logger.info(f"Joined game with code: {self.room_code}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to join game: {e}")
            return False
    
    def _accept_connection(self) -> None:
        """Accept incoming client connection (host only)."""
        try:
            while self.running and not self.connected:
                try:
                    if not self.socket:
                        break
                    conn, addr = self.socket.accept()
                    logger.info(f"Client connected from {addr}")
                    
                    # Verify room code
                    conn.settimeout(5.0)
                    data = conn.recv(4096).decode('utf-8')
                    if data:
                        message = json.loads(data)
                        if message.get('type') == 'join' and message.get('code') == self.room_code:
                            self.connection = conn
                            self.connected = True
                            self.send_message({"type": "accept", "player": "O"})
                            
                            # Start receive and heartbeat threads
                            threading.Thread(target=self._receive_messages, daemon=True).start()
                            threading.Thread(target=self._heartbeat_loop, daemon=True).start()
                            
                            if self.message_callback:
                                self.message_callback({"type": "connected"})
                        else:
                            conn.close()
                            logger.warning("Invalid join request")
                except socket.timeout:
                    continue
                except Exception as e:
                    logger.error(f"Error accepting connection: {e}")
                    break
        except Exception as e:
            logger.error(f"Accept thread error: {e}")
    
    def _receive_messages(self) -> None:
        """Continuously receive and process messages."""
        try:
            buffer = ""
            while self.running and self.connected:
                try:
                    if self.connection:
                        data = self.connection.recv(4096).decode('utf-8')
                        if not data:
                            logger.warning("Connection closed by peer")
                            self._handle_disconnect()
                            break
                        
                        buffer += data
                        # Process complete JSON messages
                        while '\n' in buffer:
                            line, buffer = buffer.split('\n', 1)
                            if line.strip():
                                try:
                                    message = json.loads(line)
                                    self._process_message(message)
                                except json.JSONDecodeError:
                                    logger.error(f"Invalid JSON received: {line}")
                except socket.timeout:
                    continue
                except Exception as e:
                    logger.error(f"Error receiving message: {e}")
                    self._handle_disconnect()
                    break
        except Exception as e:
            logger.error(f"Receive thread error: {e}")
    
    def _process_message(self, message: Dict[str, Any]) -> None:
        """
        Process received message and invoke callback.
        
        Args:
            message (Dict[str, Any]): Parsed JSON message
        """
        msg_type = message.get('type')
        logger.debug(f"Received message: {msg_type}")
        
        if msg_type == 'heartbeat':
            self.last_heartbeat = time.time()
            return
        
        if self.message_callback:
            self.message_callback(message)
    
    def _heartbeat_loop(self) -> None:
        """Send periodic heartbeat messages to detect disconnections."""
        try:
            while self.running and self.connected:
                time.sleep(self.heartbeat_interval)
                
                # Send heartbeat
                self.send_message({"type": "heartbeat"})
                
                # Check for timeout
                if time.time() - self.last_heartbeat > self.timeout:
                    logger.warning("Heartbeat timeout detected")
                    self._handle_disconnect()
                    break
        except Exception as e:
            logger.error(f"Heartbeat thread error: {e}")
    
    def _handle_disconnect(self) -> None:
        """Handle disconnection event."""
        if self.connected:
            self.connected = False
            logger.info("Disconnected from peer")
            if self.disconnect_callback:
                self.disconnect_callback()
    
    def send_message(self, message: Dict[str, Any]) -> bool:
        """
        Send a JSON message to the peer.
        
        Args:
            message (Dict[str, Any]): Message to send
        
        Returns:
            bool: True if sent successfully
        """
        try:
            if self.connection:
                data = json.dumps(message) + '\n'
                self.connection.sendall(data.encode('utf-8'))
                logger.debug(f"Sent message: {message.get('type')}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
            self._handle_disconnect()
            return False
    
    def close(self) -> None:
        """Close all connections and release resources."""
        self.running = False
        self.connected = False
        
        if self.connection:
            try:
                self.connection.close()
            except:
                pass
        
        if self.socket and self.socket != self.connection:
            try:
                self.socket.close()
            except:
                pass
        
        if self.room_code:
            release_room_code(self.room_code)
        
        logger.info("Network manager closed")
