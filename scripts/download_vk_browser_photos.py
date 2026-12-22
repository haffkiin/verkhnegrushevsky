"""Download the verified high-resolution VK photographs reported by the live browser subagent
(chapel, obelisk, park tree-planting, school 2026 events, camp Ekograd, Yuny Patriot hike).
"""
import hashlib
import json
import re
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
DATA_DIR = ROOT / "site" / "data"
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0", "Referer": "https://vk.ru/"}

ITEMS = [
    {
        "id": "ph-vk-chapel-2023",
        "prefix": "vk-chapel-2023",
        "url": "https://sun9-38.userapi.com/s/v1/ig2/hxB8HQvOnYjZiUfTGu7Eb1qEZp8vaehKK3aaARki6PLAhrR5erIXSorRhm1wYfVzDdf5EDQTEWmJ32FTUldi-Ju4.jpg?quality=96&as=32x32,48x48,72x72,108x108,160x160,240x240,360x360,480x480,540x540,640x640,720x720,1080x1080,1280x1280,1440x1440,1679x1679&from=bu&u=EkLejCwEYy3N9xHoWObzEQVmaW_zKIBMz7aEdmFplf8&cs=1280x0",
        "fallback": "https://sun9-38.userapi.com/s/v1/ig2/hxB8HQvOnYjZiUfTGu7Eb1qEZp8vaehKK3aaARki6PLAhrR5erIXSorRhm1wYfVzDdf5EDQTEWmJ32FTUldi-Ju4.jpg?quality=96&as=32x32,48x48,72x72,108x108,160x160,240x240,360x360,480x480,540x540,640x640,720x720,1080x1080,1280x1280,1440x1440,1679x1679&from=bu&u=EkLejCwEYy3N9xHoWObzEQVmaW_zKIBMz7aEdmFplf8&cs=640x0",
        "title": "Строительство часовни в п. Верхнегрушевский (июль 2023)",
        "album": "Посёлок Верхнегрушевский (ВК, 2023–2026)",
        "date": "18.07.2023",
        "category": "village",
        "source_site": "vk.ru/octobdonland",
        "source_page": "https://vk.ru/wall-148361848_7945",
        "caption_note": "Кладка стен и обустройство часовни святых новомучеников и исповедников Церкви Русской.",
    },
    {
        "id": "ph-vk-obelisk-2026",
        "prefix": "vk-obelisk-2026",
        "url": "https://sun9-82.userapi.com/s/v1/ig2/qSlkO1I3lQJPo2j2sLsAbxmHW9XBNuc5aAJ0FIhOykHzy7ZLEY4LvTpkZwC-L5aWzzw_b2gfMGC1s1ltYGLxZBQM.jpg?quality=95&crop=0,0,1000,564&as=32x18,48x27,72x41,108x61,160x90,240x135,360x203,480x271,540x305,640x361,720x406,1000x564&from=bu&u=yPisTOUPakpd9V-hq5qCTeXaGDn6r1v5kQDCWVn70aA&cs=1000x0",
        "title": "Уборка территории обелиска в п. Верхнегрушевский ко Дню Победы",
        "album": "Посёлок Верхнегрушевский (ВК, 2023–2026)",
        "date": "05.2026",
        "category": "history",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_1802",
        "caption_note": "Учащиеся МБОУ СОШ № 33 им. Н. П. Ксагорариса наводят порядок у мемориала.",
    },
    {
        "id": "ph-vk-park-trees-2026",
        "prefix": "vk-park-trees-2026",
        "url": "https://sun9-45.vkuserphoto.ru/s/v1/ig2/oN6pR_WY70pjcVfC_F_kQFQZrQi1KH1OvyRx5XttjUhGSBFFU3-sESRfZfy_MCO_lK5QFHXTS7akAMFWCwmTnUWkPyqtTQ.jpg?quality=95&crop=0,0,1920,1440&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=3kjWaZZHupSVPN5ftXoKaEwhp5qYqxsmPJ1HfsDTxew&cs=1280x0",
        "fallback": "https://sun9-45.vkuserphoto.ru/s/v1/ig2/oN6pR_WY70pjcVfC_F_kQFQZrQi1KH1OvyRx5XttjUhGSBFFU3-sESRfZfy_MCO_lK5QFHXTS7akAMFWCwmTnUWkPyqtTQ.jpg?quality=95&crop=0,0,1920,1440&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=3kjWaZZHupSVPN5ftXoKaEwhp5qYqxsmPJ1HfsDTxew&cs=640x0",
        "title": "День древонасаждения в парке п. Верхнегрушевский (9–11 классы)",
        "album": "Посёлок Верхнегрушевский (ВК, 2023–2026)",
        "date": "2026",
        "category": "village",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2054",
        "caption_note": "Старшеклассники школы № 33 высаживают деревья в парке посёлка.",
    },
    {
        "id": "ph-vk-dedmoroz-real-2026",
        "prefix": "vk-dedmoroz-real",
        "url": "https://sun9-82.userapi.com/s/v1/ig2/afl64NfDYdolB1WtG-kglt5FnckEGXEef-piqOqH3yEOxjvfxc8IES77hSL9Rm0gUR_7e0f1g6qJOTQ4taxifKfsHInSNA.jpg?quality=95&as=32x23,48x35,72x52,108x78,160x115,240x173,360x259,480x346,540x389,640x461,720x519,1080x778,1280x922,1440x1037,2560x1844&from=bu&u=tMk3JYSPe1gfXZzT_rgPaF1O-APpLeC98z28LQsknMU&cs=1280x0",
        "fallback": "https://sun9-82.userapi.com/s/v1/ig2/afl64NfDYdolB1WtG-kglt5FnckEGXEef-piqOqH3yEOxjvfxc8IES77hSL9Rm0gUR_7e0f1g6qJOTQ4taxifKfsHInSNA.jpg?quality=95&as=32x23,48x35,72x52,108x78,160x115,240x173,360x259,480x346,540x389,640x461,720x519,1080x778,1280x922,1440x1037,2560x1844&from=bu&u=tMk3JYSPe1gfXZzT_rgPaF1O-APpLeC98z28LQsknMU&cs=640x0",
        "title": "Творческая мастерская «Российский детский Дед Мороз» в школе № 33",
        "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
        "date": "22.12.2026",
        "category": "events",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2148",
        "caption_note": "Ребята мастерят новогодние поделки-ёлочки для сотрудников ФАПа п. Верхнегрушевский.",
    },
    {
        "id": "ph-vk-hero-lesson-2026",
        "prefix": "vk-hero-lesson-2026",
        "url": "https://sun9-65.vkuserphoto.ru/s/v1/ig2/ohNZrEIFbf5PpZATzPZ7ixsRYwj64diNRvJVL3Mn54F0mv1N__P2w1sUDB3JZPRKYIm6pL4e6mloCJiR98mLxxhI.jpg?quality=95&crop=228,0,2102,1182&as=32x18,48x27,72x40,108x61,160x90,240x135,360x202,480x270,540x304,640x360,720x405,1080x607,1280x720,1440x810,2102x1182&from=bu&u=Nedqn74MLZTcVvAFOIbE4D8wPTISbqzj12NQLiKIxSo&cs=1280x0",
        "fallback": "https://sun9-65.vkuserphoto.ru/s/v1/ig2/ohNZrEIFbf5PpZATzPZ7ixsRYwj64diNRvJVL3Mn54F0mv1N__P2w1sUDB3JZPRKYIm6pL4e6mloCJiR98mLxxhI.jpg?quality=95&crop=228,0,2102,1182&as=32x18,48x27,72x40,108x61,160x90,240x135,360x202,480x270,540x304,640x360,720x405,1080x607,1280x720,1440x810,2102x1182&from=bu&u=Nedqn74MLZTcVvAFOIbE4D8wPTISbqzj12NQLiKIxSo&cs=640x0",
        "title": "Урок Мужества в День Героев Отечества (школа № 33)",
        "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
        "date": "12.2026",
        "category": "history",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2130",
        "caption_note": "Встреча школьников с участником СВО сержантом А. В. Степановым (150-я гв. мсд, 102 полк).",
    },
    {
        "id": "ph-vk-zhukov-2026",
        "prefix": "vk-zhukov-2026",
        "url": "https://sun9-51.vkuserphoto.ru/s/v1/ig2/Kjj8ST2VjU0f8Ww1gew_-n1TNdIeu9CIOZ42PurCkoGl5Aa8GQRc9C7MlO8RHmRskuj_lzRsp4QTCXr44ct6tvtu.jpg?quality=95&crop=0,0,1920,1440&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=FaDuRpjtfYU55tJvyy6K3A3mrqtwWMv6_TPIJ_TjxbQ&cs=1280x0",
        "fallback": "https://sun9-51.vkuserphoto.ru/s/v1/ig2/Kjj8ST2VjU0f8Ww1gew_-n1TNdIeu9CIOZ42PurCkoGl5Aa8GQRc9C7MlO8RHmRskuj_lzRsp4QTCXr44ct6tvtu.jpg?quality=95&crop=0,0,1920,1440&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=FaDuRpjtfYU55tJvyy6K3A3mrqtwWMv6_TPIJ_TjxbQ&cs=640x0",
        "title": "«Разговоры о важном» к 130-летию Г. К. Жукова (школа № 33)",
        "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
        "date": "07.12.2026",
        "category": "school",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2127",
        "caption_note": "Занятие ко Дню Героев Отечества в МБОУ СОШ № 33 им. Н. П. Ксагорариса.",
    },
    {
        "id": "ph-vk-cvetik-2026",
        "prefix": "vk-cvetik-2026",
        "url": "https://sun9-81.vkuserphoto.ru/s/v1/ig2/4cyBorPFGGmy_Dl61lfcL6cWdFr2tN0ZG-cvfPuUto5Htb6DAjxI6v8GwgvaSFhAdI-z4hmS2Mmc9D6qw0OUJ-mb6PUP7w.jpg?quality=95&crop=0,0,1710,1313&as=32x25,48x37,72x55,108x83,160x123,240x184,360x276,480x369,540x415,640x491,720x553,1080x829,1280x983,1440x1106,1710x1313&from=bu&u=LqRFwR2LQZF5QTO9MueiwV9k2yzoG71fVRhnVGuArb0&cs=1280x0",
        "fallback": "https://sun9-81.vkuserphoto.ru/s/v1/ig2/4cyBorPFGGmy_Dl61lfcL6cWdFr2tN0ZG-cvfPuUto5Htb6DAjxI6v8GwgvaSFhAdI-z4hmS2Mmc9D6qw0OUJ-mb6PUP7w.jpg?quality=95&crop=0,0,1710,1313&as=32x25,48x37,72x55,108x83,160x123,240x184,360x276,480x369,540x415,640x491,720x553,1080x829,1280x983,1440x1106,1710x1313&from=bu&u=LqRFwR2LQZF5QTO9MueiwV9k2yzoG71fVRhnVGuArb0&cs=640x0",
        "title": "Занятие «Цветик-семицветик добрых дел» в 3 классе школы № 33",
        "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
        "date": "01.12.2026",
        "category": "events",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2119",
        "caption_note": "Мероприятие к Международному дню инвалидов.",
    },
    {
        "id": "ph-vk-hike-2026",
        "prefix": "vk-hike-2026",
        "url": "https://sun9-48.vkuserphoto.ru/s/v1/ig2/Ie72gOKt82r-eSBmmt8A-498nBPqrS_UFm6lFfHudBagrvYNXswFlJzXZkro2uDdqmMph_e5iGzPHCmgzz7uUeyIUB-l7w.jpg?quality=95&crop=0,392,1182,1774&as=32x48,48x72,72x108,108x162,160x240,240x360,360x540,480x720,540x810,640x961,720x1081,1080x1621,1182x1774&from=bu&u=iVbX3rIJb93y2imIoMSlGkF_A5TLyFCNsLFyPu34Flk&cs=1080x0",
        "fallback": "https://sun9-48.vkuserphoto.ru/s/v1/ig2/Ie72gOKt82r-eSBmmt8A-498nBPqrS_UFm6lFfHudBagrvYNXswFlJzXZkro2uDdqmMph_e5iGzPHCmgzz7uUeyIUB-l7w.jpg?quality=95&crop=0,392,1182,1774&as=32x48,48x72,72x108,108x162,160x240,240x360,360x540,480x720,540x810,640x961,720x1081,1080x1621,1182x1774&from=bu&u=iVbX3rIJb93y2imIoMSlGkF_A5TLyFCNsLFyPu34Flk&cs=640x0",
        "title": "Поход отряда «Юный патриот им. А. К. Гургеняна» и 4 класса",
        "album": "Посёлок Верхнегрушевский (ВК, 2023–2026)",
        "date": "02.10.2026",
        "category": "sport",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2027",
        "caption_note": "Однодневный 5-км поход юнармейцев и «Орлят России» школы № 33.",
    },
    {
        "id": "ph-vk-ekograd-2026",
        "prefix": "vk-ekograd-2026",
        "url": "https://sun9-70.vkuserphoto.ru/s/v1/ig2/8iAimP5KoBQAOpCgBgJUNZ9EutN55tOKxhY55K90y860LyyD23xPfpSdQ_Fn0j6vSfNkIsJL7dggApl6EMi9ZEVJmcRJOw.jpg?quality=95&crop=0,0,1920,1440&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=LQSyzM8bM00nzF1-aZP91L-1xhXfC6mO5eAhGuZBL8E&cs=1280x0",
        "fallback": "https://sun9-70.vkuserphoto.ru/s/v1/ig2/8iAimP5KoBQAOpCgBgJUNZ9EutN55tOKxhY55K90y860LyyD23xPfpSdQ_Fn0j6vSfNkIsJL7dggApl6EMi9ZEVJmcRJOw.jpg?quality=95&crop=0,0,1920,1440&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=LQSyzM8bM00nzF1-aZP91L-1xhXfC6mO5eAhGuZBL8E&cs=640x0",
        "title": "Пришкольный лагерь «Экоград» и встреча с медсестрой ФАПа К. И. Степаненко",
        "album": "Посёлок Верхнегрушевский (ВК, 2023–2026)",
        "date": "18.06.2026",
        "category": "events",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_1860",
        "caption_note": "Летняя смена в МБОУ СОШ № 33 п. Верхнегрушевский.",
    },
]


