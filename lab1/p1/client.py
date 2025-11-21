import socket, struct

# --------------- SERVER INFO ---------------
SERVER_IP = 'localhost'
SERVER_PORT = 1101

def main():
    numbers = [1,2,3,4,5,6,7,8,10]
    count = len(numbers)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, SERVER_PORT))

    sock.send(struct.pack('!I',count))
    for number in numbers:
        sock.send(struct.pack('!I',number))

    suma = sock.recv(4)
    suma = struct.unpack('!I',suma)[0]
    sock.close()
    print(f'The sum is: {suma}')

if __name__ == '__main__':
    main()