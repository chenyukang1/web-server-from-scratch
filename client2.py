import os
import socket

SERVER_ADDR, SERVER_PORT = "localhost", 8888

REQUEST = "GET /hello HTTP/1.1\r\n"
REQUEST += "Host: localhost:8888\r\n"
REQUEST += "\r\n"


def connect(max_clients, max_conns):
    for _ in range(max_clients):
        pid = os.fork()
        if pid == 0:
            socks = []
            for conn in range(max_conns):
                client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                client_socket.connect((SERVER_ADDR, SERVER_PORT))
                client_socket.sendall(REQUEST.encode("utf-8"))
                socks.append(client_socket)
                print(f"process {os.getpid()} handle conn {conn}")
            os._exit(0)


if __name__ == "__main__":
    connect(300, 1024)
