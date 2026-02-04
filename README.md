# Web server from scratch

1. The framework provides an ‘application’ callable (The WSGI specification doesn’t prescribe how that should be implemented)
2. The server invokes the ‘application’ callable for each request it receives from an HTTP client. It passes a dictionary ‘environ’ containing WSGI/CGI variables and a ‘start_response’ callable as arguments to the ‘application’ callable.
3. The framework/application generates an HTTP status and HTTP response headers and passes them to the ‘start_response’ callable for the server to store them. The framework/application also returns a response body.
4. The server combines the status, the response headers, and the response body into an HTTP response and transmits it to the client (This step is not part of the specification but it’s the next logical step in the flow and I added it for clarity)

![wsgi_interface](doc/lsbaws_part2_wsgi_interface.png)

## Test app with any wsgi

uv venv

uv sync

```bash
gunicorn wsgi:app # test app

gunicorn wsgi:simple_app # test simple app

curl -N -v http://localhost:8000
```

## Test wsgi with any app

```bash
python server1.py flaskapp:app
```
