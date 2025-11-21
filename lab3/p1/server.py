import socket
# -------- SERVER INFO ---------
SERVER_IP = 'localhost'
SERVER_PORT = 1234

def main():
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind((SERVER_IP, SERVER_PORT))

    while True:
        msg, client = udp_socket.recvfrom(1024)
        udp_socket.sendto(msg, client)
        print(f'received message {msg.decode()} from {client}')


if __name__ == '__main__':
    main()