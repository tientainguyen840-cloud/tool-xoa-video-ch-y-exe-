import os
import yt_dlp
from config import state


def download_tiktok_videos(urls: list[str]):
    state.is_downloading = True
    os.makedirs(state.output_folder, exist_ok=True)
    total = len(urls)
    state.add_log(f"[BẮT ĐẦU] Chuẩn bị tải {total} video vào: {state.output_folder}")

    ydl_opts = {
        "outtmpl": os.path.join(state.output_folder, "%(uploader)s_%(id)s.%(ext)s"),
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "retries": 3,
    }

    success_count = 0
    for idx, url in enumerate(urls, start=1):
        state.add_log(f"[{idx}/{total}] Đang xử lý: {url}")
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = (info.get("title") or info.get("id") or "video")[:50]
                state.add_log(f"[OK] Đã tải xong ({idx}/{total}): {title}.mp4")
                success_count += 1
        except Exception as e:
            state.add_log(f"[LỖI] Không tải được link {idx}: {e}")

    state.add_log(f"[HOÀN TẤT] Thành công {success_count}/{total} video.")
    state.is_downloading = False