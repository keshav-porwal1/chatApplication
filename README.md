# Chat Application with File Sharing

A real-time chat application built with Python sockets that supports text messaging and file sharing between multiple clients.

## Features

- **Real-time Chat**: Instant messaging between multiple clients
- **Username System**: Each client has a unique username
- **File Sharing**: Send any type of file (images, videos, documents, etc.)
- **Binary File Support**: Handles both text and binary files reliably
- **Chunked Transfer**: Large files are automatically split into manageable chunks
- **Cross-platform**: Works on Windows, macOS, and Linux

## Project Structure

```
CN_Project_Final/
├── server/
│   ├── server.py          # Server application
│   └── q6.jpeg           # Example image file
├── client/
│   ├── client.py          # Client application
│   └── q6.jpeg           # Example image file (for testing)
└── README.md              # This file
```

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only Python standard library)

## Installation & Setup

1. **Clone or download** the project files
2. **Navigate** to the project directory:
   ```bash
   cd CN_Project_Final
   ```

## Running the Application

### Step 1: Start the Server

1. **Open a terminal** and navigate to the server directory:
   ```bash
   cd server
   ```

2. **Run the server**:
   ```bash
   python server.py
   ```

3. **Server will start** and show:
   ```
   Server listening on 127.0.0.1:6000
   Type your message and press Enter to broadcast, or type 'exit' to quit
   Commands: /file <filename> to send any type of file
   > 
   ```

### Step 2: Start Client(s)

1. **Open a new terminal** and navigate to the client directory:
   ```bash
   cd client
   ```

2. **Run the client**:
   ```bash
   python client.py
   ```

3. **Enter your username** when prompted:
   ```
   Enter your username: Alice
   Connected to server as Alice
   Type your message and press Enter to send, or type 'exit' to quit
   Commands: /file <filename> to send any type of file
   > 
   ```

4. **Repeat for additional clients** in separate terminals

## Usage

### Basic Chat

- **Send message**: Type your message and press Enter
- **View messages**: Messages from other clients appear automatically
- **Exit**: Type `exit` to disconnect

### File Sharing

#### Send a File

1. **Place the file** you want to send in the client directory
2. **Use the command**: `/file filename.ext`
   ```
   > /file photo.jpg
   [Sending file: photo.jpg]
   ```

#### Receive Files

- Files are automatically received and saved with `received_` prefix
- Progress is shown for each chunk received
- Files are saved in the client's current directory

### Example Session

```
[Alice] Hello everyone!
[Bob] Hi Alice!
[Alice] /file document.pdf
[Sending file: document.pdf]
[Server] Alice is sending: document.pdf
[Bob] [Receiving file: document.pdf (1024000 bytes)]
[Bob] [Expected chunks: 1000]
[Bob] [Received chunk 1/1000]
[Bob] [Received chunk 2/1000]
...
[Bob] [File saved successfully: received_document.pdf]
```

## Commands

| Command | Description |
|---------|-------------|
| `message` | Send a regular chat message |
| `/file filename` | Send a file to all other clients |
| `exit` | Disconnect from the server |

## Technical Details

### Architecture

- **Server**: Central hub that manages connections and broadcasts messages
- **Client**: Connects to server and handles user input/output
- **Protocol**: Length-prefixed messaging for reliable data transfer

### File Transfer Protocol

1. **File Start**: `[FILE_START] filename size`
2. **File Chunks**: `[FILE_CHUNK] number base64_data`
3. **File End**: `[FILE_END] filename`

### Chunking

- Files are split into 1KB chunks for reliable transmission
- Base64 encoding ensures binary data compatibility
- Automatic reassembly on the client side

## Troubleshooting

### Common Issues

1. **"Address already in use"**
   - Kill existing server processes: `pkill -f "python server.py"`
   - Or change the port in both server.py and client.py

2. **"File not found"**
   - Ensure the file is in the client directory
   - Check file permissions and spelling

3. **Connection refused**
   - Make sure the server is running first
   - Check if the port (6000) is available

4. **File transfer fails**
   - Verify both server and client are using the same port
   - Check if the file is accessible and not corrupted

### Debug Mode

The client shows debug information for troubleshooting:
```
[DEBUG] Received: [FILE_START] photo.jpg 32175...
[DEBUG] Received: [FILE_CHUNK] 0 /9j/4AAQSkZJRgABAQAAAQABAAD...
```

## Customization

### Change Port

Edit both `server/server.py` and `client/client.py`:
```python
PORT = 6001  # Change from 6000 to any available port
```

### Change Chunk Size

Edit `server/server.py`:
```python
chunk_size = 2048  # Change from 1024 to desired size
```

### Change Host

Edit both files:
```python
HOST = "0.0.0.0"  # Allow external connections (server only)
```

## Security Notes

- This is a basic implementation for educational purposes
- No encryption or authentication
- Files are sent in plain text (base64 encoded)
- Use only on trusted networks

## Future Enhancements

- [ ] User authentication
- [ ] Private messaging
- [ ] File encryption
- [ ] GUI interface
- [ ] Web-based client
- [ ] Database for message history
- [ ] File compression
- [ ] Progress bars for file transfers

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the application.

## License

This project is open source and available under the MIT License.

---

**Happy Chatting! 🚀**
