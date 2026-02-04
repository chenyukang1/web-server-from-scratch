# Web server from scratch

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
python wsgi.py flaskapp:app
```
