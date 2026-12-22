"""Build clean structured JSON datasets in site/data/ from real crawled research files."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
DATA_DIR = ROOT / "site" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def fix_photo_manifest():
    ps = json.loads((DATA_DIR / "photos.json").read_text(encoding="utf-8"))
    # Visually verified captions from direct inspection during this build
    verified_overrides = {
        "ph-001": {
            "title": "Архивное фото педагогов школы № 33 с цветами",
            "album": "Исторический фотоархив школы № 33",
            "date": "Точный год уточняется (XX век)",
            "category": "history",
            "caption_note": "Подлинный чёрно-белый снимок с официального альбома zwonok.ucoz.ru/photo/1. Будем рады уточнить год и имена с помощью старожилов.",
        },
        "ph-002": {
            "title": "Стенд «Наши учителя» школы № 33 (с Н. П. Ксагорарисом)",
            "album": "Исторический фотоархив школы № 33",
            "date": "Точный год уточняется (вторая половина XX века)",
            "category": "history",
            "caption_note": "На стенде: Е. Е. Склярова, Н. П. Ксагорарис, М. И. Старцева, А. И. Козьменко, В. И. Авилов, В. Г. Шерстнева, Т. И. Канищева, В. И. Мисиков, И. И. Назарова, Т. А. Калиниченко, Н. А. Трофименко. Источник: zwonok.ucoz.ru/photo/1.",
        },
        "ph-003": {
            "title": "Архивное фото учителей совхоза № 10 (ранние годы)",
            "album": "Исторический фотоархив школы № 33",
            "date": "Точный год уточняется (XX век)",
            "category": "history",
            "caption_note": "Подлинный чёрно-белый снимок с весенними ветками и флажком из альбома zwonok.ucoz.ru/photo/1.",
        },
        "ph-wiki-grushevka": {
            "title": "Река Грушевка у посёлка Молодёжный",
            "album": "Река Грушевка и округа",
            "date": "Wikimedia Commons",
            "category": "village",
            "caption_note": "Левый приток Тузлова (бассейн Дона), давший имя посёлку Верхнегрушевский. Фото: Wikimedia Commons (CC).",
        },
        "ph-wiki-kamenolomni": {
            "title": "Свято-Михайловский храм, р.п. Каменоломни",
            "album": "Река Грушевка и округа",
            "date": "Wikimedia Commons",
            "category": "village",
            "caption_note": "Административный центр Октябрьского района (~9 км от Верхнегрушевского). Фото: Wikimedia Commons (CC).",
        },
        "ph-006": {
            "title": "Фасад МБОУ СОШ № 33 (архивный снимок к 75-летию Ростовской области)",
            "album": "Школа и территория",
            "date": "2012 (по плакату «1937–2012»)",
            "category": "school",
            "caption_note": "Официальный фотоальбом zwonok.ucoz.ru/photo/shkola/5. На окне виден юбилейный лист 75-летия Ростовской области.",
        },
        "ph-007": {
            "title": "Фойе школы № 33 со стендом государственной символики",
            "album": "Школа и территория",
            "date": "Архив школы",
            "category": "school",
            "caption_note": "Флаги и гербы Российской Федерации, Ростовской области и Октябрьского района. Источник: zwonok.ucoz.ru/photo/shkola/5.",
        },
        "ph-008": {
            "title": "Летние командные игры во дворе школы № 33",
            "album": "Начальная школа: здоровьесбережение",
            "date": "Архив школы",
            "category": "school",
            "caption_note": "Перетягивание рук на школьном газоне. Источник: zwonok.ucoz.ru/photo/4.",
        },
        "ph-017": {
            "title": "Учебная тренировка по первой медицинской помощи",
            "album": "Жизнь школы в фотографиях",
            "date": "Архив школы",
            "category": "events",
            "caption_note": "Отработка наложения повязок на школьных занятиях/соревнованиях. Источник: zwonok.ucoz.ru/photo/3.",
        },
        "ph-018": {
            "title": "Учебные занятия по ОБЖ в средствах защиты",
            "album": "Жизнь школы в фотографиях",
            "date": "Архив школы",
            "category": "events",
            "caption_note": "Школьный кабинет ОБЖ со стендами гражданской обороны. Источник: zwonok.ucoz.ru/photo/3.",
        },
        "ph-025": {
            "title": "Отремонтированный кабинет Центра «Точка роста»",
            "album": "Центр «Точка роста»",
            "date": "2023",
            "category": "tochka",
            "caption_note": "Помещение оформлено при поддержке нацпроекта «Образование». Источник: zwonok.ucoz.ru/index/galereja_centra_tochka_rosta/0-481.",
        },
        "ph-027": {
            "title": "Кабинет № 12 «Точка роста»: химия и биология",
            "album": "Центр «Точка роста»",
            "date": "2023",
            "category": "tochka",
            "caption_note": "Источник: zwonok.ucoz.ru/index/galereja_centra_tochka_rosta/0-481.",
        },
        "ph-028": {
            "title": "Центральный вход МБОУ СОШ № 33, ул. Школьная, 1",
            "album": "Центр «Точка роста»",
            "date": "2023 (афиша «85 лет Октябрьский район»)",
            "category": "school",
            "caption_note": "Таблички школы, режима работы (ПН–ПТ 08:00–18:00) и центра «Точка роста». Источник: zwonok.ucoz.ru.",
        },
        "ph-033": {
            "title": "Школьная столовая МБОУ СОШ № 33",
            "album": "Школьный фотоархив",
            "date": "Архив школы",
            "category": "school",
            "caption_note": "Раздача горячей выпечки/запеканки. Источник: zwonok.ucoz.ru/index/fotografii/0-374.",
        },
        "ph-060": {
            "title": "Урок в начальных классах 1 сентября 2014 года",
            "album": "1 сентября 2014 года",
            "date": "01.09.2014",
            "category": "school",
            "caption_note": "Ученики и родители на первом уроке учебного года. Источник: zwonok.ucoz.ru/index/1_sentjabrja_2014_goda/0-200.",
        },
        "ph-137": {
            "title": "Сельский дом культуры Коммунарского поселения (ракурс с пандусом)",
            "album": "Культура Коммунарского поселения",
            "date": "Архив kommunarskoe.ru",
            "category": "village",
            "caption_note": "Опубликовано без подписи конкретного посёлка на странице kommunarskoe.ru/settlement/cultura/.",
        },
        "ph-138": {
            "title": "Фасад сельского дома культуры Коммунарского поселения",
            "album": "Культура Коммунарского поселения",
            "date": "Архив kommunarskoe.ru",
            "category": "village",
            "caption_note": "Опубликовано на общей странице учреждений культуры kommunarskoe.ru/settlement/cultura/.",
        },
        "ph-139": {
            "title": "Здание Дома культуры Коммунарского сельского поселения",
            "album": "Культура Коммунарского поселения",
            "date": "Архив kommunarskoe.ru",
            "category": "village",
            "caption_note": "Опубликовано на общей странице kommunarskoe.ru/settlement/cultura/.",
        },
        "ph-140": {
            "title": "Одноэтажный сельский клуб Коммунарского поселения",
            "album": "Культура Коммунарского поселения",
            "date": "Архив kommunarskoe.ru",
            "category": "village",
            "caption_note": "Опубликовано на общей странице kommunarskoe.ru/settlement/cultura/.",
        },
        "ph-096": {
            "title": "Инфографика «Госуслуги Моя школа» (август 2026)",
            "album": "Хроника августа 2026 года",
            "date": "08.2026",
            "category": "archive",
            "caption_note": "Информационная карточка со страницы zwonok.ucoz.ru/index/avgust/0-558.",
        },
        "ph-097": {
            "title": "Информационная карточка платформы «Моя школа», лист 2",
            "album": "Хроника августа 2026 года",
            "date": "08.2026",
            "category": "archive",
            "caption_note": "Материал страницы zwonok.ucoz.ru/index/avgust/0-558.",
        },
        "ph-098": {
            "title": "Информационная карточка платформы «Моя школа», лист 3",
            "album": "Хроника августа 2026 года",
            "date": "08.2026",
            "category": "archive",
            "caption_note": "Материал страницы zwonok.ucoz.ru/index/avgust/0-558.",
        },
    }

    for p in ps:
        ov = verified_overrides.get(p["id"])
        if ov:
            p.update(ov)
            p["verified_caption"] = True
        else:
            # Make sure no misleading auto-guess remains for uninspected frames
            if not p.get("caption_note"):
                p["caption_note"] = "Кадр из альбома официального источника без индивидуальной подписи."
            p["verified_caption"] = False

    (DATA_DIR / "photos.json").write_text(json.dumps(ps, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"photos.json refined: {len(ps)} items ({sum(1 for p in ps if p.get('verified_caption'))} visually verified captions)")


def build_school_links():
    zw = json.loads((RESEARCH / "zwonok_full.json").read_text(encoding="utf-8"))
    home_links = zw.get("home_links", [])

    def group_link(label: str, url: str) -> str:
        txt = f"{label} {url}".lower()
        if any(k in txt for k in ["2024", "2025", "2026", "январ", "феврал", "март", "апрел", "декабр", "август", "сентябр", "октябр", "ноябр", "архив", "новост"]):
            return "Хроника 2024–2026"
        if any(k in txt for k in ["гиа", "егэ", "огэ", "ис_", "is_", "экзам"]):
            return "ГИА, ОГЭ и ЕГЭ"
        if any(k in txt for k in ["питани", "меню", "food", "пище"]):
            return "Питание"
        if any(k in txt for k in ["прием", "приём", "перевод", "1 класс", "устав", "лиценз", "аккредитац", "локальн", "документ", "приказ", "договор", "политик", "коррупц", "положен", "федеральн", "муниципальн"]):
            return "Документы и приём"
        if any(k in txt for k in ["точк", "педагог", "состав", "наставн", "образован", "программ", "фгос", "эиос", "фгис", "учебн", "уровн"]):
            return "Обучение и «Точка роста»"
        if any(k in txt for k in ["юид", "юнарм", "побед", "свеч", "солдат", "вахт", "патриот", "галактик", "движен", "навигатор", "медиацентр", "музе", "истор", "гимн"]):
            return "Память и воспитание"
        if any(k in txt for k in ["безопасн", "профилакт", "пожар", "грипп", "травм", "сниус", "снюс", "интернет", "железнодорож", "водн"]):
            return "Безопасность и здоровье"
        if any(k in txt for k in ["фото", "галере", "альбом", "photo"]):
            return "Фотоальбомы"
        return "Разделы и события"

    cleaned = []
    seen = set()
    for lk in home_links:
        u = lk["url"].strip()
        lb = re.sub(r"\s+", " ", lk["label"]).strip()
        if not u or u in seen or len(lb) < 2 or "pitanie.onf.ru" in u:
            continue
        if u.endswith((".jpg", ".png", ".gif", ".jpeg")):
            continue
        seen.add(u)
        cleaned.append({
            "label": lb,
            "url": u,
            "group": group_link(lb, u),
        })

    (DATA_DIR / "school_links.json").write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"school_links.json built: {len(cleaned)} links")


def build_news():
    items = []
    # 1. Recent Kommunarskoe news (directly from research/kommunarskoe_clean.json)
    km_path = RESEARCH / "kommunarskoe_clean.json"
    if km_path.exists():
        km = json.loads(km_path.read_text(encoding="utf-8"))
        lines = km.get("/info/news/", {}).get("lines", [])
        date_re = re.compile(r"^(\d{2}\.\d{2}\.\d{4})$")
        for i, ln in enumerate(lines):
            m = date_re.match(ln)
            if m and i > 0:
                title = lines[i - 1]
                if len(title) > 10 and title != "Новости":
                    items.append({
                        "date": m.group(1),
                        "title": title,
                        "source": "kommunarskoe.ru",
                        "url": "http://www.kommunarskoe.ru/info/news/",
                        "scope": "Коммунарское поселение",
                    })
    # 2. School 2024–2026 highlights from zwonok_monthly.json
    zw_m_path = RESEARCH / "zwonok_monthly.json"
    if zw_m_path.exists():
        zwm = json.loads(zw_m_path.read_text(encoding="utf-8"))
        for k, v in zwm.items():
            txt = v.get("text", "").strip()
            if len(txt) < 40:
                continue
            first_line = next((ln for ln in txt.splitlines() if len(ln) > 18), v.get("title", ""))
            clean_title = v.get("title", "").replace("МОУ СОШ №33 -", "").strip()
            items.append({
                "date": "2024–2026" if "560" not in k else "2026",
                "title": f"{clean_title}: {first_line[:110]}",
                "source": "zwonok.ucoz.ru",
                "url": v["url"],
                "scope": "Школа № 33",
            })

    # Add curated dated items from verified web searches (2022–2026)
    curated = [
        {
            "date": "08.2026",
            "title": "Переход на платформу «Госуслуги Моя школа» с 1 сентября",
            "source": "zwonok.ucoz.ru",
            "url": "https://zwonok.ucoz.ru/index/avgust/0-558",
            "scope": "Школа № 33",
        },
        {
            "date": "22.09.2026",
            "title": "Отряд ЮИД провёл «Посвящение первоклассников в пешеходы»",
            "source": "zwonok.ucoz.ru",
            "url": "https://zwonok.ucoz.ru/index/juid/0-542",
            "scope": "Школа № 33",
        },
        {
            "date": "10.11.2025",
            "title": "Акция ЮИД «NEXT», «Засветись» и «Пешеход на переход» для 1 и 3 классов",
            "source": "zwonok.ucoz.ru",
            "url": "https://zwonok.ucoz.ru/index/juid/0-542",
            "scope": "Школа № 33",
        },
        {
            "date": "04.2025",
            "title": "Открытие нового сквера «Семейный» (площадь до 1 га) в п. Верхнегрушевский",
            "source": "octobdonland.ru",
            "url": "https://octobdonland.ru/",
            "scope": "Посёлок Верхнегрушевский",
        },
        {
            "date": "15.11.2023",
            "title": "МБОУ СОШ № 33 присвоено имя ветерана ВОВ Н. П. Ксагорариса, открыта мемориальная доска",
            "source": "octobdonland.ru",
            "url": "https://octobdonland.ru/",
            "scope": "Школа № 33",
        },
        {
            "date": "09.2023",
            "title": "Начало работы Центра образования «Точка роста» в школе № 33",
            "source": "zwonok.ucoz.ru",
            "url": "https://zwonok.ucoz.ru/index/meroprijatija/0-485",
            "scope": "Школа № 33",
        },
        {
            "date": "09.2022",
            "title": "Освящение купола и креста для часовни святых новомучеников и исповедников Церкви Русской",
            "source": "shahteparh.ru",
            "url": "https://shahteparh.ru/",
            "scope": "Посёлок Верхнегрушевский",
        },
    ]

    merged = curated + items[:22]
    # Deduplicate by title
    seen = set()
    uniq = []
    for it in merged:
        key = it["title"].strip().lower()[:60]
        if key not in seen:
            seen.add(key)
            uniq.append(it)
    (DATA_DIR / "news.json").write_text(json.dumps(uniq, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"news.json built: {len(uniq)} items")


if __name__ == "__main__":
    fix_photo_manifest()
    build_school_links()
    build_news()
