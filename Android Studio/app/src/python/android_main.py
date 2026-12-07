import os
import threading
from config import state
from app import app

ANDROID_DOWNLOAD_DIR = "/storage/emulated/0/Download/Video_Sach_Logo"


def start_android_server():
    os.makedirs(ANDROID_DOWNLOAD_DIR, exist_ok=True)
    state.output_folder = ANDROID_DOWNLOAD_DIR

    threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False),
        daemon=True,
    ).start()