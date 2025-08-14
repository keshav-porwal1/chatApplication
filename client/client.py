import socket
import select
import sys
import base64
import os

HOST = "127.0.0.1"
PORT = 6001

# Get username from user
username = input("Enter your username: ").strip()
if not username:
    username = "Anonymous"

# Create socket and connect
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((HOST, PORT))
s.setblocking(False)

print(f"Connected to server as {username}")
print("Type your message and press Enter to send, or type 'exit' to quit")
print("Commands: /file <filename> to send any type of file")
print("> ", end="", flush=True)

# Send username first
s.sendall((len(username.encode())).to_bytes(4, 'big') + username.encode())

# File transfer variables
receiving_file = False
current_filename = None
current_file_size = 0
file_chunks = {}
expected_chunks = 0

def _send_message(message):
    """Helper to send a length-prefixed message."""
    try:
        message_bytes = message.encode() if isinstance(message, str) else message
        # Prefix message with its length
        length_prefix = len(message_bytes).to_bytes(4, 'big') # 4 bytes for length
        s.sendall(length_prefix + message_bytes)
    except Exception as e:
        print(f"Error sending message: {e}")
        sys.exit(1)

def receive_message():
    """Receive a complete length-prefixed message."""
    try:
        # Read length prefix first
        length_bytes = s.recv(4)
        if not length_bytes:
            return None
        
        message_length = int.from_bytes(length_bytes, 'big')
        
        # Read the full message
        data_buffer = b""
        while len(data_buffer) < message_length:
            chunk = s.recv(message_length - len(data_buffer))
            if not chunk:
                return None
            data_buffer += chunk
        
        return data_buffer.decode()
    except BlockingIOError:
        # No data available right now, this is normal for non-blocking sockets
        return None
    except Exception as e:
        print(f"Error receiving message: {e}")
        return None

while True:
    # Use select to handle both stdin and socket
    read_sockets, _, _ = select.select([sys.stdin, s], [], [])
    
    for notified_socket in read_sockets:
        if notified_socket == sys.stdin:
            # User input
            message = sys.stdin.readline().strip()
            if message.lower() == 'exit':
                print("Disconnecting...")
                s.close()
                sys.exit()
            
            if message:
                if message.startswith('/file '):
                    # File send command
                    filename = message[6:].strip()
                    if os.path.exists(filename):
                        print(f"[Sending file: {filename}]")
                        _send_message(message)
                    else:
                        print(f"File {filename} not found")
                else:
                    # Regular message
                    _send_message(message)
                    print(f"[You] {message}")
                
                print("> ", end="", flush=True)
        
        elif notified_socket == s:
            # Server message
            message = receive_message()
            if message is None:
                # No message available, continue to next iteration
                continue
            
            print(f"\n[DEBUG] Received: {message[:100]}...")  # Debug log
            
            # Check if this is a file start message
            if message.startswith("[FILE_START]"):
                parts = message.split(" ", 2)
                if len(parts) >= 3:
                    current_filename = parts[1]
                    current_file_size = int(parts[2])
                    receiving_file = True
                    file_chunks = {}
                    expected_chunks = (current_file_size + 1023) // 1024  # Calculate expected chunks for 1KB
                    print(f"\n[Receiving file: {current_filename} ({current_file_size} bytes)]")
                    print(f"[Expected chunks: {expected_chunks}]")
                    print("> ", end="", flush=True)
                    continue
            
            # Check if this is a file chunk
            elif message.startswith("[FILE_CHUNK]") and receiving_file:
                parts = message.split(" ", 2)
                if len(parts) >= 3:
                    try:
                        chunk_num = int(parts[1])
                        chunk_data = parts[2]
                        file_chunks[chunk_num] = chunk_data
                        print(f"[Received chunk {chunk_num + 1}/{expected_chunks}]")
                        print("> ", end="", flush=True)
                    except (ValueError, IndexError) as e:
                        print(f"[Error parsing chunk: {e}]")
                        print("> ", end="", flush=True)
                continue
            
            # Check if this is a file end message
            elif message.startswith("[FILE_END]") and receiving_file:
                parts = message.split(" ", 1)
                if len(parts) >= 2 and parts[1] == current_filename:
                    try:
                        # Reassemble file from chunks
                        print(f"\n[Reassembling file: {current_filename}]")
                        
                        # Sort chunks by chunk number
                        sorted_chunks = sorted(file_chunks.items())
                        
                        # Decode and combine all chunks
                        file_data = b""
                        for chunk_num, encoded_chunk in sorted_chunks:
                            try:
                                chunk_bytes = base64.b64decode(encoded_chunk)
                                file_data += chunk_bytes
                            except Exception as e:
                                print(f"[Error decoding chunk {chunk_num}: {e}]")
                                break
                        
                        # Save the file
                        if len(file_data) > 0:
                            with open(f"received_{current_filename}", "wb") as f:
                                f.write(file_data)
                            print(f"[File saved successfully: received_{current_filename}]")
                            print(f"[File size: {len(file_data)} bytes]")
                        else:
                            print(f"[Error: No valid chunks received]")
                        
                        # Reset file transfer state
                        receiving_file = False
                        current_filename = None
                        current_file_size = 0
                        file_chunks = {}
                        expected_chunks = 0
                        
                    except Exception as e:
                        print(f"[Error reassembling file: {e}]")
                        receiving_file = False
                        current_filename = None
                        current_file_size = 0
                        file_chunks = {}
                        expected_chunks = 0
                    
                    print("> ", end="", flush=True)
                    continue
            
            # Regular message
            print(f"[Server] {message}")
            print("> ", end="", flush=True)
