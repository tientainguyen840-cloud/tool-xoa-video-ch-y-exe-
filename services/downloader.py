import os
import re
import json
import urllib.request
import urllib.parse
from datetime import datetime
from config import BASE_OUTPUT_FOLDER, BROWSER_HEADERS, state
from services.logger import log_system, cmd_progress_hook


def _download_via_tikwm(link: str, save_dir: str, index: int) -> bool:
    """Ưu tiên tải qua TikWM API (nhanh và sạch logo)."""
    api_url = f"https://www.tikwm.com/api/?url={urllib.parse.quote(link)}"
    req_api = urllib.request.Request(api_url, headers=BROWSER_HEADERS)
    with urllib.request.urlopen(req_api, timeout=12) as response:
        res_data = json.loads(response.read().decode("utf-8"))
        if res_data.get("code") == 0 and "data" in res_data:
            v_data = res_data["data"]
            play_url = v_data.get("play") or v_data.get("wmplay")
            title = v_data.get("title", f"video_{index}")
            clean_title = re.sub(r'[\\/*?:"<>|]', "", title)[:80].strip() or f"video_{index}"
            file_path = os.path.join(save_dir, f"{clean_title}.mp4")

            if play_url:
                if play_url.startswith("/"):
                    play_url = "https://www.tikwm.com" + play_url

                req_vid = urllib.request.Request(
                    play_url,
                    headers={
                        "User-Agent": BROWSER_HEADERS["User-Agent"],
                        "Referer": "https://www.tikwm.com/",
                    },
                )
                with urllib.request.urlopen(req_vid, timeout=30) as vid_resp, open(file_path, "wb") as f:
                    f.write(vid_resp.read())
                return True
    return False


def _download_via_ytdlp(link: str, save_dir: str) -> None:
    """Tải dự phòng qua yt-dlp khi TikWM gặp lỗi."""
    import yt_dlp

    ydl_opts = {
        "outtmpl": os.path.join(save_dir, "%(title)s.%(ext)s"),
        "format": "bestvideo+bestaudio/best",
        "nocheckcertificate": True,
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [cmd_progress_hook],
        "user_agent": BROWSER_HEADERS["User-Agent"],
        "http_headers": BROWSER_HEADERS,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([link])


def process_download_thread(links: list[str], max_count: int = 0):
    if max_count > 0:
        links = links[:max_count]

    time_folder_name = datetime.now().strftime("Tai_Video_%Y%m%d_%H%M%S")
    current_save_dir = os.path.join(BASE_OUTPUT_FOLDER, time_folder_name)
    os.makedirs(current_save_dir, exist_ok=True)

    log_system(f"📁 Thư mục lưu video lần này: {current_save_dir}")
    log_system(f"🚀 Bắt đầu tải {len(links)} video...")

    thanh_cong = 0
    that_bai = 0
    txt_file_path = os.path.join(current_save_dir, "danh_sach_link.txt")

    for i, link in enumerate(links, 1):
        if state.stop_requested:
            log_system("🛑 Tiến trình tải đã bị dừng bởi người dùng!")
            break

        log_system(f"🎬 [{i}/{len(links)}] Đang tải: {link}")
        success = False

        try:
            if _download_via_tikwm(link, current_save_dir, i):
                success = True
                log_system(f"✅ Hoàn tất video {i} (qua API TikWM)")
        except Exception:
            pass

        if not success:
            try:
                _download_via_ytdlp(link, current_save_dir)
                success = True
                log_system(f"✅ Hoàn tất video {i} (qua yt-dlp)")
            except Exception as e:
                log_system(f"❌ Lỗi: {str(e)}")

        if success:
            with open(txt_file_path, "a", encoding="utf-8") as f:
                f.write(f"{link}\n")
            thanh_cong += 1
        else:
            that_bai += 1

    log_system(f"🎉 Kết thúc! Thành công: {thanh_cong} | Thất bại: {that_bai}")
    state.app_status = "idle"
    state.stop_requested = False