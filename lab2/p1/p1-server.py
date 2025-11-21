import socket, threading, subprocess, struct

SERVER_IP = 'localhost'
SERVER_PORT = 1234

def handle_client(client, address):
    command = client.recv(1024).decode()
    result = subprocess.run(command, shell = True, executable = "/bin/bash", capture_output = True)
    exit_code = result.returncode
    output = result.stdout

    client.sendall(struct.pack('!I', exit_code))
    if output:
        client.sendall(output)
    else:
        client.sendall('unknown'.encode())
    client.close()

def main():
    rdv_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rdv_s.bind((SERVER_IP, SERVER_PORT))
    rdv_s.listen(5)

    threads = []
    print("Waiting for connection...")
    try:
        while True:
            client, address = rdv_s.accept()
            print(f'Incoming client {address}')
            client_thread = threading.Thread(target=handle_client, args=(client, address))
            client_thread.start()
            threads.append(client_thread)
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        rdv_s.close()
        for thread in threads:
            thread.join()
        print('Connection closed')

if __name__ == '__main__':
    main()