import socket, threading, struct, time
from datetime import datetime

UDP_PORT = 7777
BROADCAST_IP = '192.168.39.255'
LOCAL_IP = '192.168.39.222'

peers = {} # port : queries_missed
peer_lock = threading.Lock()
malformed = []

def check_peers():
    # update number of queries sent
    # check if 3 have been missed
    peer_lock.acquire()
    for peer in peers.keys():
        peers[peer] += 1
        if peers[peer] > 3:
            peers.pop(peer)
    peer_lock.release()

def register_reply(peer_ip):
    peer_lock.acquire()
    if peer_ip in peers:
        peers[peer_ip] -= 1
    else:
        peers[peer_ip] = 0
    peer_lock.release()

def query_request_handler(udp_socket: socket.socket):
    while True:
        time.sleep(3)
        # request time
        udp_socket.sendto(b'TIMEQUERY', (BROADCAST_IP, UDP_PORT))
        time.sleep(7)
        #request date
        udp_socket.sendto(b'DATEQUERY', (BROADCAST_IP, UDP_PORT))
        check_peers()

def query_reply_handler(udp_socket: socket.socket):
    while True:
        data, (peer_ip, _) = udp_socket.recvfrom(1024)
        data = data.decode()
        print(data)
        if data=="TIMEQUERY":
            now = datetime.now()
            time_now = now.strftime("%H:%M:%S")
            time_now = "TIME " + time_now
            udp_socket.sendto(time_now.encode(), (peer_ip, UDP_PORT))
        elif data == "DATEQUERY":
            now = datetime.now()
            date_now = "DATE " + now.strftime("%d:%m:%Y")
            udp_socket.sendto(date_now.encode(), (peer_ip, UDP_PORT))
        elif data[:4] == "TIME":
            received_time = data[5:]
            register_reply(peer_ip)
            try:
                received = datetime.strptime(received_time, "%H:%M:%S")
                print(peer_ip, received)
            except ValueError:
                malformed.append([peer_ip, data])


        elif data[:4] == "DATE":
            received_date = data[5:]
            register_reply(peer_ip)
            try:
                received = datetime.strptime(received_date, "%d:%m:%Y")
                print(peer_ip, received)
            except ValueError:
                malformed.append([peer_ip, data])
        else:
            malformed.append([peer_ip, data])

        for value in malformed:
            print(value)


def main():
    global peers
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # enable broadcast
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    udp_socket.bind((LOCAL_IP, UDP_PORT))

    request_thread = threading.Thread(target=query_request_handler, args=(udp_socket,))
    reply_thread = threading.Thread(target=query_reply_handler, args=(udp_socket,))

    request_thread.start()
    reply_thread.start()

    request_thread.join()
    reply_thread.join()


if __name__ == '__main__':
    main()