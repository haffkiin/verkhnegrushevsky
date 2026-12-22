"""Download newly discovered own ssh33 wall videos (May 2026) and append to site/data/videos.json."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS_DIR = ROOT / "site" / "assets" / "videos"
VIDEOS_JSON = ROOT / "site" / "data" / "videos.json"
YTDLP = r"C:\Users\haffkin\AppData\Local\Programs\Python\Python313\Scripts\yt-dlp.exe"

WALL_VIDEOS = [
    ("v211382737_456239248", "https://vkvideo.ru/video-211382737_456239248", "Митинг 9 мая в МБОУ СОШ № 33 (п. Верхнегрушевский)", "09.05.2026", "https://vk.ru/wall-211382737_1806"),
    ("v211382737_456239249", "https://vkvideo.ru/video-211382737_456239249", "Ветераны ВОВ (к 9 мая, МБОУ СОШ № 33)", "09.05.2026", "https://vk.ru/wall-211382737_1807"),
    ("v211382737_456239276", "https://vkvideo.ru/video-211382737_456239276", "День реки Дон, 4 класс МБОУ СОШ № 33", "15.05.2026", "https://vk.ru/wall-211382737_1816"),
] + [
    (f"v211382737_{vid}", f"https://vkvideo.ru/video-211382737_{vid}", f"Урок «Нюрнберг» (МБОУ СОШ № 33, ролик {idx}/10)", "13.05.2026", "https://vk.ru/wall-211382737_1809")
    for idx, vid in enumerate(range(456239266, 456239276), 1)
]

def fmt_dur(sec):
    if not sec:
        return ""
    sec = int(sec)
    m, s = divmod(sec, 60)
    return f"{m}:{s:02d}"

def fmt_date(d):
    if d and len(d) == 8 and d.isdigit():
        return f"{d[6:8]}.{d[4:6]}.{d[0:4]}"
    return ""

def main():
    existing = json.loads(VIDEOS_JSON.read_text(encoding="utf-8")) if VIDEOS_JSON.exists() else []
    by_id = {v["id"]: v for v in existing}
    ok = 0
    fail = 0

    for idx, (vid_id, url, fallback_title, fallback_date, post_url) in enumerate(WALL_VIDEOS, 1):
        mp4 = VIDEOS_DIR / f"{vid_id}.mp4"
        jpg = VIDEOS_DIR / f"{vid_id}.jpg"
        info_json = VIDEOS_DIR / f"{vid_id}.info.json"

        if not (mp4.exists() and mp4.stat().st_size > 10000):
            cmd = [
                YTDLP,
                "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/b[height<=720]/b",
                "--merge-output-format", "mp4",
                "--concurrent-fragments", "4",
                "--write-thumbnail", "--convert-thumbnails", "jpg",
                "--write-info-json",
                "--no-warnings",
                "-o", str(VIDEOS_DIR / f"{vid_id}.%(ext)s"),
                url,
            ]
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                if r.returncode != 0 or not mp4.exists():
                    fail += 1
                    print(f"[{idx:2d}/{len(WALL_VIDEOS)}] FAIL {vid_id}: {r.stderr.strip()[:140]}")
                    continue
            except subprocess.TimeoutExpired:
                fail += 1
                print(f"[{idx:2d}/{len(WALL_VIDEOS)}] TIMEOUT {vid_id}")
                continue

        title = fallback_title
        date = fallback_date
        duration = ""
        if info_json.exists():
            try:
                meta = json.loads(info_json.read_text(encoding="utf-8"))
                raw_t = (meta.get("title") or "").strip()
                if raw_t and not raw_t.startswith("lv_0_") and len(raw_t) > 4:
                    title = raw_t
                dt = fmt_date(meta.get("upload_date", ""))
                if dt:
                    date = dt
                duration = fmt_dur(meta.get("duration"))
            except Exception:
                pass

        size_mb = round(mp4.stat().st_size / (1024 * 1024), 2)
        by_id[vid_id] = {
            "id": vid_id,
            "kind": "video",
            "title": title,
            "date": date,
            "duration": duration,
            "file": f"assets/videos/{mp4.name}",
            "thumb": f"assets/videos/{jpg.name}" if jpg.exists() else "",
            "size_mb": size_mb,
            "source_url": url,
            "post_url": post_url,
            "source_site": "vk.ru/ssh33",
        }
        # Flush after each video
        VIDEOS_JSON.write_text(json.dumps(list(by_id.values()), ensure_ascii=False, indent=2), encoding="utf-8")
        ok += 1
        print(f"[{idx:2d}/{len(WALL_VIDEOS)}] OK   {vid_id} ({size_mb} MB, {date}, {duration}) {title[:55]}")

    all_v = list(by_id.values())
    total_mb = sum(v.get("size_mb") or 0 for v in all_v if v.get("file"))
    print(f"\nWALL VIDEOS DONE: ok={ok}, fail={fail}, TOTAL_VIDEOS={len(all_v)}, TOTAL_MB={total_mb:.1f}")

if __name__ == "__main__":
    main()
