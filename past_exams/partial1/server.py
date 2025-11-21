import random
import socket, threading, time
import struct

# ---------- CONSTANTS -----------
SERVER_IP = 'localhost'
SERVER_TCP_PORT = 1234
SERVER_UDP_PORT = 1235

# ------- GLOBAL VARIABLES -------
number = ""
digit_count = -1
winner = -1

# -------- CLIENT INFO -----------
clients = []
ports_mtx = threading.Lock()

# -------- HELPER METHODS --------
def generate_random_number():
    global number, digit_count
    random.seed(time.time())
    digit_count = random.randint(5, 10)
    number = str(random.randint(1,9))
    for i in range(digit_count - 1):
        number += str(random.randint(0,9))

def select_unused_port():
    global clients, ports_mtx

    while True:
        ports_mtx.acquire()
        port = random.randint(1236, 65535)
        if port not in client_ports:
            client_ports.append(port)
            ports_mtx.release()
            return port
        ports_mtx.release()


# -------- THREADING STUFF --------
winner_event = threading.Event()

def handle_client(client_socket:socket.socket):
    global winner
    # select an unused port for the client
    client_port = select_unused_port()
    print(f'Assigned port {client_port} to {client_socket.getpeername()}')

    client_socket.send(struct.pack("!I", client_port))
    client_socket.send(struct.pack("!I", digit_count))

    client_number = "-" * digit_count
    client_socket.settimeout(10)
    while not winner_event.is_set():
        digit = client_socket.recv(4)
        digit = struct.unpack("!I", digit)[0]
        digit = str(digit)

        positions = []
        for i in range(digit_count):
            if number[i] == digit:
                positions.append(i)
                client_number = client_number[:i] + digit + client_number[i+1:]

        pos_number = len(positions)
        client_socket.send(struct.pack("!I", pos_number))
        for pos in positions:
            client_socket.send(struct.pack("!I", pos))

        client_socket.send(client_number.encode())
        if '-' not in client_number and not winner_event.is_set():
            winner_event.set()
            winner = client_port

        print(f'Client {client_port}\'s current number: {client_number}')

def announce_winner():
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind((SERVER_IP, SERVER_UDP_PORT))
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    winner_event.wait()

    winner_message = "You Win!"
    loser_message = "You Lose! The number was " + number
    for port in clients:
        if port == winner:
            udp_socket.sendto(winner_message.encode(), (SERVER_IP, port))
        else:
            udp_socket.sendto(loser_message.encode(), (SERVER_IP, port))

    udp_socket.close()
    print(f"{winner} wins!")

# ----------- MAIN ------------

def main():
    global number, digit_count, clients
    generate_random_number()
    print(f'Generated number: {number}')

    announce_winner_thread = threading.Thread(target=announce_winner, daemon=True)
    announce_winner_thread.start()

    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.settimeout(10)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((SERVER_IP, SERVER_TCP_PORT))
    rdv_s.listen(5)

    print("Listening...")
    threads = [announce_winner_thread]
    while True:
        try:
            while not winner_event.is_set(): #accept new clients only if there have not been any winners yet
                client_socket, client_address = rdv_s.accept()
                print("Got connection from", client_address)
                client_thread = threading.Thread(target=handle_client, args=(client_socket,))
                client_thread.start()
                threads.append(client_thread)
            break
        except socket.timeout:
            continue

    for thread in threads:
        thread.join()



if __name__ == '__main__':
    main()