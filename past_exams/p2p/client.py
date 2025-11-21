import socket, threading, struct


# ------ CODES -------
OK = 200
CLIENT_ERROR = 400
QUIT = "QUIT"
NEW_CLIENT = 205
CLIENT_DEPARTURE = 405

# ------ CONST -------
SERVER_PORT = 7000
SERVER_IP = 'localhost'

# ------- MISC -------
peers = []
peers_mtx = threading.Lock()
assigned_port = -1

stop_event = threading.Event()

def connect_to_server():
    global peers, assigned_port
    serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serv.connect((SERVER_IP, SERVER_PORT))

    assigned_port = serv.recv(4)
    assigned_port = struct.unpack('!I', assigned_port)[0]
    print(f'Assigned port: {assigned_port}')

    peer_count = serv.recv(4)
    peer_count = struct.unpack('!I', peer_count)[0]
    print(f'Peer count: {peer_count}')

    for i in range(peer_count):
        peer_port = serv.recv(4)
        peer_port = struct.unpack('!I', peer_port)[0]
        peers.append(peer_port)

    print(f'Peers: {peers}')

    return serv

# --------- THREADS ---------
def get_updates(serv: socket.socket):
    while True:
        try:
            message = serv.recv(4)
            if not message:
                break

            message = struct.unpack('!I', message)[0]
            if message == NEW_CLIENT:
                new_port = serv.recv(4)
                new_port = struct.unpack('!I', new_port)[0]
                peers_mtx.acquire()
                peers.append(new_port)
                peers_mtx.release()

                print(f'Client {new_port} has connected')
                print('> ')
            elif message == CLIENT_DEPARTURE:
                departed_port = serv.recv(4)
                departed_port = struct.unpack('!I', departed_port)[0]

                peers_mtx.acquire()
                peers.remove(departed_port)
                peers_mtx.release()

                print(f'Client {departed_port} has disconnected')
                print('> ', sep = "")
        except socket.error:
            break

def receive_messages(udp_socket: socket.socket):
    while True:
        try:
            while not stop_event.is_set():
                message = udp_socket.recv(1024).decode()
                print(message)
                print('> ', sep = " ")
            break
        except socket.timeout:
            continue

def main():
    serv = connect_to_server()

    updates_thread = threading.Thread(target=get_updates, args=(serv,))
    updates_thread.start()

    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(('localhost', assigned_port))

    messages_thread = threading.Thread(target=receive_messages, args=(udp_socket,))
    messages_thread.start()

    udp_socket.settimeout(1)
    while True:
        try:
            while not stop_event.is_set():
                message = input('> ')
                if message == QUIT:
                    serv.send(QUIT.encode())
                    stop_event.set()
                    break

                peers_mtx.acquire()
                for peer in peers:
                    udp_socket.sendto(message.encode(), ('localhost', peer))
                peers_mtx.release()
            break
        except socket.timeout:
            continue

    serv.close()
    updates_thread.join()
    messages_thread.join()

if __name__ == '__main__':
    main()