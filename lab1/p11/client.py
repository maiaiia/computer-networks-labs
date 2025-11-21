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
    person = Person("Pedro", "Pascal", 'M', 50)

    serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serv.connect((SERVER_IP, SERVER_PORT))
    print('Connected to server')

    person_string = pickle.dumps(person)
    serv.sendall(person_string)
    print(f'Sent\n{person}')
    person_string = b''
    while True:
        data = serv.recv(1024)
        if not data:
            serv.close()
            break
        person_string += data
    received_person = pickle.loads(person_string)
    print(f'Received\n{received_person}')

if __name__ == '__main__':
    main()