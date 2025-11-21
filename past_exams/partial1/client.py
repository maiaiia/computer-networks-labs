import socket, threading, struct
import random
import time

"""
2 types of messages:
- 
"""

# ---------- CONSTANTS -----------
SERVER_IP = 'localhost'
SERVER_TCP_PORT = 1234
SERVER_UDP_PORT = 1235

# ------- GLOBAL VARIABLES -------
digit_count = -1
assigned_port = -1
message = ''

# -------- THREADING STUFF --------
winner_event = threading.Event()

# --------- HELPER METHODS -------
def establish_connection():
    global assigned_port, digit_count
    # receive port and digit count
    server_tcp_socket = socket.create_connection((SERVER_IP, SERVER_TCP_PORT))
    assigned_port = server_tcp_socket.recv(4)
    digit_count = server_tcp_socket.recv(4)

    assigned_port = struct.unpack("!I", assigned_port)[0]
    digit_count = struct.unpack("!I", digit_count)[0]

    print(f'Player ID: {assigned_port}')
    return server_tcp_socket

def guess(tcp_socket: socket.socket):
    random.seed(time.time())
    tcp_socket.settimeout(10)
    while True:
        try:
            while not winner_event.is_set():
                time.sleep(5)
                # select a random digit
                digit = random.randint(0, 9)
                print(f'Guess: {digit}')
                tcp_socket.send(struct.pack("!I", digit))

                number_of_positions = tcp_socket.recv(4)
                if not number_of_positions:
                    break
                number_of_positions = struct.unpack("!I", number_of_positions)[0]
                print(f'Digit found on {number_of_positions} positions: ')

                for i in range(number_of_positions):
                    position = tcp_socket.recv(4)
                    position = struct.unpack("!I", position)[0]
                    print(position, sep=" ")

                number = tcp_socket.recv(1024).decode("utf-8")
                print(f'\nNumber: {number}')
            break
        except socket.timeout:
            continue

def listen(udp_socket: socket.socket):
    global message
    message = udp_socket.recvfrom(1024)[0]
    message = message.decode()
    winner_event.set()


def main():
    global digit_count, assigned_port, message

    tcp_socket = establish_connection() # get a port number and the digit count

    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(('localhost', assigned_port))

    guess_thread = threading.Thread(target=guess, args = (tcp_socket,))
    listener_thread = threading.Thread(target=listen, args = (udp_socket,))
    listener_thread.start()
    guess_thread.start()

    guess_thread.join()
    listener_thread.join()

    tcp_socket.close()
    udp_socket.close()

    print(message)


if __name__ == "__main__":
    main()