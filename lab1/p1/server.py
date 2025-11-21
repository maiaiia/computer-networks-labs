import socket, struct

# --------------- SERVER INFO ---------------
SERVER_IP = 'localhost'
SERVER_PORT = 1101

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((SERVER_IP, SERVER_PORT))
    sock.listen(5)

    print("Listening...")
    while True:
        client, addr = sock.accept()
        print(f'Accepted connection from {addr}')
        to_read = client.recv(4)
        to_read = struct.unpack('!I', to_read)[0]
        s = 0
        for _ in range(to_read):
            num = struct.unpack('!I', client.recv(4))[0]
            s += num

        client.send(struct.pack('!I', s))
        client.close()

if __name__ == '__main__':
    main()