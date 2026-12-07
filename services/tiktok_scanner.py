import re
import json
import time
import urllib.request
import urllib.parse
from config import BROWSER_HEADERS
from services.logger import log_system


def extract_tiktok_username(input_str: str) -> str:
    if not input_str:
        return ""
    input_str = input_str.strip()
    match = re.search(r"@([a-zA-Z0-9_\.-]+)", input_str)
    if match:
        return match.group(1).rstrip(".")
    match = re.search(r"tiktok\.com/([a-zA-Z0-9_\.-]+)", input_str)
    if match and not match.group(1).startswith("video"):
        return match.group(1)
    clean_url = input_str.split("?")[0].rstrip("/")
    if "/" in clean_url:
        return clean_url.split("/")[-1].lstrip("@")
    return input_str.lstrip("@").strip()


def extract_and_clean_tiktok_urls(text: str) -> list[str]:
    pattern = r'https?://(?:[a-zA-Z0-9-]+\.)*tiktok\.com/[^\s"\'<>)]+'
    raw_urls = re.findall(pattern, text)
    clean_urls = []
    for url in raw_urls:
        base_url = url.split("?")[0].rstrip(".,!?:;)/")
        if base_url not in clean_urls:
            clean_urls.append(base_url)
    return clean_urls


def fetch_tikwm_api(unique_id: str, cursor: int = 0):
    url = "https://www.tikwm.com/api/user/posts"
    post_data = urllib.parse.urlencode({
        "unique_id": unique_id,
        "count": 33,
        "cursor": cursor,
        "web": 1,
    }).encode("utf-8")

    headers = {
        **BROWSER_HEADERS,
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    }

    try:
        req = urllib.request.Request(url, data=post_data, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        pass

    try:
        get_url = f"{url}?unique_id={unique_id}&count=33&cursor={cursor}"
        req_get = urllib.request.Request(get_url, headers=headers)
        with urllib.request.urlopen(req_get, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        return None


def fetch_video_details_via_ytdlp(username: str, max_count: int = 0) -> list[dict]:
    try:
        import yt_dlp
    except ImportError:
        log_system("⚠️ Thiếu thư viện yt-dlp. Chạy 'pip install yt-dlp' để bật máy chủ quét dự phòng.")
        return []

    log_system(f"🔄 Đang chuyển sang máy chủ quét dự phòng (yt-dlp) cho kênh @{username}...")
    videos = []
    target_url = f"https://www.tiktok.com/@{username}"
        
    ydl_opts = {
        "extract_flat": True,
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "playlistend": max_count if max_count > 0 else 500,
        "user_agent": BROWSER_HEADERS["User-Agent"],
        "extractor_args": {"tiktok": {"webpage_download": True}},
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(target_url, download=False)
            if info and "entries" in info:
                for idx, entry in enumerate(info["entries"], 1):
                    v_url = entry.get("url") or entry.get("webpage_url")
                    v_id = entry.get("id", str(idx))
                    v_title = entry.get("title", f"Video {v_id}")
                    v_cover = entry.get("thumbnail", "")
                    if not v_cover and entry.get("thumbnails"):
                        v_cover = entry.get("thumbnails")[-1].get("url", "")

                    if v_url:
                        if not v_url.startswith("http"):
                            v_url = f"https://www.tiktok.com/@{username}/video/{v_id}"
                        videos.append({
                            "id": v_id,
                            "title": v_title,
                            "cover": v_cover,
                            "url": v_url,
                        })
                        if max_count > 0 and len(videos) >= max_count:
                            break
        if videos:
            log_system(f"✅ Quét thành công {len(videos)} video qua máy chủ dự phòng!")
    except Exception as e:
        log_system(f"⚠️ Lỗi quét dự phòng: {str(e)}")

    return videos


def fetch_video_details_from_target(target: str, max_count: int = 0) -> list[dict]:
    username = extract_tiktok_username(target)
    if not username:
        log_system("❌ Không xác định được ID / Username kênh TikTok!")
        return []

    mode_str = "TOÀN BỘ" if max_count == 0 else str(max_count)
    log_system(f"🔍 Đang quét tối đa {mode_str} video từ kênh: @{username}...")

    videos_list = []
    seen_ids = set()
    cursor = 0
    fail_count = 0

    while True:
        res = fetch_tikwm_api(username, cursor)
        if res and res.get("code") == 0 and "data" in res and "videos" in res["data"]:
            new_videos = res["data"]["videos"]
            if not new_videos:
                break

            for v in new_videos:
                v_id = str(v.get("video_id") or v.get("id"))
                if v_id not in seen_ids:
                    seen_ids.add(v_id)
                    v_cover = (
                        v.get("cover")
                        or v.get("origin_cover")
                        or v.get("dynamic_cover")
                        or ""
                    )
                    if v_cover.startswith("/"):
                        v_cover = "https://www.tikwm.com" + v_cover

                    videos_list.append({
                        "id": v_id,
                        "title": v.get("title", f"Video {v_id}"),
                        "cover": v_cover,
                        "url": f"https://www.tiktok.com/@{username}/video/{v_id}",
                    })
                    if max_count > 0 and len(videos_list) >= max_count:
                        break

            if max_count > 0 and len(videos_list) >= max_count:
                videos_list = videos_list[:max_count]
                break

            has_more = res["data"].get("hasMore") or res["data"].get("has_more")
            cursor = res["data"].get("cursor", 0)
            if not has_more or cursor == 0:
                break
        else:
            fail_count += 1
            if fail_count >= 2:
                break
            time.sleep(1)

    if videos_list:
        log_system(f"✅ Đã tìm thấy {len(videos_list)} video!")
        return videos_list

    return fetch_video_details_via_ytdlp(username, max_count)