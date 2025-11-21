import socket, struct, os

# -------------------------
SERVER_IP = 'localhost'
SERVER_PORT = 1113
END_MARKER = '@@@'

CLIENT_DIR = os.path.abspath("client_files")

def get_file_info():
    file_name = input("Enter file name: ")
    return file_name, CLIENT_DIR + "/" + file_name

def main():
    serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serv.connect((SERVER_IP, SERVER_PORT))
    print("Connected to server")

    while True:
        try:
            file_name, abs_file_path = get_file_info()
            file = open(abs_file_path, "rb")
            break
        except FileNotFoundError:
            print("File not found")


    serv.sendall((file_name + END_MARKER).encode())
    for line in file:
        serv.sendall(line)

    file.close()
    print("File sent")
    serv.close()
    print("Disconnected from server")


if __name__ == '__main__':
    main()