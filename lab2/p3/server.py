import random, socket, struct, threading

# ------------ SHARED ------------
SERVER_IP = 'localhost'
SERVER_PORT = 1203

# -------- SERVER SPECIFIC --------
RANDOM_VALUE = -1
BEST_GUESS = 99999999
mtx = threading.Lock()
game_over_event = threading.Event()

# -------- HELPER FUNCTIONS -----------

def game_setup():
    global RANDOM_VALUE, BEST_GUESS
    # select random float between 0 and 10
    RANDOM_VALUE = random.random() * 10
    BEST_GUESS = 99999999

    print(f'Starting new game...\t\nRANDOM_VALUE: {RANDOM_VALUE}')

    game_over_event.clear()

def select_winner():
    game_over_event.set()
    print(f'BEST GUESS: {BEST_GUESS}')

# -------- THREAD HANDLERS -----------

# one guess per client for now
def handle_client(client_socket: socket.socket):
    global RANDOM_VALUE, BEST_GUESS, mtx
    # get client guess
    guess = client_socket.recv(4)
    guess = struct.unpack('!f', guess)[0]
    mtx.acquire()
    if abs(guess - RANDOM_VALUE) < abs(BEST_GUESS - RANDOM_VALUE):
        BEST_GUESS = guess
    mtx.release()


    game_over_event.wait()
    if BEST_GUESS == guess: #winner
        message = f'You have the best guess with an error of {RANDOM_VALUE - guess}'
        print(f'client {client_socket.getpeername()} is the winner!')
    else:
        message = f'You lost!'

    client_socket.sendall(message.encode())
    client_socket.close()

def main():
    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((SERVER_IP, SERVER_PORT))
    rdv_s.listen(10)
    rdv_s.settimeout(10) # when the serv had not received any new connection for >10 sec, end current game

    print("Listening on port %d" % SERVER_PORT)

    threads = []

    game_setup()
    try:
        while True:
            try:
                client_socket, client_address = rdv_s.accept()
                print(f'client {client_address} connected.')
                thread = threading.Thread(target=handle_client, args=(client_socket,))
                threads.append(thread)
                thread.start()

            except socket.timeout: # no more new clients
                select_winner()
                # wait for all threads to finish
                for thread in threads:
                    thread.join()

                game_setup() #prepare for new game
                continue
    except KeyboardInterrupt:
        select_winner()
        for thread in threads:
            thread.join()

        # no new games


if __name__ == '__main__':
    main()