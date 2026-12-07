import os
import sys
import socket


def get_resource_path(relative_path: str) -> str:
    """Lấy đường dẫn tài nguyên chuẩn cho cả lúc chạy Python lẫn khi đóng gói PyInstaller."""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath(os.path.dirname(__file__)), relative_path)


def find_free_port(default_port: int = 5000) -> int:
    """Tìm cổng trống, ưu tiên cổng mặc định 5000."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("127.0.0.1", default_port))
        sock.close()
        return default_port
    except OSError:
        sock.close()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        return port


# Thư mục lưu video đầu ra (ưu tiên ổ D, nếu không có tự lưu vào Downloads)
if os.path.exists("D:\\"):
    BASE_OUTPUT_FOLDER = r"D:\ảnh\tool xóa video tt\Video_Sach_Logo"
else:
    BASE_OUTPUT_FOLDER = os.path.join(os.path.expanduser("~"), "Downloads", "Video_Sach_Logo")

os.makedirs(BASE_OUTPUT_FOLDER, exist_ok=True)

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Referer": "https://www.tikwm.com/",
    "X-Requested-With": "XMLHttpRequest",
}


class AppState:
    """Quản lý trạng thái dùng chung giữa các module, tránh lỗi biến global."""
    def __init__(self):
        self.web_logs: list[str] = []
        self.app_status: str = "idle"
        self.stop_requested: bool = False


state = AppState()