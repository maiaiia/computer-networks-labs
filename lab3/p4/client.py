import socket, threading, struct, random
from os import close

# ------------------ codes ------------------
OK = 200
NEW_CLIENT = 205
CLIENT_ERROR = 400
REMOVE_CLIENT = 405
SHUTDOWN = 500

# --------------- server info ---------------
SERVER_PORT = 1234
SERVER_IP = 'localhost'

# -------------------------------------------

UDP_PORT = -1 # to be provided by the server
peers = [] # peer ports
peer_mutex = threading.Lock()
close_event = threading.Event()

# -------------------------------------------
def select_port(server: socket.socket):
    global UDP_PORT
    while True:
        chosen_port = random.randint(1024, 9999) #literally just have the server randomly try and select the server
        server.send(struct.pack('!I', chosen_port))
        code = server.recv(4)
        code = struct.unpack('!I', code)[0]
        if code == OK:
            UDP_PORT = chosen_port
            break
        elif code == CLIENT_ERROR:
            continue
        else:
            print("An unknown error occurred while trying to select a port.")
    print(f'Assigned UDP port: {UDP_PORT}')

def add_peers(server: socket.socket):
    peer_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_count = server.recv(4)
    client_count = struct.unpack('!I', client_count)[0]
    for _ in range(client_count):
        peer_port = server.recv(4)
        peer_port = struct.unpack('!I', peer_port)[0]
        peers.append(peer_port)

    print('Added peers: ')
    for peer in peers:
        print(peer, sep = " ")
    print()
    return peer_socket

def send_messages_to_peers(peer_socket: socket.socket):
    # message will automatically be tagged with UDP_PORT
    # to make identifying client easier (cause i didn't save client addresses and stuff, only ports)
    global peers
    peer_socket.settimeout(1.0)

    while not close_event.is_set():
        try:
            message = input()
            message = str(UDP_PORT) + message
            peer_mutex.acquire()
            for peer in peers:
                peer_socket.sendto(message.encode(), ('localhost', peer))
            peer_mutex.release()
        except socket.timeout:
            continue
        except Exception as e:
            print(e)
            break

def listen_for_peer_messages():
    global UDP_PORT
    # create rendez-vous socket to receive messages from peers and just print them
    recv_msg_port = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    recv_msg_port.bind(('localhost', UDP_PORT))
    recv_msg_port.settimeout(1.0)

    while not close_event.is_set():
        try:
            data, _ = recv_msg_port.recvfrom(1024)
            data = data.decode('utf-8')
            port = data[:4]
            print(port+": " + data[4:]) # no checking for errors cause i don't wanna
        except socket.timeout:
            continue
        except Exception as e:
            print(e)
            break
    recv_msg_port.close()

def listen_server(server_socket: socket.socket):
    server_socket.settimeout(1.0)

    while not close_event.is_set():
        try: # possible deadlock but oh well
            message = server_socket.recv(4)
            message = struct.unpack('!I', message)[0]
            if message == NEW_CLIENT:
                new_client_port = server_socket.recv(4)
                new_client_port = struct.unpack('!I', new_client_port)[0]
                peer_mutex.acquire()
                peers.append(new_client_port)
                peer_mutex.release()
                print(f'INFO: Client {new_client_port} joined the chat')
            elif message == REMOVE_CLIENT:
                old_client_port = server_socket.recv(4)
                old_client_port = struct.unpack('!I', old_client_port)[0]
                peer_mutex.acquire()
                peers.remove(old_client_port)
                peer_mutex.release()
                print(f'INFO: Client {old_client_port} left the chat')
            elif message == SHUTDOWN:
                server_socket.send(struct.pack('!I', SHUTDOWN))
                close_event.set()
                server_socket.close()
        except socket.timeout:
            continue
        except Exception as e:
            print(e)
            break

"""
threads:
- listen for peer messages
- send messages to peers
- listen for updates from server
"""

def main():
    global UDP_PORT, SERVER_PORT, SERVER_IP
    # connect to server via tcp
    server = socket.create_connection((SERVER_IP, SERVER_PORT))
    print('Connected to server')
    select_port(server)
    peer_socket = add_peers(server)

    listener = threading.Thread(target=listen_for_peer_messages)
    sender = threading.Thread(target=send_messages_to_peers, args=(peer_socket,))
    server_listener = threading.Thread(target=listen_server, args=(server,))
    try:
        listener.start()
        sender.start()
        server_listener.start()
        while not close_event.is_set():
            continue
    except KeyboardInterrupt:
        pass
    finally:

        print("exiting chatroom...")

        server_listener.join()
        sender.join()
        listener.join()

        server.close()
        peer_socket.close()
        print("exit successful")


if __name__ == '__main__':
    main()