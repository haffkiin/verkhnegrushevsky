import json
import subprocess

YTDLP = r"C:\Users\haffkin\AppData\Local\Programs\Python\Python313\Scripts\yt-dlp.exe"
URLS = [
    "https://vkvideo.ru/video-211382737_456239248",
    "https://vkvideo.ru/video-211382737_456239249",
    "https://vkvideo.ru/video-211382737_456239276",
    "https://vkvideo.ru/video-211382737_456239266",
]

for u in URLS:
    r = subprocess.run([YTDLP, "--dump-json", "--no-warnings", u], capture_output=True, text=True, timeout=40)
    if r.returncode == 0 and r.stdout.strip():
        d = json.loads(r.stdout.splitlines()[0])
        print(f"OK   {u} | {d.get('upload_date')} | {d.get('duration_string')} | {d.get('title','')[:70]}")
    else:
        print(f"FAIL {u} | rc={r.returncode} | {r.stderr.strip()[:140]}")
