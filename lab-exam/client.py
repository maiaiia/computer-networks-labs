"""
connect to server via tcp
send udp port number to server via tcp
get udp port numbers of peers
get a list of candidate room names (strings) that might be free in the building


students send to their peers the intent to go to a room
    - UDP message -> name of room
peers that know a room is about to be checked keep said room low priority
    - pop room from list of rooms then append it to the end of the list

student sends the number of people found in the room
    - a randomly generated number, between 0 and 100
AFTER it sends the number of people found in the room,
it waits for the server to say whether an empty room has been found or not

client also listens for late joiners
"""

import socket, threading, struct, random, time

# TODO - change codes to characters!!!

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

# ------- MISC -------
peers = []
peers_mtx = threading.Lock()
assigned_port = -1

rooms: list[str] = []
rooms_mtx = threading.Lock()
stop_event = threading.Event()

def select_port(serv: socket.socket):
    global assigned_port
    while True:
        assigned_port = input("Enter a port number between 1025 and 65535: ")
        try:
            assigned_port = int(assigned_port)
            if assigned_port < 1025 or assigned_port > 65535:
                raise ValueError
        except ValueError:
            print("Please enter a valid port number.")
            continue

        serv.send(struct.pack('!I', assigned_port))
        code = serv.recv(4)
        code = struct.unpack('!I', code)[0]
        if code == OK:
            break
        print("Port number already in use. ")
def connect_to_server():
    global peers, assigned_port, rooms
    serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serv.connect((SERVER_IP, SERVER_PORT))

    select_port(serv)
    print(f'Assigned port: {assigned_port}')

    # get peers
    peer_count = serv.recv(4)
    peer_count = struct.unpack('!I', peer_count)[0]
    print(f'Peer count: {peer_count}')

    for i in range(peer_count):
        peer_port = serv.recv(4)
        peer_port = struct.unpack('!I', peer_port)[0]
        peers.append(peer_port)

    print(f'Peers: {peers}')

    # get room numbers
    room_string = ""
    while True:
        data = serv.recv(1024).decode()
        room_string += data
        if END_MARKER in data:
            break
    rooms = room_string.split(END_MARKER)[0].split(SEP)
    rooms = rooms[:-1]
    print(f'Rooms: {rooms}')
    return serv

# --------- THREADS ---------
"""
def get_updates(serv: socket.socket):
    while not stop_event.is_set():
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
                print(f'New student: {new_port}')
            elif message == CLIENT_DEPARTURE:
                departed_port = serv.recv(4)
                departed_port = struct.unpack('!I', departed_port)[0]

                peers_mtx.acquire()
                peers.remove(departed_port)
                peers_mtx.release()
                print(f'Departed student: {departed_port}')
            elif message == KEEP_SEARCHING:
                print(f'Room has not been found yet.')
            elif message == FOUND:
                print(f'Room found.')
                stop_event.set()
                room_name = serv.recv(1024).decode()
                print(f'Empty room name: {room_name}')
                raise socket.timeout # need a socket error to end

        except socket.error:
            break
            
"""

def get_peer_messages(udp_socket: socket.socket):
    # receive room names from peers
    global rooms
    while not stop_event.is_set():
        try:
            while not stop_event.is_set():
                try:
                    room, peer = udp_socket.recvfrom(1024)
                except Exception:
                    break
                room = room.decode()
                print(f'peer {peer} is heading toward room {room}')
                rooms_mtx.acquire()
                rooms.remove(room) # move room to the end of the list
                rooms.append(room)
                rooms_mtx.release()
            break
        except socket.timeout:
            continue

def main():
    global rooms, rooms_mtx
    random.seed(time.time())

    serv = connect_to_server()

    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(('localhost', assigned_port))

    messages_thread = threading.Thread(target=get_peer_messages, args=(udp_socket,))
    messages_thread.start()

    # all that's left to do is checking rooms
    while not stop_event.is_set():
        # select room
        rooms_mtx.acquire()
        room = rooms[0]
        rooms = rooms[1:] + [room] # move room to visit to the end of the list
        rooms_mtx.release()

        # tell peers about room selection
        peers_mtx.acquire()
        for peer in peers:
            udp_socket.sendto(room.encode(), ('localhost', peer)) #maybe change protocol to not have room names all mixed up
        peers_mtx.release()
        # actually visit the room
        inside = random.randint(0, 20) #TODO change probability
        print(f'Visited room {room} and found {inside} people inside')

        # notify the server about the state of the room
        serv.send(struct.pack('!I', inside))
        serv.send(room.encode())
        code = serv.recv(4)
        if not code:
            break
        code = struct.unpack('!I', code)[0]
        if code == FOUND:
            stop_event.set()
            break
        time.sleep(1)

    print('Room has been found.')
    room = serv.recv(1024).decode()
    print(room)

    serv.close()
    udp_socket.close()
    messages_thread.join()

if __name__ == '__main__':
    main()