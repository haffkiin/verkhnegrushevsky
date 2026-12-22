"""Replace generic zwonok.ucoz.ru headers with exact section titles, categories, and verified years."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_FILE = ROOT / "site" / "data" / "photos.json"

# Exact verified mapping: URL substring -> (Russian title, category, year or None, year_label or None)
ZW_RULES = {
    "/index/subbotnik/0-68": ("Субботник в школе № 33", "subbotnik", None, None),
    "/index/den_drevonasazhdenij/0-194": ("День древонасаждения (школа № 33)", "subbotnik", None, None),
    "/index/realizacija_programmy_po_blagoustrojstvu_shkolnoj_territorii/0-148": ("Благоустройство школьной территории", "subbotnik", None, None),
    "/index/shkolnyj_muzej/0-541": ("Школьный музей МБОУ СОШ № 33", "monument", 2025, "2025"),
    "/index/kalendar_k_80_j_godovshhine_pobedy": ("Календарь к 80-летию Победы", "monument", 2025, "2025"),
    "/index/akcija_belye_zhuravli/0-284": ("Акция памяти «Белые журавли»", "monument", None, None),
    "/index/akcija_quot_pozdrav_voina_quot/0-86": ("Акция «Поздравь воина»", "monument", None, None),
    "/index/akcija_svecha_pamjati/0-339": ("Акция «Свеча памяти»", "monument", None, None),
    "/index/muzejnyj_urok_quot_vakhta_pamjati": ("Музейный урок «Вахта памяти воинской славы»", "monument", None, None),
    "/index/cmotr_stroja_i_pesni/0-183": ("Смотр строя и песни (школа № 33)", "monument", None, None),
    "/index/profilaktika_grippa/0-486": ("Профилактика гриппа и здоровье (памятки)", "health", None, None),
    "/index/den_bolshoj_profilaktiki/0-136": ("День большой профилактики", "health", None, None),
    "/index/akt_proverki_rospotrebnadzor/0-307": ("Документ: акт проверки Роспотребнадзора", "health", None, None),
    "/photo/zdorovesberegajushhie_tekhnologii_v_nachalnoj_shkole/4": ("Здоровьесбережение в начальной школе", "health", None, None),
    "/index/stranica_pedagoga_psikhologa/0-548": ("Страница педагога-психолога", "health", 2025, "2025"),
    "/index/juid/0-542": ("Отряд ЮИД школы № 33", "activities", 2025, "2025"),
    "/index/rajonnyj_konkurs_otrjadov_juid/0-192": ("Районный конкурс отрядов ЮИД", "activities", None, None),
    "/index/prijom_v_peshekhody/0-84": ("Приём первоклассников в пешеходы", "activities", None, None),
    "/index/corevnovanija_po_pozharno_prikladnomu/0-201": ("Пожарно-прикладной спорт (ЮДП)", "activities", None, None),
    "/index/sorevnovanija_po_pozharno_prikladnomu_sportu": ("Соревнования дружин юных пожарных", "activities", None, None),
    "/index/kross_nacii_2013/0-144": ("«Кросс нации» 2013 (школа № 33)", "activities", 2013, "2013"),
    "/index/kross_nacii/0-120": ("«Кросс нации» (школа № 33)", "activities", None, None),
    "/index/prezidentskie_sportivnye_igry/0-434": ("Президентские спортивные игры", "activities", None, None),
    "/index/osennij_bal/0-285": ("Осенний бал в школе № 33", "activities", None, None),
    "/index/shkolnyj_teatr/0-447": ("Школьный театр СОШ № 33", "activities", None, None),
    "/index/meroprijatija/0-485": ("Мероприятия МБОУ СОШ № 33", "activities", None, None),
    "/index/prazdnichnye_meroprijatija_posvjashhennye_77_letiju_rostovskoj_oblasti/0-202": ("77-летие Ростовской области (2014)", "activities", 2014, "2014"),
    "/index/den_350_letija_rozhdenija_petra_velikogo/0-445": ("350-летие Петра Великого (2022)", "activities", 2022, "2022"),
    "/index/smotr_festival_s_petrovskikh_vremen_do_nashikh_dnej/0-435": ("Фестиваль «С петровских времён до наших дней»", "activities", 2022, "2022"),
    "/index/krashe_net_rodnogo_kraja/0-264": ("Краеведческий конкурс «Краше нет родного края»", "village", None, None),
    "/index/shkola_na_karte/0-110": ("Школа № 33 на карте посёлка", "village", None, None),
    "/index/konkurs_sochinenij_shkolnikov_rostovskoj_oblasti/0-147": ("Конкурс сочинений школьников области", "activities", None, None),
    "/index/prizjor_regionalnogo_tura/0-135": ("Призёр регионального тура олимпиады", "activities", None, None),
    "/index/rajonnyj_seminar_bibliotekarej/0-186": ("Районный семинар библиотекарей", "school", None, None),
    "/index/1_sentjabrja_2014_goda/0-200": ("1 сентября 2014 года в школе № 33", "school", 2014, "2014"),
    "/index/pitanie_uchashhikhsja/0-146": ("Школьная столовая и питание", "school", None, None),
    "/index/besplatnoe_gorjachee_pitanie_dlja_1_4_klassov/0-397": ("Горячее питание 1–4 классов", "school", None, None),
    "/index/lgotnoe_pitanie/0-398": ("Льготное питание школьников", "school", None, None),
    "/index/roditelskij_kontrol/0-394": ("Родительский контроль питания", "school", None, None),
    "/index/kabinet_bzhd/0-449": ("Кабинет БЖД школы № 33", "school", None, None),
    "/index/kabinet_obzh/0-448": ("Кабинет ОБЖ школы № 33", "school", None, None),
    "/index/pedagogicheskij_sostav/0-480": ("Педагогический состав СОШ № 33", "school", None, None),
    "/index/rukovodstvo/0-209": ("Руководство школы № 33", "school", None, None),
    "/index/rezhim_zanjatij_centra_obrazovanija_tochka_rosta/0-490": ("Центр «Точка роста» (школа № 33)", "school", None, None),
    "/index/razgovory_o_vazhnom/0-458": ("«Разговоры о важном» (СОШ № 33)", "school", None, None),
    "/index/proforientacija/0-484": ("Профориентация школьников", "school", None, None),
    "/index/fotografii/0-374": ("Фотоархив школы № 33", "school", None, None),
    "/index/is_11_klass/0-546": ("Итоговое собеседование / 11 класс", "school", 2025, "2025"),
    "/index/janvar/0-498": ("Хроника школы № 33: январь 2024", "school", 2024, "2024"),
    "/index/fevral/0-499": ("Хроника школы № 33: февраль 2024", "school", 2024, "2024"),
    "/index/mart/0-500": ("Хроника школы № 33: март 2024", "school", 2024, "2024"),
    "/index/aprel/0-505": ("Хроника школы № 33: апрель 2024", "school", 2024, "2024"),
    "/index/sentjabr/0-513": ("Хроника школы № 33: сентябрь 2024", "school", 2024, "2024"),
    "/index/oktjabr/0-515": ("Хроника школы № 33: октябрь 2024", "school", 2024, "2024"),
    "/index/nojabr/0-516": ("Хроника школы № 33: ноябрь 2024", "school", 2024, "2024"),
    "/index/janvar/0-520": ("Хроника школы № 33: январь 2025", "school", 2025, "2025"),
    "/index/fevral/0-522": ("Хроника школы № 33: февраль 2025", "school", 2025, "2025"),
    "/index/mart/0-524": ("Хроника школы № 33: март 2025", "school", 2025, "2025"),
    "/index/dekabr/0-544": ("Хроника школы № 33: декабрь 2025", "school", 2025, "2025"),
    "/index/avgust/0-558": ("Хроника школы № 33: август 2026", "school", 2026, "2026"),
    "/index/infograficheskie_materialy/0-514": ("Инфографика и памятки (школа № 33)", "archive", 2024, "2024"),
    "/index/bezopasnost/0-243": ("Безопасность (памятки и схемы)", "archive", None, None),
    "/index/bezopasnost_rebenka_v_seti_internet/0-335": ("Безопасность в интернете (карточки)", "archive", None, None),
    "/index/antiterroristicheskaja_dejatelnost/0-296": ("Антитеррористическая безопасность (материалы)", "archive", None, None),
    "/index/meroprijatija_po_informacionnomu_protivodejstviju": ("Информационная безопасность (материалы)", "archive", None, None),
    "/index/pravila_bezopasnosti_na_zheleznodorozhnom_transporte/0-416": ("Правила безопасности на ж/д транспорте", "shops", None, None),
    "/index/roditeljam/0-199": ("Материалы и объявления для родителей", "archive", None, None),
    "/index/samoobsledovanie/0-325": ("Самообследование школы № 33 (документ)", "archive", None, None),
    "/index/povyshenie_nalogovoj_gramotnosti_shkolnikov/0-286": ("Налоговая грамотность школьников", "archive", None, None),
    "/index/perekhod_na_obnovlennye_fgos": ("Обновлённые ФГОС (материалы)", "archive", None, None),
    "/index/platnye_obrazovatelnye_uslugi/0-214": ("Документ: платные услуги", "archive", None, None),
    "/index/polozhenie_o_pravilakh_priema/0-419": ("Документ: правила приёма", "archive", None, None),
    "/index/polozhenie_o_raskhodovanii_dokhodov/0-387": ("Документ: расходование доходов", "archive", None, None),
    "/index/pravila_vnutrennego_rasporjadka_uchashhikhsja/0-401": ("Документ: правила распорядка", "archive", None, None),
    "/index/raspisanie_urokov/0-352": ("Расписание уроков СОШ № 33", "archive", None, None),
    "/index/rezhim_raboty_shkoly/0-235": ("Режим работы школы № 33", "archive", None, None),
    "/index/obratnaja_svjaz/0-483": ("Обратная связь школы № 33", "archive", None, None),
    "/index/administrator/0-67": ("Администратор сайта школы № 33", "archive", None, None),
    "/index/molnija/0-82": ("Школьная стенгазета «Молния»", "activities", None, None),
    "/index/0-306": ("Документ школы № 33 (раздел 0-306)", "archive", None, None),
    "/index/0-308": ("Документ школы № 33 (раздел 0-308)", "archive", None, None),
}

photos = json.loads(PHOTOS_FILE.read_text(encoding="utf-8"))
seq_by_slug = Counter()

for p in photos:
    sp = p.get("source_page") or ""
    matched = None
    for k, val in ZW_RULES.items():
        if k in sp:
            matched = (k, val)
            break
    if matched:
        k, (lbl, cat, yr, yr_lbl) = matched
        # Only overwrite generic/auto titles (preserve visually verified captions!)
        if not p.get("verified_caption"):
            t = p.get("title") or ""
            if "муниципальное бюджетное общеобразовательное" in t.lower() or "страница сайта школы" in t.lower() or "обращение" in t.lower() or len(t) < 6:
                seq_by_slug[k] += 1
                p["title"] = f"{lbl}, кадр {seq_by_slug[k]}"
            p["category"] = cat
            if yr is not None:
                p["year"] = yr
                p["year_label"] = yr_lbl
                if not p.get("date"):
                    p["date"] = yr_lbl
        # Fix 2015 mis-detection on 1_sentjabrja_2014_goda
        if "1_sentjabrja_2014_goda" in sp:
            p["year"] = 2014
            p["year_label"] = "2014"
        # Clean album label for 2024/2025/2026 chronicle pages
        if yr in (2024, 2025, 2026) and "zwonok.ucoz.ru" in p.get("source_site", "") and not p.get("verified_caption"):
            p["album"] = f"Школа № 33 ({yr})"
        elif "zwonok.ucoz.ru" in p.get("source_site", "") and not p.get("verified_caption") and cat == "subbotnik":
            p["album"] = "Субботники и благоустройство (СОШ № 33)"
        elif "zwonok.ucoz.ru" in p.get("source_site", "") and not p.get("verified_caption") and cat == "monument":
            p["album"] = "Школьный музей и память (СОШ № 33)"

    # Also clean hyphen/en-dash in title for hallmark hygiene
    p["title"] = re.sub(r'[—–]', ' ', p["title"]).strip()
    p["title"] = re.sub(r'\s+', ' ', p["title"])
    if p["year_label"] == "Год уточняется" and "2014" in (p.get("source_page","") + p.get("title","")):
        p["year"] = 2014
        p["year_label"] = "2014"

# Also fix any TG photo with 'коммунарск' / 'магазин' / 'дорог' / 'д/с' left in wrong bucket
for p in photos:
    if p.get("verified_caption"):
        continue
    t = (p.get("title") + " " + p.get("caption_note", "")).lower()
    if "vk-ds22" in p["file"]:
        p["category"] = "kindergarten"
    elif "сход граждан" in t or "отключен" in t or "водопровод" in t or "водовод" in t or "магазин" in t or "дорог" in t:
        p["category"] = "shops"

# Sort neatly
photos.sort(key=lambda r: (
    0 if r.get("verified_caption") else 1,
    -(r["year"] if isinstance(r.get("year"), int) else 0),
    r.get("id", ""),
))

PHOTOS_FILE.write_text(json.dumps(photos, ensure_ascii=False, indent=2), encoding="utf-8")

cats = Counter(p["category"] for p in photos)
yrs = Counter(p["year_label"] for p in photos)
print(f"ENRICHED {len(photos)} UNIQUE PHOTOS:")
for k, v in cats.most_common():
    print(f"  {k:14s}: {v}")
print("\nYears:")
for k, v in sorted(yrs.items(), key=lambda x: (x[0] == "Год уточняется", x[0] == "XX век", x[0]), reverse=True):
    print(f"  {k:16s}: {v}")
generic_left = sum(1 for p in photos if "муниципальное бюджетное" in p.get("title","").lower())
print(f"\nGeneric titles left: {generic_left}")
