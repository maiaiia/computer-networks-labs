"""
server <-- TCP ---> client

server announces new client arrivals / departures
clients announce the server when they leave


client <-- UDP --> client

messages sent between clients are forwarded via udp
server does not have access to messages

"""
import socket, threading, struct

# ------------------ codes ------------------
OK = 200
NEW_CLIENT = 205
CLIENT_ERROR = 400
REMOVE_CLIENT = 405
SHUTDOWN = 500

# --------------- server info ---------------
SERVER_PORT = 1234
SERVER_IP = 'localhost'

# ------------ common resources -------------
threads = []
clients = {} #{socket: UDP_port}
mtx = threading.Lock() # can only add / remove a client at a time

# -------------------------------------------
def select_unused_udp_port(client_socket): #would probably be better to just have the server assign an unused port to client
    while True:
        requested_port = client_socket.recv(4)
        requested_port = struct.unpack('!I', requested_port)[0]

        mtx.acquire()
        if (requested_port == SERVER_PORT) or (requested_port in clients.values()):
            client_socket.send(struct.pack('!I', CLIENT_ERROR))
            mtx.release()
            continue

        client_socket.send(struct.pack('!I', OK))
        clients[client_socket] = requested_port
        mtx.release()
        break
    print(f'Client {client_socket.getpeername()} selected port number {requested_port}')
    return requested_port

def send_current_client_list(client_socket, client_port):
    number_of_clients = len(clients) - 1
    client_socket.send(struct.pack('!I', number_of_clients))
    for port in clients.values():
        if port == client_port:
            continue
        client_socket.send(struct.pack('!I', port))
    print(f'Sent list of clients to {client_socket.getpeername()}')

def notify_new_arrival(client_socket, client_port):
    for client in clients.keys():
        if client == client_socket:
            continue
        client.send(struct.pack('!I', NEW_CLIENT))
        client.send(struct.pack('!I', client_port))
    print(f'Notified clients of {client_socket.getpeername()}\'s arrival')

def notify_departure(client_socket, client_port):
    for client in clients.keys():
        if client == client_socket:
            continue
        client.send(struct.pack('!I', REMOVE_CLIENT))
        client.send(struct.pack('!I', client_port))
    print(f'Notified clients of {client_socket.getpeername()}\'s departure')

def add_new_client(client_socket):
    # client must first select an unused udp port (and be added to the list of clients)
    client_port = select_unused_udp_port(client_socket)

    mtx.acquire() #all the operations listed below need to be atomic
    # announce new client of existing clients
    send_current_client_list(client_socket, client_port)
    # announce existing clients of new client
    notify_new_arrival(client_socket, client_port)
    mtx.release()
    print(f'Added new client {client_socket.getpeername()} successfully')
    return client_port

def remove_client(client_socket):
    #make this whole thing atomic in order to avoid adding a new client with the previous client's UDP port
    # before finalizing removal

    # remove client from client list
    mtx.acquire() # a rw lock would be better
    client_port=clients.pop(client_socket)
    # notify other clients of departure
    notify_departure(client_socket, client_port)
    mtx.release()
    print(f'Removed client {client_socket.getpeername()} successfully')
    client_socket.close()

# -------------------------------------------

def handle_client(client_socket):
    client_port = add_new_client(client_socket)
    message = client_socket.recv(1024)

    if not message:
        # client left
        remove_client(client_socket)
        return
    message = struct.unpack('!I', message)[0]
    if message == SHUTDOWN: # no need to notify departure
        client_socket.close()
        return
    else:
        # error?? weird??? idk what to do?? this should never happen
        print(f'Unexpected error in handle_client{client_port}: {message}')

    client_socket.close()

def main():
    global threads, clients

    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.bind((SERVER_IP, SERVER_PORT))
    rdv_s.listen(5)

    print(f'Server listening on port {SERVER_PORT}')
    try:
        while True:
            client_socket, _ = rdv_s.accept() # hostaddr (assume everything is run on localhost), port
            print(f'New connection from {client_socket.getpeername()}')
            client_thread = threading.Thread(target=handle_client, args=(client_socket,))
            threads.append(client_thread)
            client_thread.start()

    except KeyboardInterrupt:
        pass
    finally:
        print("Shutting down...")
        # tell remaining clients to shut down
        for client in clients.keys():
            client.send(struct.pack('!I', SHUTDOWN)) #shutdown will be handled by thread

        # join client threads
        for thread in threads:
            thread.join()

        print("Shut down complete")

if __name__ == '__main__':
    main()

