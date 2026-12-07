import os
import sys
from datetime import datetime
from config import BASE_OUTPUT_FOLDER, state


def setup_console_stdout():
    """Ép Python in chữ UTF-8 ra cửa sổ CMD ngay lập tức theo thời gian thực."""
    if sys.stdout is not None:
        try:
            sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
        except Exception:
            pass


def log_system(message: str):
    """Ghi nhật ký đồng thời ra CMD, giao diện Web và file log theo ngày."""
    now = datetime.now().strftime("%H:%M:%S")
    clean_msg = str(message).lstrip("\n")
    line = f"[{now}] {clean_msg}"

    if sys.stdout is not None:
        try:
            print(line, flush=True)
        except Exception:
            pass

    state.web_logs.append(line)

    try:
        log_file = os.path.join(
            BASE_OUTPUT_FOLDER, f"log_{datetime.now().strftime('%Y-%m-%d')}.txt"
        )
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def cmd_progress_hook(d: dict):
    """Hiển thị thanh tiến trình tải của yt-dlp trên cửa sổ CMD."""
    if d["status"] == "downloading":
        percent = d.get("_percent_str", "").strip()
        speed = d.get("_speed_str", "").strip()
        eta = d.get("_eta_str", "").strip()
        msg = f"⏳ Tiến trình: {percent} | Tốc độ: {speed} | Còn lại: {eta}"
        if sys.stdout is not None:
            try:
                sys.stdout.write(f"\r   {msg}      ")
                sys.stdout.flush()
            except Exception:
                pass
    elif d["status"] == "finished":
        if sys.stdout is not None:
            try:
                print("", flush=True)
            except Exception:
                pass