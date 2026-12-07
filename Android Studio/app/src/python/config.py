import os
import threading


class AppState:
    def __init__(self):
        default_dir = os.path.join(os.path.expanduser("~"), "Downloads", "Video_Sach_Logo")
        self.output_folder = default_dir
        self.is_downloading = False
        self.logs = []
        self.lock = threading.Lock()

    def add_log(self, message: str):
        with self.lock:
            self.logs.append(message)
            if len(self.logs) > 200:
                self.logs = self.logs[-200:]

    def clear_logs(self):
        with self.lock:
            self.logs.clear()


state = AppState()