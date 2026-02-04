from flask import Flask, Response

flask_app = Flask("flaskapp")


@flask_app.route("/hello")
def Hello():
    return Response(
        "Hello world from Flask!\n",
        mimetype="text/plain",
    )


app = flask_app.wsgi_app
