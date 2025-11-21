import socket, threading, struct, random, time

# ------ CODES -------
OK = 200
CLIENT_ERROR = 400
QUIT = "QUIT"
NEW_CLIENT = 205
CLIENT_DEPARTURE = 405

# ------ CONST -------
SERVER_PORT = 7000
SERVER_IP = 'localhost'

# ------- RES --------
clients: dict[int,socket.socket] = {}
client_mtx = threading.Lock()

# ------- MISC --------
def assign_port(client_socket):
    # mutex already aquired when this function is called
    global clients
    while True:
        port = random.randint(1025, 65535)
        if port not in clients:
            clients[port] = client_socket
            return port

def notify_arrival(new_port):
    # mutex already acquired

    peer_count = len(clients) - 1
    clients[new_port].send(struct.pack("!I", peer_count))

    for port in clients.keys():
        if port == new_port:
            continue
        # notify new client arrival to peers
        sock = clients[port]
        sock.send(struct.pack("!I", NEW_CLIENT))
        sock.send(struct.pack("!I", new_port))

        # notify new client of existing peer
        clients[new_port].send(struct.pack("!I", port))


def notify_departure(old_port):
    #mutex already acquired
    clients.pop(old_port)
    for sock in clients.values():
        sock.send(struct.pack("!I", CLIENT_DEPARTURE))
        sock.send(struct.pack("!I", old_port))


# ------- THREAD HANDLERS --------
def handle_client(client_socket: socket.socket):
    client_mtx.acquire()
    client_port = assign_port(client_socket)
    print(f'Client {client_port} connected')
    client_socket.send(struct.pack("!I", client_port))
    # announce client arrival and get list of peers
    notify_arrival(client_port)
    client_mtx.release()

    while True:
        message = client_socket.recv(1024).decode()
        if not message or message == QUIT: #handle both graceful and ungraceful exits
            break

    client_socket.close()
    print(f'Client {client_port} disconnected')
    client_mtx.acquire()
    notify_departure(client_port)
    client_mtx.release()

def main():
    random.seed(time.time())

    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((SERVER_IP, SERVER_PORT))
    rdv_s.listen(5)
    print("Listening...")

    while True:
        client_socket, client_address = rdv_s.accept()
        client_thread = threading.Thread(target=handle_client, args=(client_socket,), daemon=True)
        client_thread.start()



if __name__ == '__main__':
    main()