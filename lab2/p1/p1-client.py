import socket, struct

SERVER_IP = 'localhost'
SERVER_PORT = 1234

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.connect((SERVER_IP, SERVER_PORT))

    to_send = input("Enter a command: ")
    server.send(to_send.encode())

    # receive exit status of command via a short integer
    exit_code = server.recv(4)
    exit_code = struct.unpack('!I', exit_code)[0]

    output = ""
    while True:
        buff = server.recv(1024)
        if not buff:
            break
        output += buff.decode()

    server.close()
    print(f'Exit code: {exit_code}')
    print(output)

if __name__ == '__main__':
    main()
