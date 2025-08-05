import socket
import ssl
import threading
import sys

HOST = '127.0.0.1'
PORT = 5000
SERVER_CERT = 'server.crt'


def receive_messages(sock):
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                print("[Server closed connection]")
                break
            print(f"\r{data.decode()}\n> ", end='')
        except:
            break

def main():
    context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile=SERVER_CERT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_REQUIRED
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    conn = context.wrap_socket(sock, server_hostname=HOST)
    try:
        conn.connect((HOST, PORT))
        print(f"[+] Connected to {HOST}:{PORT}")
        # Username prompt
        prompt = conn.recv(1024).decode()
        while True:
            username = input(prompt)
            conn.sendall(username.encode())
            response = conn.recv(1024).decode()
            if response.startswith("Type /who") or response.startswith("Type /who to list users"):
                print(response)
                break
            prompt = response
    except Exception as e:
        print(f"[!] Connection failed: {e}")
        return
    threading.Thread(target=receive_messages, args=(conn,), daemon=True).start()
    try:
        while True:
            msg = input('> ')
            if msg.lower() in ('/exit', '/quit', 'exit', 'quit'):
                conn.sendall(b'/exit')
                break
            if msg == '/history':
                conn.sendall(b'/history')
                continue
            if msg.startswith('/msg '):
                # Validate private message format
                parts = msg.split()
                if len(parts) < 3:
                    print('[Client]: Usage: /msg <user> <message>')
                    continue
            if msg.startswith('/sendfile '):
                parts = msg.split(maxsplit=2)
                if len(parts) != 3:
                    print('[Client]: Usage: /sendfile <user> <filename>')
                    continue
                _, target_user, filename = parts
                try:
                    with open(filename, 'rb') as f:
                        file_data = f.read()
                    conn.sendall(msg.encode())
                    # Wait for server to prompt for file data
                    response = conn.recv(4096).decode()
                    if response.startswith('[Server]: Send file data'):
                        conn.sendall(file_data)
                        conn.sendall(b'/fileend')
                        print(f'[Client]: File "{filename}" sent.')
                    else:
                        print(response)
                except Exception as e:
                    print(f'[Client]: File send failed: {e}')
                continue
            conn.sendall(msg.encode())
    except KeyboardInterrupt:
        conn.sendall(b'/exit')
    finally:
        conn.close()
        print("[Disconnected]")

if __name__ == "__main__":
    main()
