import threading
import urllib.request
from flask import Blueprint, render_template, request, jsonify, Response
from config import BROWSER_HEADERS, state
from services.logger import log_system
from services.tiktok_scanner import (
    fetch_video_details_from_target,
    extract_and_clean_tiktok_urls,
)
from services.downloader import process_download_thread

web_bp = Blueprint("web", __name__)

SVG_PLACEHOLDER = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="400" viewBox="0 0 300 400">'
    '<rect width="100%" height="100%" fill="#1a1a24"/>'
    '<circle cx="150" cy="180" r="40" fill="#2d2d3d"/>'
    '<path d="M135 165 L175 180 L135 195 Z" fill="#10b981"/>'
    '<text x="50%" y="260" dominant-baseline="middle" text-anchor="middle" '
    'fill="#888" font-family="sans-serif" font-size="14">TikTok Video</text></svg>'
)


@web_bp.route("/")
def index():
    return render_template("index.html")


@web_bp.route("/proxy-img")
def proxy_img():
    url = request.args.get("url", "")
    if not url:
        return Response(SVG_PLACEHOLDER, mimetype="image/svg+xml")
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": BROWSER_HEADERS["User-Agent"],
                "Referer": "https://www.tiktok.com/",
            },
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = resp.read()
            content_type = resp.headers.get("Content-Type", "image/jpeg")
            return Response(data, mimetype=content_type)
    except Exception:
        return Response(SVG_PLACEHOLDER, mimetype="image/svg+xml")


@web_bp.route("/scan-channel", methods=["POST"])
def scan_channel():
    data = request.json or {}
    target = data.get("target", "").strip()
    count = int(data.get("count", 0))

    if not target:
        return jsonify({"status": "error", "message": "Vui lòng nhập ID hoặc link kênh!"})

    videos = fetch_video_details_from_target(target, count)
    if not videos:
        return jsonify({
            "status": "error",
            "message": "Không thể quét tự động kênh này. Vui lòng dán danh sách link video trực tiếp vào khung dưới!",
        })

    return jsonify({"status": "success", "videos": videos, "total": len(videos)})


@web_bp.route("/download", methods=["POST"])
def download():
    if state.app_status == "running":
        return jsonify({"status": "error", "message": "Hệ thống đang bận tải video khác."})

    data = request.json or {}
    raw_text = data.get("raw_text", "")
    max_count = int(data.get("count", 0))

    links = extract_and_clean_tiktok_urls(raw_text)
    if not links:
        return jsonify({"status": "error", "message": "Không tìm thấy đường link hợp lệ."})

    state.web_logs = []
    state.stop_requested = False
    state.app_status = "running"

    threading.Thread(
        target=process_download_thread,
        args=(links, max_count),
        daemon=True,
    ).start()
    return jsonify({"status": "success"})


@web_bp.route("/stop", methods=["POST"])
def stop_download():
    if state.app_status == "running":
        state.stop_requested = True
        log_system("⚠️ Đang kích hoạt lệnh dừng tải...")
        return jsonify({"status": "success", "message": "Đang hủy tiến trình..."})
    return jsonify({"status": "error", "message": "Hệ thống đang rảnh."})


@web_bp.route("/get-logs")
def get_logs():
    return jsonify({"logs": "\n".join(state.web_logs), "status": state.app_status})