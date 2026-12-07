import os
import time
import logging
import threading
import multiprocessing
import flask.cli
from flask import Flask
from config import get_resource_path, find_free_port, BASE_OUTPUT_FOLDER
from services.logger import setup_console_stdout, log_system
from routes.web_routes import web_bp

# Bật log UTF-8 thời gian thực và tắt toàn bộ log request rác (GET /get-logs 200)
setup_console_stdout()
logging.getLogger("werkzeug").setLevel(logging.ERROR)
flask.cli.show_server_banner = lambda *args: None

app = Flask(
    "TikTokAgentDownloader",
    template_folder=get_resource_path("templates"),
    static_folder=get_resource_path("static"),
)
app.register_blueprint(web_bp)

PORT_CHAY = find_free_port(5000)


def open_default_browser():
    time.sleep(1.2)
    os.startfile(f"http://127.0.0.1:{PORT_CHAY}")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    log_system("=" * 60)
    log_system("🚀 App đang chạy thành công!")
    log_system(f"📁 Thư mục gốc lưu trữ: {BASE_OUTPUT_FOLDER}")
    log_system(f"👉 Đang mở trình duyệt: http://127.0.0.1:{PORT_CHAY}")
    log_system("=" * 60)

    threading.Thread(target=open_default_browser, daemon=True).start()
    app.run(host="127.0.0.1", port=PORT_CHAY, debug=False)