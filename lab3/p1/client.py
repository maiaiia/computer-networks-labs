import socket, time

CLIENT_PORT = 2200

def main():
    server_port = int(input("Enter server port: "))
    message = "PING"
    encoded = message.encode()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(('localhost', CLIENT_PORT))

    while True:
        start_time = time.time()
        s.sendto(encoded, ('127.0.0.1', server_port))
        received_message, _ = s.recvfrom(1024)
        end_time = time.time()

        received_message = received_message.decode()
        if received_message != message:
            print("Error")
        else:
            print(f'Round Trip Time: {end_time - start_time}')
        time.sleep(1.0)


if __name__ == '__main__':
    main()