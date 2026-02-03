import os
import sys
import time

HELLO_WORLD = b"Hello world!\n"


def simple_app(environ, start_response):
    status = "200 OK"
    response_headers = [("Content-Type", "text/plain")]
    start_response(status, response_headers)
    return [HELLO_WORLD]


class AppClass:
    def __init__(self, environ, start_response) -> None:
        self.environ = environ
        self.start = start_response

    def __iter__(self):
        # TODO parse request from environ and do the request
        status = "200 OK"
        response_headers = [("Content-Type", "text/plain")]
        # 先返回响应头和响应状态，后返回响应体
        self.start(status, response_headers)
        yield b"Hello"
        time.sleep(1)
        yield b" "
        time.sleep(1)
        yield b"World"

def wsgi_to_bytes(s):
    return s.encode('iso-8859-1')

def run_with_cgi(application):
    from typing import Any

    environ: dict[str, Any] = dict(os.environ.items())
    environ["wsgi.input"] = sys.stdin
    environ["wsgi.errors"] = sys.stderr
    environ["wsgi.version"] = (1, 0)
    environ["wsgi.multithread"] = False
    environ["wsgi.multiprocess"] = True
    environ["wsgi.run_once"] = True

    if environ.get("HTTPS", "off") in ("on", 1):
        environ["wsgi.url_shceme"] = "https"
    else:
        environ["wsgi.url_shceme"] = "http"

    headers_set = []
    headers_sent = []

    def write(data):
        """
        Not recommended app to use write. write是推模式，yield是拉模式
        """
        out = sys.stdout.buffer
        if not headers_set:
            raise AssertionError("write() before start_response()")

        elif not headers_sent:
            # Before the first output, send the stored headers
            status, response_headers = headers_sent[:] = headers_set
            out.write(wsgi_to_bytes("Status: %s\r\n" % status))
            for header in response_headers:
                out.write(wsgi_to_bytes("%s: %s\r\n" % header))
            out.write(wsgi_to_bytes('\r\n'))

        out.write(data)
        out.flush()

    def start_response(status, response_headers, exec_info=None):
        if exec_info:
            try:
                if headers_sent:
                    raise exec_info[1].with_traceback(exec_info[2])
            finally:
                exec_info = None
        elif headers_set:
            raise AssertionError("headers already set!")

        headers_set[:] = [status, response_headers]
        return write

    result = application(environ, start_response)
    try:
        for data in result:
            if data:
                write(data)
            if not headers_sent:
                write("")
    finally:
        if hasattr(result, "close"):
            result.close()


run_with_cgi(AppClass)
