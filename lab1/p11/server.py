import pickle, socket

# ------------ SHARED ------------
SERVER_IP = 'localhost'
SERVER_PORT = 1111

class Person:
    def __init__(self, first_name, last_name, gender, age):
        self.__first_name = first_name
        self.__last_name = last_name
        self.__gender = gender
        self.__age = age

    def get_age(self):
        return self.__age

    def increase_age(self):
        self.__age += 1

    def __str__(self):
        return f'{self.__first_name} {self.__last_name}\n\tage: {self.__age}\n\tgender: {self.__gender}'

def main():
    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((SERVER_IP, SERVER_PORT))
    rdv_s.listen(5)
    print("Listening...")

    while True:
        client, addr = rdv_s.accept()
        client.settimeout(1.0)
        print(f'Accepted connection from {addr}')
        person_str = b''
        while True:
            try:
                data = client.recv(1024)
                person_str += data
            except socket.timeout:
                break

        person = pickle.loads(person_str)
        print(f'Received\n{person}')
        person.increase_age()
        client.sendall(pickle.dumps(person))
        print(f'Sent\n{person}')
        client.close()
        print(f'Closed connection from {addr}')

if __name__ == '__main__':
    main()