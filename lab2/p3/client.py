import socket, struct, time
import sys

# ------------ SHARED ------------
SERVER_IP = 'localhost'
SERVER_PORT = 1203

def main():
    guess = float(input('Enter a float between 0 and 10: '))
    # enter guess before connecting to the server to avoid having a client blocking the server
    login_attempts = 0
    while True:
        try:
            serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            serv.connect((SERVER_IP, SERVER_PORT))
            print('Connected to server')
            break
        except ConnectionRefusedError:
            print('Waiting for current game to finish')
            login_attempts += 1
            if login_attempts == 5:
                print('Server is offline')
                sys.exit()
            time.sleep(2)

    serv.send(struct.pack('!f', guess))
    reply = ""
    while True:
        data = serv.recv(1024)
        if not data:
            serv.close()
            break
        reply += data.decode()

    print(reply)

if __name__ == '__main__':
    main()