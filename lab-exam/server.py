"""
accepts tcp connections from clients
validates udp port sent by client
sends peers to client
sends a list of candidate rooms


server also handles late joiners
"""

import socket, threading, struct, random, time

# ------ CODES -------
OK = 200
CLIENT_ERROR = 400
NEW_CLIENT = 205
CLIENT_DEPARTURE = 405

SEP = "@@@"
END_MARKER = "###"

KEEP_SEARCHING = 1
FOUND = 2

# ------ CONST -------
SERVER_PORT = 7000
SERVER_IP = 'localhost'

rooms = ["Room 1", "Physics 404", "Chem 100", "Amphitheatre", "Lab 101", "Lab 102", "Lab 103", "CompSci 10", "Chem 200"]

#------- RES --------
clients: dict[int,socket.socket] = {}
client_mtx = threading.Lock()

end_event = threading.Event()
empty_room = ""

# ------- MISC --------
def assign_port(client_socket):
    # mutex already acquired when this function is called
    global clients
    while True:
        port = client_socket.recv(4)
        port = struct.unpack("!I", port)[0]

        if port not in clients:
            clients[port] = client_socket
            client_socket.send(struct.pack("!I", OK))
            return port
        client_socket.send(struct.pack("!I", CLIENT_ERROR))
def notify_arrival(new_port):
    # mutex already acquired
    peer_count = len(clients) - 1
    clients[new_port].send(struct.pack("!I", peer_count))

    for port in clients.keys():
        if port == new_port:
            continue
        """ NO 
        # notify new client arrival to peers
        sock = clients[port]
        sock.send(struct.pack("!I", NEW_CLIENT))
        sock.send(struct.pack("!I", new_port))
        """
        # notify new client of existing peer
        clients[new_port].send(struct.pack("!I", port))

def notify_departure(old_port): #TODO this does not work rn
    #mutex already acquired
    clients.pop(old_port)
    """ NO NEED TO NOTIFY PEERS
    for sock in clients.values():
        sock.send(struct.pack("!I", CLIENT_DEPARTURE))
        sock.send(struct.pack("!I", old_port))
    """

# ------- THREAD HANDLERS --------
def handle_client(client_socket: socket.socket):
    global empty_room
    client_mtx.acquire()
    client_port = assign_port(client_socket)
    print(f'Student {client_port} connected')
    client_mtx.release()
    # get list of peers
    notify_arrival(client_port)

    # send list of rooms to new client
    for room in rooms:
        message = room + SEP
        client_socket.sendall(message.encode())
    client_socket.sendall(END_MARKER.encode())


    # all done, now we wait for the student to send info about the rooms they check
    while True:
        # get room name and number of students found
        students_count = client_socket.recv(4)
        if not students_count:
            break
        room_name = client_socket.recv(1024).decode()
        if not room_name: #handle ungraceful exits
            break
        students_count = struct.unpack("!I", students_count)[0]

        if end_event.is_set():
            client_socket.sendall(struct.pack("!I", FOUND))
            client_socket.sendall(empty_room.encode())
            break

        elif students_count == 0: #empty room found
            empty_room = room_name
            end_event.set()
            client_socket.sendall(struct.pack("!I", FOUND))
            client_socket.sendall(empty_room.encode())
            break
        else:
            client_socket.sendall(struct.pack("!I", KEEP_SEARCHING))


    print(f'Student {client_port} disconnected')
    client_mtx.acquire()
    notify_departure(client_port)
    client_mtx.release()
    client_socket.close()

def main():
    random.seed(time.time())

    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((SERVER_IP, SERVER_PORT))
    rdv_s.listen(5)
    print("Listening...")

    rdv_s.settimeout(1)

    while not end_event.is_set():
        try:
            client_socket, client_address = rdv_s.accept()
            client_thread = threading.Thread(target=handle_client, args=(client_socket,), daemon=True)
            client_thread.start()
        except socket.timeout:
            continue

    rdv_s.close()

    time.sleep(3)


if __name__ == '__main__':
    main()