def fetch_img(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
        data = r.read()
        if len(data) < 10000:
            raise ValueError(f"too small: {len(data)}")
        return data


def jpeg_size(data):
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        m = data[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        if m in (0xD8, 0xD9, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
        else:
            ln = int.from_bytes(data[i + 2:i + 4], "big")
            if ln < 2:
                break
            i += 2 + ln
    return 0, 0


def main():
    photos = json.loads((DATA_DIR / "photos.json").read_text(encoding="utf-8"))
    new_ids = {x["id"] for x in ITEMS}
    photos = [p for p in photos if p["id"] not in new_ids]

    added = []
    for it in ITEMS:
        data = None
        used_url = it["url"]
        for cand in [it["url"], it.get("fallback")]:
            if not cand:
                continue
            try:
                data = fetch_img(cand)
                used_url = cand
                break
            except Exception as e:
                print(f"  retry {it['id']}: {e}")
        if not data:
            print(f"  FAIL {it['id']}")
            continue
        h = hashlib.sha256(data).hexdigest()[:8]
        fn = f"{it['prefix']}-{h}.jpg"
        (PHOTOS_DIR / fn).write_bytes(data)
        w, ht = jpeg_size(data)
        print(f"  OK {fn}: {w}x{ht} ({len(data)//1024}KB)")
        added.append({
            "id": it["id"],
            "file": f"assets/photos/{fn}",
            "width": w,
            "height": ht,
            "bytes": len(data),
            "title": it["title"],
            "album": it["album"],
            "date": it["date"],
            "category": it["category"],
            "source_site": it["source_site"],
            "source_page": it["source_page"],
            "source_url": used_url,
            "caption_note": it["caption_note"],
            "verified_caption": True,
        })

    # Place fresh authentic VK village photos right after Wikimedia Grushevka/Kamenolomni
    merged = photos[:2] + added + photos[2:]
    (DATA_DIR / "photos.json").write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: added {len(added)} VK photos; total in photos.json = {len(merged)}")


if __name__ == "__main__":
    main()
