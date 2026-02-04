import io
import socket
import sys


class WSGIServer(object):
    def __init__(self, server_address, application) -> None:
        # 使用临时变量listen_socket减少属性查找的开销
        # 访问对象的属性实际上是进行一次字典查找__dict__
        self.listen_socket = listen_socket = socket.socket(
            socket.AF_INET, socket.SOCK_STREAM
        )
        listen_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listen_socket.bind(server_address)
        listen_socket.listen(1)
        host, port = self.listen_socket.getsockname()[:2]
        self.server_name = socket.getfqdn(host)
        self.server_port = port
        self.headers_set = []
        self.application = application

    def get_envrion(self):
        environ = {}
        # Required WSGI variables
        environ["wsgi.version"] = (1, 0)
        environ["wsgi.url_scheme"] = "http"
        environ["wsgi.input"] = io.StringIO(self.request_data)
        environ["wsgi.errors"] = sys.stderr
        environ["wsgi.multithread"] = False
        environ["wsgi.multiprocess"] = False
        environ["wsgi.run_once"] = False
        # Required CGI variables
        environ["REQUEST_METHOD"] = self.request_method  # GET
        environ["PATH_INFO"] = self.path  # /hello
        environ["SERVER_NAME"] = self.server_name  # localhost
        environ["SERVER_PORT"] = str(self.server_port)  # 8888
        return environ

    def serve_forever(self):
        listen_socket = self.listen_socket
        while True:
            self.client_socket, client_address = listen_socket.accept()
            print(f"request from {client_address[0]}:{client_address[1]}")
            self.handle_one_request()

    def handle_one_request(self):
        request_data = self.client_socket.recv(1024)
        self.request_data = request_data = request_data.decode("utf-8")
        print("".join(f"{line}\n" for line in request_data.splitlines()))

        self.parse_request(request_data)
        result = self.application(self.get_envrion(), self.start_response)
        self.finish_response(result)

    def parse_request(self, text: str):
        request_line = text.splitlines()[0]
        request_line = request_line.rstrip("\r\n")
        (
            self.request_method,  # GET
            self.path,  # /hello
            self.request_version,  # HTTP/1.1
        ) = request_line.split()

    def start_response(self, status, response_headers, exec_info=None):
        server_headers = [("Server", "WSGIServer 0.1")]
        self.headers_set = [status, response_headers + server_headers]

    def finish_response(self, result):
        try:
            status, response_headers = self.headers_set
            response = f"HTTP/1.1 {status}\r\n"
            for header in response_headers:
                response += "{0}: {1}\r\n".format(*header)  # 序列解包
            response += "\r\n"
            for data in result:
                response += data.decode("utf-8")
            print("".join(f"> {line}\n" for line in response.splitlines()))
            self.client_socket.sendall(response.encode())
        except Exception as e:
            print(f"Error: {e}")
            raise e
        finally:
            self.client_socket.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Provide a WSGI application object as module:callable")
    app_path = sys.argv[1]
    module, application = app_path.split(":")
    module = __import__(module)
    application = getattr(module, application)
    host, port = "localhost", 8888
    httpd = WSGIServer((host, port), application)
    print(f"WSGI Server: Serving HTTP on http://{host}:{port}...")
    httpd.serve_forever()
