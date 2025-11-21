import socket, struct, threading, random
import time

# --------- CONSTANTS -----------
SERVER_IP = 'localhost'
SERVER_TCP_PORT = 1234
SERVER_UDP_PORT = 1236
SEP = "@@@"

OK = 200
CLIENT_ERROR = 400
CONNECTION_SUCCESSFUL = "Conectare reusita. Trecem pe UDP"

# --------- GLOBAL VARIABLES ------------
usernames = []
usr_mtx = threading.Lock()

def assign_username(client_socket):
    while True:
        username = client_socket.recv(1024).decode()
        usr_mtx.acquire()
        if username not in usernames:
            usernames.append(username)
            usr_mtx.release()
            client_socket.send(struct.pack('!I', OK))
            break
        else:
            client_socket.send(struct.pack('!I', CLIENT_ERROR))
        usr_mtx.release()


def handle_client(client_socket: socket.socket):
    assign_username(client_socket)
    client_socket.send(CONNECTION_SUCCESSFUL.encode())
    client_socket.close()


def udp_worker(udp_socket: socket.socket):
    while True:
        message, address = udp_socket.recvfrom(1024)
        print(f'{message}')



def main():
    threads = []

    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind((SERVER_IP, SERVER_UDP_PORT))

    udp_thread = threading.Thread(target=udp_worker, args=(udp_socket,))
    udp_thread.start()

    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((SERVER_IP, SERVER_TCP_PORT))

    rdv_s.listen(5)
    print("Listening...")

    while True:
        client, address = rdv_s.accept()
        print(f'Accepted connection with {address}')
        client_thread = threading.Thread(target=handle_client, args=(client,))
        client_thread.start()
        threads.append(client_thread)




if __name__ == '__main__':
    main()
