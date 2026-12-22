"""Download all 38 videos + 4 clips from vk.ru/ssh33 (vkvideo.ru/@ssh33) into site/assets/videos/."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VID_DIR = ROOT / "site" / "assets" / "videos"
VID_DIR.mkdir(parents=True, exist_ok=True)
OUT_JSON = ROOT / "site" / "data" / "videos.json"

RAW = r"""
https://vkvideo.ru/video-211382737_456239055 | 1:00 | Урок истории в 10 классе "Мир нужен всем" | video
https://vkvideo.ru/video-211382737_456239054 | 1:00 | Урок истории в 10 классе "Мир нужен всем" (часть 2) | video
https://vkvideo.ru/video-211382737_456239053 | 0:47 | Безопасность на дороге (ролик 1) | video
https://vkvideo.ru/video-211382737_456239052 | 0:31 | Безопасность на дороге (ролик 2) | video
https://vkvideo.ru/video-211382737_456239051 | 0:41 | Безопасность на дороге (ролик 3) | video
https://vkvideo.ru/video-211382737_456239050 | 0:51 | Перевозка детей в легковых автомобилях (ЮИД / памятка) | video
https://vkvideo.ru/video-211382737_456239049 | 0:58 | Всероссийская акция «Вместе всей семьёй» | video
https://vkvideo.ru/video-211382737_456239048 | 1:00 | День солидарности в борьбе с терроризмом (3 сентября) | video
https://vkvideo.ru/video-211382737_456239047 | 1:46 | 1 сентября в МБОУ СОШ № 33: Единый урок знаний | video
https://vkvideo.ru/video-211382737_456239046 | 0:32 | Пришкольный лагерь «Звёздочка»: День русского языка | video
https://vkvideo.ru/video-211382737_456239043 | 0:42 | «Живая классика»: Долматова Валерия, 5 «А» (победитель школьного этапа) | video
https://vkvideo.ru/video-211382737_456239042 | 0:45 | «Живая классика»: Лещенко Милана, 5 «Б» | video
https://vkvideo.ru/video-211382737_456239041 | 0:48 | «Живая классика»: Гургенян Марьям, 5 «Б» | video
https://vkvideo.ru/video-211382737_456239040 | 0:45 | «Живая классика»: Гаевец Дарья, 5 «А» | video
https://vkvideo.ru/video-211382737_456239039 | 0:55 | «Живая классика»: Сафонова Эвелина, 5 «А» | video
https://vkvideo.ru/video-211382737_456239038 | 1:35 | День Победы 9 мая (ролик школы № 33, 1) | video
https://vkvideo.ru/video-211382737_456239037 | 1:12 | День Победы 9 мая (ролик школы № 33, 2) | video
https://vkvideo.ru/video-211382737_456239036 | 1:36 | Мероприятия по экологии 11 класса школы № 33 | video
https://vkvideo.ru/video-211382737_456239035 | 2:29 | День космонавтики в школе № 33 | video
https://vkvideo.ru/video-211382737_456239034 | 1:05 | Месячник военно-патриотического воспитания (СОШ № 33) | video
https://vkvideo.ru/video-211382737_456239033 | 4:57 | Акция «Физическая культура и спорт, альтернатива пагубным привычкам» | video
https://vkvideo.ru/video-211382737_456239032 | 3:07 | Видеозапись школы № 33 (Октябрьский район) | video
https://vkvideo.ru/video-211382737_456239031 | 1:16 | Час Земли: экология в школе № 33 | video
https://vkvideo.ru/video-211382737_456239030 | 1:20 | Итоговое занятие по подготовке детей к школе (16 марта) | video
https://vkvideo.ru/video-211382737_456239029 | 1:20 | Работа кружка «Рукотворчество» | video
https://vkvideo.ru/video-211382737_456239028 | 3:37 | Архивное видео МБОУ СОШ № 33 (№ 456239028) | video
https://vkvideo.ru/video-211382737_456239027 | 1:27 | Праздник 23 февраля в школе № 33 | video
https://vkvideo.ru/video-211382737_456239026 | 1:26 | Архивное видео МБОУ СОШ № 33 (№ 456239026) | video
https://vkvideo.ru/video-211382737_456239025 | 1:34 | Архивное видео МБОУ СОШ № 33 (№ 456239025) | video
https://vkvideo.ru/video-211382737_456239024 | 0:56 | Поздравление мамам от учеников школы № 33 (1) | video
https://vkvideo.ru/video-211382737_456239023 | 0:57 | Поздравление мамам от учеников школы № 33 (2) | video
https://vkvideo.ru/video-211382737_456239022 | 2:02 | Закрытие пришкольного лагеря «Звёздочка» (25 июня) | video
https://vkvideo.ru/video-211382737_456239021 | 2:46 | «Живая классика», муниципальный этап (1) | video
https://vkvideo.ru/video-211382737_456239020 | 2:46 | «Живая классика», муниципальный этап (2) | video
https://vkvideo.ru/video-211382737_456239019 | 2:38 | Всероссийская акция «Единый день ГТО» (90-летие комплекса) | video
https://vkvideo.ru/video-211382737_456239018 | 0:10 | Акция «Вам, любимые» | video
https://vkvideo.ru/video-211382737_456239017 | 2:14 | #ГодМыВместе #Оранжеваянить61 #Донмолодой | video
https://vkvideo.ru/video-216890469_456239020 | 5:21 | Юнармейский отряд «Юный Патриот» МБОУ СОШ № 33 | video
https://vk.ru/clip-211382737_456239297 | клип | Клип МБОУ СОШ № 33 (№ 456239297) | clip
https://vk.ru/clip-211382737_456239179 | клип | Клип МБОУ СОШ № 33 (№ 456239179) | clip
https://vk.ru/clip-211382737_456239173 | клип | Клип МБОУ СОШ № 33 (№ 456239173) | clip
https://vk.ru/clip-211382737_456239172 | клип | Клип МБОУ СОШ № 33 (№ 456239172) | clip
"""

results = []
ok_cnt = 0
fail_cnt = 0

for idx, line in enumerate(RAW.strip().splitlines(), 1):
    url, dur, title, kind = [x.strip() for x in line.split("|")]
    vid_id = url.split("/")[-1].replace("video-", "v").replace("clip-", "c")
    mp4_path = VID_DIR / f"{vid_id}.mp4"
    thumb_path = VID_DIR / f"{vid_id}.jpg"
    meta_entry = {
        "id": vid_id,
        "kind": kind,
        "title": title,
        "duration": dur,
        "source_url": url,
        "source_site": "vk.ru/ssh33" if "211382737" in url else "vk.ru/public216890469",
        "file": "",
        "thumb": "",
        "size_mb": 0,
        "date": "",
    }
    # Try downloading if not already saved
    if not mp4_path.exists() or mp4_path.stat().st_size < 10000:
        try_urls = [url]
        if "vkvideo.ru" in url:
            try_urls.append(url.replace("vkvideo.ru", "vk.com"))
        elif "vk.ru/clip-" in url:
            try_urls.append(url.replace("vk.ru/clip-", "vk.com/clip-"))
            try_urls.append(url.replace("vk.ru/clip-", "vk.com/video-"))
        success = False
        last_err = ""
        for tu in try_urls:
            cmd = [
                "yt-dlp",
                "--no-warnings",
                "--no-playlist",
                "--socket-timeout", "25",
                "--retries", "2",
                "--concurrent-fragments", "4",
                "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/b[height<=720]/b",
                "--merge-output-format", "mp4",
                "--write-thumbnail",
                "--convert-thumbnails", "jpg",
                "--write-info-json",
                "-o", str(VID_DIR / f"{vid_id}.%(ext)s"),
                tu,
            ]
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                if mp4_path.exists() and mp4_path.stat().st_size > 15000:
                    success = True
                    break
                last_err = (r.stderr or r.stdout)[-220:].replace("\n", " ")
            except subprocess.TimeoutExpired:
                last_err = "Timeout after 300s"
        if not success:
            print(f"[{idx:2d}/42] FAIL {vid_id}: {last_err}", flush=True)
            fail_cnt += 1
            results.append(meta_entry)
            OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
            continue

    # Read metadata if info.json was saved
    info_fp = VID_DIR / f"{vid_id}.info.json"
    if info_fp.exists():
        try:
            inf = json.loads(info_fp.read_text(encoding="utf-8", errors="replace"))
            ud = inf.get("upload_date") or ""
            if len(ud) == 8:
                meta_entry["date"] = f"{ud[6:8]}.{ud[4:6]}.{ud[0:4]}"
            if inf.get("duration_string"):
                meta_entry["duration"] = inf["duration_string"]
            real_t = (inf.get("title") or "").strip()
            if real_t and len(real_t) > 4 and ("№ 456" in title or title.startswith("Клип ") or title.startswith("Видеозапись ")):
                meta_entry["title"] = real_t[:130]
        except Exception:
            pass
        info_fp.unlink(missing_ok=True)  # keep site/assets/videos clean

    KNOWN_DATES = {
        "v211382737_456239055": "17.03.2022", "v211382737_456239054": "17.03.2022",
        "v211382737_456239053": "17.03.2022", "v211382737_456239052": "17.03.2022",
        "v211382737_456239051": "17.03.2022", "v211382737_456239050": "17.03.2022",
        "v211382737_456239049": "16.03.2022", "v211382737_456239048": "16.03.2022",
        "v211382737_456239047": "16.03.2022", "v211382737_456239046": "16.03.2022",
        "v211382737_456239043": "13.03.2022", "v211382737_456239042": "13.03.2022",
        "v211382737_456239041": "13.03.2022", "v211382737_456239040": "13.03.2022",
        "v211382737_456239039": "13.03.2022", "v211382737_456239038": "13.03.2022",
        "v211382737_456239037": "13.03.2022", "v211382737_456239036": "12.03.2022",
        "v211382737_456239035": "12.03.2022", "v211382737_456239034": "12.03.2022",
    }
    if not meta_entry["date"] and vid_id in KNOWN_DATES:
        meta_entry["date"] = KNOWN_DATES[vid_id]

    meta_entry["file"] = f"assets/videos/{vid_id}.mp4"
    meta_entry["size_mb"] = round(mp4_path.stat().st_size / (1024 * 1024), 2)
    if thumb_path.exists():
        meta_entry["thumb"] = f"assets/videos/{vid_id}.jpg"
    ok_cnt += 1
    print(f"[{idx:2d}/42] OK   {vid_id} ({meta_entry['size_mb']} MB, {meta_entry['date'] or meta_entry['duration']})", flush=True)
    results.append(meta_entry)
    OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

# Save progress
OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
total_mb = sum(r["size_mb"] for r in results)
print(f"\nDONE VIDEOS: ok={ok_cnt}, fail={fail_cnt}, total_size={total_mb:.1f} MB", flush=True)
