import socket, struct, os, subprocess

# -------------------------
SERVER_IP = 'localhost'
SERVER_PORT = 1113
END_MARKER = '@@@'

SERVER_DIR = os.path.abspath("server_files")

def main():
    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rdv_s.bind((SERVER_IP, SERVER_PORT))
    rdv_s.listen(5)

    print(f'Listening on port {SERVER_PORT}...')
    while True:
        client, addr = rdv_s.accept()
        print(f'Accepted connection from {addr}')
        file_name = client.recv(1024).decode()
        file_name, data = file_name.split(END_MARKER)
        abs_file_path = SERVER_DIR + '/' + file_name
        subprocess.run("touch " + abs_file_path, shell=True)
        file = open(abs_file_path, 'wb')
        if data:
            file.write(data.encode())
        while True:
            data = client.recv(1024)
            if not data:
                client.close()
                break
            file.write(data)
        file.close()
        client.close()
        print(f'File saved at {abs_file_path}')


if __name__ == '__main__':
    main()