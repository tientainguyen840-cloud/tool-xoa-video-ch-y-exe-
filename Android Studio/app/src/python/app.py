import os
from flask import Flask
from routes.web import web_bp

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.register_blueprint(web_bp)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)