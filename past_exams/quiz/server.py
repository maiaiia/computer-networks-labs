import socket, threading, struct, time

# -----------------------------
BROADCAST_IP = '192.168.39.255'
IP = 'localhost'

BROADCAST_PORT = 7777
TCP_PORT = 1234

# --------- GLOBAL ------------
question_count = -1
quiz = ""
answers = []

# --------- THREADING ---------

start_broadcast_event = threading.Event()
stop_broadcast_event = threading.Event()

# --------- HELPERS -------
def generate_test():
    global question_count, quiz, answers
    # sets the number of questions the questions themselves and the list of correct answers
    question_count = 3
    quiz = "10+2;4/3;3+1"
    answers = [1, 1, 1]

# -------- THREAD HANDLERS --------

def broadcast_test():
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # udp_socket.bind((IP, 0))

    start_broadcast_event.wait()
    times_sent = 0
    while times_sent != 6:
        print('Sending quiz...')
        udp_socket.sendto(quiz.encode(), (BROADCAST_IP, BROADCAST_PORT))
        times_sent += 1
        time.sleep(2)

    stop_broadcast_event.set()
    udp_socket.close()

def handle_client(client_socket: socket.socket):
    client_score = 0
    for i in range(question_count):
        question_id = client_socket.recv(4)
        question_id = struct.unpack('!I', question_id)[0]

        answer = client_socket.recv(4)
        answer = struct.unpack('!I', answer)[0]

        # print(f'Client answer: {question_id} - {answer}')
        if answers[question_id] == answer:
            client_score += 1

    message = f'Your score is {client_score}. The correct answers were {answers}.'
    client_socket.sendall(message.encode())
    client_socket.close()

def main():
    generate_test()
    broadcast_thread = threading.Thread(target=broadcast_test)
    broadcast_thread.start()

    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((IP, TCP_PORT))
    rdv_s.listen(5)
    rdv_s.settimeout(1)

    threads = []
    start_broadcast_event.set()
    while True:
        try:
            while not stop_broadcast_event.is_set():
                client, address = rdv_s.accept()
                client_thread = threading.Thread(target=handle_client, args=(client,))
                client_thread.start()
                threads.append(client_thread)
            break
        except socket.timeout:
            continue

    rdv_s.close()
    broadcast_thread.join()

    # wait for all clients to finish
    for thread in threads:
        thread.join()


if __name__ == "__main__":
    main()