# Secure Client-Server Chat Application using TCP/IP

This project is a socket-based multithreaded TCP chat application supporting encrypted message transfer using TLS. It demonstrates secure client-server communication, inspired by IPsec concepts, and is suitable for deployment and testing on Linux using command-line tools.

## Features
- Multithreaded server: Handles multiple clients concurrently
- Secure communication: All messages are encrypted using TLS (SSL)
- Command-line interface for both client and server
- Easy to run and test on Linux and Windows (cross-platform)
- User authentication with unique usernames
- Private messaging with `/msg <user> <message>`
- List online users with `/who`
- Graceful disconnect with `/exit`
- Server-side message logging
- Chat history retrieval with `/history`
- File transfer between users with `/sendfile <user> <filename>`

## Technologies Used
- Python 3
- Sockets (TCP)
- TLS/SSL (via Python's `ssl` module)
- Multithreading

## Setup
1. **Install Python 3** (if not already installed)
2. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   ```
3. **Generate self-signed certificates:**
   Use the provided script or run:
   ```sh
   openssl req -new -x509 -days 365 -nodes -out server.crt -keyout server.key
   ```
   Place `server.crt` and `server.key` in the project directory.

## Usage
### Start the Server
```sh
python server.py
```

### Start the Client (in another terminal)
```sh
python client.py
```

### Chat Commands
- `/who` — List online users
- `/msg <user> <message>` — Send a private message
- `/history` — Retrieve recent chat history
- `/sendfile <user> <filename>` — Send a file to another user (file will be sent as binary data)
- `/exit` — Disconnect from the chat

### File Transfer
- To send a file: `/sendfile <user> <filename>`
- After the server prompts, the file will be sent automatically.
- The recipient will receive the file as a binary stream marked by `/filebegin` and `/fileend`.
- The recipient should save the received data to a file manually (future versions can automate this).

### Chat History
- Use `/history` to retrieve the last 4KB of chat log.

## Testing
- Open multiple terminals and start several clients to test concurrent connections.
- All messages are encrypted in transit.

## Notes
- This project is for educational/demo purposes. For production, use proper certificate management and consider additional security measures.
