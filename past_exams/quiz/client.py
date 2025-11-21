import random
import socket, threading
import struct
import time

BROADCAST_IP = '192.168.39.255'
IP = 'localhost'

BROADCAST_PORT = 7777
TCP_PORT = 1234

question_count = -1
questions = []

def get_quiz():
    global question_count, questions
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(('', BROADCAST_PORT))
    quiz = udp_socket.recvfrom(1024)[0].decode()
    udp_socket.close()
    print(f'The quiz is: {quiz}')
    questions = quiz.split(';')
    question_count = len(questions)

def send_answers():
    random.seed(time.time())
    tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_socket.connect((IP, TCP_PORT))
    for i in range(question_count):
        tcp_socket.send(struct.pack('!I', i))
        ans = random.randint(0,1)
        tcp_socket.send(struct.pack('!I', ans))
        print(f'Question: {questions[i]}, ans: {ans}')
        time.sleep(2)

    message = tcp_socket.recv(1024).decode()
    tcp_socket.close()

    print(message)

def main():
    get_quiz()
    send_answers()

if __name__ == "__main__":
    main()