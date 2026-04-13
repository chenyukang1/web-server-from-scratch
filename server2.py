import os
import socket

SERVER_ADDR, SERVER_PORT = "localhost", 8888


def hanlde_request(sock: socket.socket):
    request = sock.recv(1024)
    print(f"fetch request {request}")
    http_response = "HTTP/1.1 200 OK\r\n"
    http_response += "\r\n"
    http_response += "Hello World"
    sock.sendall(http_response.encode("utf-8"))


def serve_forever():
    listen_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listen_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listen_socket.bind((SERVER_ADDR, SERVER_PORT))
    listen_socket.listen(5)
    print(f"Serving HTTP on http://{SERVER_ADDR}:{SERVER_PORT}")

    clients = []
    while True:
        client_socket, client_address = listen_socket.accept()
        print(f"connect from {client_address[0]}:{client_address[1]}")
        clients.append(client_socket)
        pid = os.fork()
        if pid == 0:  # child
            # the child process get a copy of the parent's file descriptors
            listen_socket.close()
            hanlde_request(client_socket)
            client_socket.close()
            os._exit(0)
        else:  # parent
            client_socket.close()
            print(len(clients))


if __name__ == "__main__":
    serve_forever()
