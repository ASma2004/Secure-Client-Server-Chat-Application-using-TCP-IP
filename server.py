import socket
import ssl
import threading
import time

HOST = '0.0.0.0'
PORT = 5000
CERTFILE = 'server.crt'
KEYFILE = 'server.key'
LOGFILE = 'chat.log'

clients = {}  # conn: username
lock = threading.Lock()

def log_message(msg):
    with open(LOGFILE, 'a', encoding='utf-8') as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")

def broadcast(message, sender_conn=None):
    with lock:
        for conn in list(clients.keys()):
            if conn != sender_conn:
                try:
                    conn.sendall(message.encode())
                except:
                    conn.close()
                    clients.pop(conn, None)

# --- Feature: Prevent duplicate usernames ---
def handle_client(conn, addr):
    try:
        conn.sendall(b"Enter username: ")
        while True:
            username = conn.recv(1024).decode().strip()
            if not username:
                conn.sendall(b"Username cannot be empty. Enter username: ")
                continue
            with lock:
                if username in clients.values():
                    conn.sendall(b"Username already taken. Enter a different username: ")
                    continue
                clients[conn] = username
                break
        join_msg = f"[Server]: {username} has joined the chat."
        broadcast(join_msg, sender_conn=conn)
        log_message(join_msg)
        conn.sendall(b"Type /who to list users, /exit to disconnect. Use /msg <user> <message> for private message. Use /history to get chat history. Use /sendfile <user> <filename> to send a file.\n")
        while True:
            data = conn.recv(4096)
            if not data:
                break
            msg = data.decode(errors='ignore').strip()
            if msg == '/who':
                user_list = ', '.join(clients.values())
                conn.sendall(f"[Server]: Online users: {user_list}\n".encode())
                continue
            if msg == '/exit':
                break
            if msg == '/history':
                try:
                    with open(LOGFILE, 'r', encoding='utf-8') as f:
                        history = f.read()[-4096:]
                    conn.sendall(f"[Server]: Chat history (last 4KB):\n{history}\n".encode())
                except Exception:
                    conn.sendall(b"[Server]: No chat history available.\n")
                continue
            if msg.startswith('/msg '):
                try:
                    _, target_user, *private_msg = msg.split()
                    private_msg = ' '.join(private_msg)
                    with lock:
                        for c, u in clients.items():
                            if u == target_user:
                                c.sendall(f"[Private from {username}]: {private_msg}\n".encode())
                                conn.sendall(f"[Private to {target_user}]: {private_msg}\n".encode())
                                log_message(f"[Private {username} -> {target_user}]: {private_msg}")
                                break
                        else:
                            conn.sendall(f"[Server]: User '{target_user}' not found.\n".encode())
                except Exception:
                    conn.sendall(b"[Server]: Usage: /msg <user> <message>\n")
                continue
            if msg.startswith('/sendfile '):
                try:
                    _, target_user, filename = msg.split(maxsplit=2)
                    # Notify sender to send file data
                    conn.sendall(b"[Server]: Send file data now (end with /fileend on a new line):\n")
                    file_data = b""
                    while True:
                        chunk = conn.recv(4096)
                        if b'/fileend' in chunk:
                            file_data += chunk.split(b'/fileend')[0]
                            break
                        file_data += chunk
                    with lock:
                        for c, u in clients.items():
                            if u == target_user:
                                c.sendall(f"[Server]: Receiving file '{filename}' from {username}.\n".encode())
                                c.sendall(b'/filebegin\n')
                                c.sendall(file_data)
                                c.sendall(b'/fileend\n')
                                conn.sendall(f"[Server]: File '{filename}' sent to {target_user}.\n".encode())
                                log_message(f"[File {username} -> {target_user}]: {filename} ({len(file_data)} bytes)")
                                break
                        else:
                            conn.sendall(f"[Server]: User '{target_user}' not found.\n".encode())
                except Exception:
                    conn.sendall(b"[Server]: Usage: /sendfile <user> <filename>\n")
                continue
            full_msg = f"[{username}]: {msg}"
            broadcast(full_msg, sender_conn=conn)
            log_message(full_msg)
    except Exception as e:
        pass
    finally:
        with lock:
            left_user = clients.pop(conn, None)
        if left_user:
            left_msg = f"[Server]: {left_user} has left the chat."
            broadcast(left_msg)
            log_message(left_msg)
        conn.close()
        print(f"[-] Disconnected {addr}")

def main():
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
    bindsocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    bindsocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    bindsocket.bind((HOST, PORT))
    bindsocket.listen(5)
    print(f"[+] Server listening on {HOST}:{PORT}")
    while True:
        newsocket, addr = bindsocket.accept()
        conn = context.wrap_socket(newsocket, server_side=True)
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    main()
