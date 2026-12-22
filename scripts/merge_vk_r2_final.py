import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_FILE = ROOT / "site" / "data" / "photos.json"
NEWS_FILE = ROOT / "site" / "data" / "news.json"

photos = json.loads(PHOTOS_FILE.read_text(encoding="utf-8"))
seen = {p["file"] for p in photos}

NEW = [
    ("vk-ds22-renovation-1-24ff2349.jpg", "Центральный вход д/с № 22 «Солнышко» после капремонта", "ВК МБДОУ № 22 Солнышко", "village", "16.09.2026", "vk.ru/public217173712", "https://vk.ru/wall-217173712_1125", "Двухэтажное кирпичное здание, пандус, вывеска и обновлённая входная группа.", 540, 405),
    ("vk-ds22-renovation-2-e9c8cb00.jpg", "Новое ограждение и калитка д/с № 22 «Солнышко»", "ВК МБДОУ № 22 Солнышко", "village", "16.09.2026", "vk.ru/public217173712", "https://vk.ru/wall-217173712_1125", "Зелёный металлический забор с домофоном перед входом в детский сад.", 540, 405),
    ("vk-ds22-renovation-3-78f75699.jpg", "Игровая площадка д/с № 22 «Солнышко» (24.08.2026)", "ВК МБДОУ № 22 Солнышко", "village", "24.08.2026", "vk.ru/public217173712", "https://vk.ru/wall-217173712_1125", "Карусель, скамейка и новый сплошной забор по периметру территории детсада.", 540, 405),
    ("vk-ds22-renovation-4-bcaa7830.jpg", "Обновлённые кровля, водостоки и отмостка д/с № 22 (24.08.2026)", "ВК МБДОУ № 22 Солнышко", "village", "24.08.2026", "vk.ru/public217173712", "https://vk.ru/wall-217173712_1125", "Фасад детского сада № 22 после капитального ремонта крыши и инженерных систем.", 540, 405),
    ("vk-semeyny-plan-2023-26563c73.jpg", "Проектный генплан сквера «Семейный» (июль 2023 г.)", "ВК Коммунарского СП", "archive", "06.07.2023", "vk.ru/public212596723", "https://vk.ru/wall-212596723_167", "Чертёж благоустройства между ул. Школьной, Весовой и Гагарина у Дома культуры: сцена, детские зоны, велопарковка, лаванда.", 749, 987),
    ("vk-youth-trees-1-6179fd82.jpg", "День древонасаждения у стенда «Сквер Семейный»", "ВК Молодёжь Коммунарского СП", "village", "17.10.2025", "vk.ru/public211826121", "https://vk.ru/wall-211826121_111", "Жители и школьники сажают деревья в сквере «Семейный»; справа виден информационный стенд со схемой парка.", 989, 665),
    ("vk-youth-trees-2-be321792.jpg", "Посадка саженцев в п. Верхнегрушевский (октябрь)", "ВК Молодёжь Коммунарского СП", "village", "17.10.2025", "vk.ru/public211826121", "https://vk.ru/wall-211826121_111", "Волонтёры и подростки высаживают молодые деревья вдоль обновлённой дороги.", 997, 671),
    ("vk-museum-1-15ba5dc7.jpg", "Летний пришкольный лагерь «Экоград» с флажками (школа № 33)", "ВКонтакте школы № 33", "events", "11.06.2026", "vk.ru/ssh33", "https://vk.ru/wall-211382737_1850", "Воспитанники лагеря на территории школы № 33 в День России (обложка поста с экскурсией в музей «Уголки Родины»).", 640, 480),
    ("vk-museum-2-3c1d5720.jpg", "Воспитанники лагеря «Экоград» с флагом России", "ВКонтакте школы № 33", "events", "11.06.2026", "vk.ru/ssh33", "https://vk.ru/wall-211382737_1850", "Групповой снимок во дворе МБОУ СОШ № 33 им. Н. П. Ксагорариса.", 640, 480),
    ("vk-museum-3-c85504a9.jpg", "Рисунок «Я люблю Россию!» во дворе школы № 33", "ВКонтакте школы № 33", "events", "11.06.2026", "vk.ru/ssh33", "https://vk.ru/wall-211382737_1850", "На заднем плане слева виден корпус МБОУ СОШ № 33 с зелёной крышей.", 640, 480),
    ("vk-biketour-obelisk-1-fbf33b49.jpg", "Велотур «Дорога памяти» у обелиска ВОВ (май 2025 г.)", "ВКонтакте (Дорога памяти)", "history", "25.05.2025", "vk.ru/wall-224120017_133", "https://vk.ru/wall-224120017_133", "Обелиск воинам Великой Отечественной войны на ул. Железнодорожной, 28 (воздвигнут в 1967 г.).", 640, 850),
    ("vk-ksagoraris-grave-1-d1755bdc.jpg", "Уход за могилой ветерана ВОВ и директора Н. П. Ксагорариса", "ВКонтакте школы № 33", "history", "12.04.2024", "vk.ru/ssh33", "https://vk.ru/wall-211382737_595", "Волонтёры и педагог школы № 33 у памятника Н. П. Ксагорарису (р. 02.12.1925, дата смерти скрыта цветами).", 640, 853),
]

added = 0
for i, (fn, title, alb, cat, dt, src_site, src_url, note, w, h) in enumerate(NEW, 1):
    fp = f"assets/photos/{fn}"
    if fp in seen:
        continue
    photos.insert(0, {
        "id": f"ph-vkr2-{i:02d}",
        "file": fp,
        "title": title,
        "album": alb,
        "category": cat,
        "date": dt,
        "source_site": src_site,
        "source_page": src_url,
        "source_url": src_url,
        "caption_note": note,
        "verified_caption": True,
        "width": w,
        "height": h,
    })
    seen.add(fp)
    added += 1

PHOTOS_FILE.write_text(json.dumps(photos, ensure_ascii=False, indent=2), encoding="utf-8")

news = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
seen_u = {n.get("url", "") for n in news}
NEW_NEWS = [
    {"date": "2026-09-16", "title": "Д/с № 22 «Солнышко» открылся после капремонта кровли, ограждения и инженерных систем", "source": "vk.ru/public217173712", "url": "https://vk.ru/wall-217173712_1125"},
    {"date": "2025-10-17", "title": "День древонасаждения в сквере «Семейный» п. Верхнегрушевский", "source": "vk.ru/public211826121", "url": "https://vk.ru/wall-211826121_111"},
    {"date": "2025-05-25", "title": "Велотур «Дорога памяти» посетил обелиск ВОВ на ул. Железнодорожной, 28", "source": "vk.ru", "url": "https://vk.ru/wall-224120017_133"},
    {"date": "2024-04-12", "title": "Уход волонтёров школы № 33 за могилой Н. П. Ксагорариса в Верхнегрушевском", "source": "vk.ru/ssh33", "url": "https://vk.ru/wall-211382737_595"},
    {"date": "2023-07-06", "title": "Публичное обсуждение проекта и генплана сквера «Семейный»", "source": "vk.ru/public212596723", "url": "https://vk.ru/wall-212596723_167"},
]
an = 0
for n in NEW_NEWS:
    if n["url"] not in seen_u:
        news.append(n)
        seen_u.add(n["url"])
        an += 1
news.sort(key=lambda x: x.get("date", ""), reverse=True)
NEWS_FILE.write_text(json.dumps(news, ensure_ascii=False, indent=2), encoding="utf-8")

vc = sum(1 for p in photos if p.get("verified_caption"))
print(f"MERGED VK R2: +{added} photos -> total={len(photos)} (verified={vc}), +{an} news -> total={len(news)}")
