import os
import sys
import threading
from flask import Blueprint, jsonify, render_template, request
from config import state
from services.downloader import download_tiktok_videos

web_bp = Blueprint("web", __name__)


@web_bp.route("/")
def index():
    os.makedirs(state.output_folder, exist_ok=True)
    return render_template("index.html", output_folder=state.output_folder)


@web_bp.route("/download", methods=["POST"])
def start_download():
    if state.is_downloading:
        return jsonify({"status": "error", "message": "Đang có tiến trình tải chạy, vui lòng đợi!"})

    data = request.get_json(silent=True) or {}
    raw_urls = data.get("urls", "")
    urls = [line.strip() for line in raw_urls.splitlines() if line.strip()]

    if not urls:
        return jsonify({"status": "error", "message": "Vui lòng nhập ít nhất 1 link video TikTok!"})

    state.clear_logs()
    threading.Thread(target=download_tiktok_videos, args=(urls,), daemon=True).start()
    return jsonify({"status": "ok", "message": f"Bắt đầu tải {len(urls)} video..."})


@web_bp.route("/logs", methods=["GET"])
def get_logs():
    with state.lock:
        logs_copy = list(state.logs)
    return jsonify({
        "logs": logs_copy,
        "is_downloading": state.is_downloading,
        "output_folder": state.output_folder,
    })


@web_bp.route("/set-folder", methods=["POST"])
def set_folder():
    data = request.get_json(silent=True) or {}
    folder = data.get("folder", "").strip()
    if not folder:
        return jsonify({"status": "error", "message": "Đường dẫn thư mục không được để trống."})
    try:
        os.makedirs(folder, exist_ok=True)
        state.output_folder = folder
        state.add_log(f"[INFO] Đã đổi thư mục lưu sang: {folder}")
        return jsonify({"status": "ok", "folder": folder})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Không thể tạo thư mục: {e}"})


@web_bp.route("/choose-folder", methods=["POST"])
def choose_folder():
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        selected = filedialog.askdirectory(initialdir=state.output_folder)
        root.destroy()
        if selected:
            state.output_folder = selected
            return jsonify({"status": "ok", "folder": selected})
        return jsonify({"status": "cancel"})
    except Exception:
        return jsonify({
            "status": "error",
            "message": f"Trên Android video tự động lưu vào: {state.output_folder}",
        })


@web_bp.route("/open-folder", methods=["POST"])
def open_folder():
    os.makedirs(state.output_folder, exist_ok=True)
    if sys.platform.startswith("win"):
        os.startfile(state.output_folder)
        return jsonify({"status": "ok"})
    return jsonify({
        "status": "error",
        "message": f"Mở ứng dụng Tệp (Files) -> Download -> Video_Sach_Logo ({state.output_folder})",
    })