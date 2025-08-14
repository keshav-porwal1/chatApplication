import socket
import select
import sys
import os
import base64

HOST = "127.0.0.1"
PORT = 6001

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen()
server_socket.setblocking(False)

print(f"Server listening on {HOST}:{PORT}")
print("Type your message and press Enter to broadcast, or type 'exit' to quit")
print("Commands: /file <filename> to send any type of file")
print("> ", end="", flush=True)

sockets_list = [server_socket, sys.stdin]
clients = {}          # socket -> (username, addr)
pending_clients = {}  # socket -> addr (waiting for username)

def _send_message(sock, message):
    """Helper to send a length-prefixed message."""
    try:
        message_bytes = message.encode() if isinstance(message, str) else message
        # Prefix message with its length
        length_prefix = len(message_bytes).to_bytes(4, 'big') # 4 bytes for length
        sock.sendall(length_prefix + message_bytes)
    except Exception as e:
        print(f"Error sending message: {e}")
        remove_client(sock)

def broadcast(message, sender_socket=None):
    """Broadcast message to all clients except sender"""
    message_bytes = message.encode() if isinstance(message, str) else message
    for sock in list(clients.keys()):
        if sock != sender_socket:
            _send_message(sock, message_bytes)

def send_file_chunked(filename, sender_socket):
    """Send file in chunks to avoid buffer overflow"""
    try:
        file_size = os.path.getsize(filename)
        print(f"File size: {file_size} bytes")
        
        # Send file info first
        file_info = f"[FILE_START] {filename} {file_size}"
        for sock in list(clients.keys()):
            if sock != sender_socket:
                _send_message(sock, file_info)
                print(f"Sent file info to client")
        
        # Send file in smaller chunks
        chunk_size = 1024  # 1KB chunks (smaller for better reliability)
        with open(filename, 'rb') as f:
            chunk_num = 0
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                
                # Encode chunk to base64
                encoded_chunk = base64.b64encode(chunk).decode()
                chunk_message = f"[FILE_CHUNK] {chunk_num} {encoded_chunk}"
                
                # Send to all clients except sender
                for sock in list(clients.keys()):
                    if sock != sender_socket:
                        _send_message(sock, chunk_message)
                        print(f"Sent chunk {chunk_num + 1}")
                
                chunk_num += 1
        
        # Send end marker
        end_message = f"[FILE_END] {filename}"
        for sock in list(clients.keys()):
            if sock != sender_socket:
                _send_message(sock, end_message)
                print(f"Sent file end marker")
        
        print(f"File {filename} sent successfully in {chunk_num} chunks")
        return True
        
    except Exception as e:
        error_msg = f"Error sending file {filename}: {str(e)}"
        print(error_msg)
        return False

def remove_client(conn):
    if conn in clients:
        username, addr = clients.pop(conn)
        print(f"\n[Client {username} ({addr}) disconnected]")
        broadcast(f"[Server] {username} has left the chat")
        print("> ", end="", flush=True)
    elif conn in pending_clients:
        addr = pending_clients.pop(conn)
        print(f"\n[Client {addr} disconnected before setting username]")
        print("> ", end="", flush=True)
    
    if conn in sockets_list:
        sockets_list.remove(conn)
    conn.close()

while True:
    read_sockets, _, exception_sockets = select.select(sockets_list, [], sockets_list)
    for notified_socket in read_sockets:
        if notified_socket == server_socket:
            conn, addr = server_socket.accept()
            conn.setblocking(False)
            sockets_list.append(conn)
            pending_clients[conn] = addr
            print(f"\n[New connection from {addr} - waiting for username]")
            print("> ", end="", flush=True)

        elif notified_socket == sys.stdin:
            message = sys.stdin.readline().strip()
            if message.lower() == 'exit':
                print("Shutting down server...")
                sys.exit()
            if message:
                broadcast(f"[Server] {message}")
                print(f"[You] {message}")
                print("> ", end="", flush=True)

        else:
            try:
                # Read length prefix first
                length_bytes = notified_socket.recv(4)
                if not length_bytes: # Client disconnected
                    remove_client(notified_socket)
                    continue
                
                message_length = int.from_bytes(length_bytes, 'big')
                
                # Read the full message
                data_buffer = b""
                while len(data_buffer) < message_length:
                    chunk = notified_socket.recv(message_length - len(data_buffer))
                    if not chunk: # Client disconnected
                        remove_client(notified_socket)
                        break
                    data_buffer += chunk
                
                if len(data_buffer) < message_length: # Incomplete message due to disconnect
                    continue

                message_text = data_buffer.decode().strip()
                
                if notified_socket in pending_clients:
                    # First message = username
                    username = message_text
                    addr = pending_clients.pop(notified_socket)
                    clients[notified_socket] = (username, addr)
                    print(f"\n[Client {username} ({addr}) joined the chat]")
                    broadcast(f"[Server] {username} has joined the chat")
                    print("> ", end="", flush=True)
                else:
                    # Regular chat message or file command
                    username, addr = clients.get(notified_socket, ("Unknown", "Unknown"))
                    
                    if message_text.startswith('/file '):
                        # File send command
                        filename = message_text[6:].strip()
                        if os.path.exists(filename):
                            print(f"\n[{username}] sending file: {filename}")
                            broadcast(f"[Server] {username} is sending: {filename}")
                            
                            # Send file using chunked transfer
                            if send_file_chunked(filename, notified_socket):
                                print("> ", end="", flush=True)
                            else:
                                broadcast(f"[ERROR] Failed to send file {filename}")
                                print("> ", end="", flush=True)
                        else:
                            error_msg = f"File {filename} not found"
                            _send_message(notified_socket, error_msg) # Send error back to sender
                            print(f"Error: {error_msg}")
                            print("> ", end="", flush=True)
                    else:
                        # Regular chat message
                        print(f"\n[{username}] {message_text}")
                        broadcast(f"[{username}] {message_text}", notified_socket)
                        print("> ", end="", flush=True)

            except Exception as e:
                print(f"Error handling client {clients.get(notified_socket, 'Unknown')}: {e}")
                remove_client(notified_socket)

    for notified_socket in exception_sockets:
        remove_client(notified_socket)


