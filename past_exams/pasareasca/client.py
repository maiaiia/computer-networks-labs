import socket, struct

# --------- CONSTANTS -----------
SERVER_IP = 'localhost'
SERVER_TCP_PORT = 1234
SERVER_UDP_PORT = 1236

SEP = "@@@"
OK = 200
CLIENT_ERROR = 400

# -------------------------------

def select_username(server_socket: socket.socket):
    while True:
        username = input('Enter username: ')
        server_socket.sendall(username.encode())
        code = server_socket.recv(4)
        code = struct.unpack('!I', code)[0]
        if code == OK:
            return username
        else:
            print('Invalid username. Try again.')

def play(username):
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print("Connected to server via UDP")

    while True:
        message = username + SEP + input('Enter message to encrypt: ')
        udp_socket.sendto(message.encode(), (SERVER_IP, SERVER_UDP_PORT))

def main():
    server_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_tcp.connect((SERVER_IP, SERVER_TCP_PORT))
    print('Connected to server')
    username = select_username(server_tcp)
    message = server_tcp.recv(1024).decode()
    print(message)
    server_tcp.close()

    play(username)






if __name__ == '__main__':
    main()
