"""Clean en/em dashes and three-dot ellipses in site HTML files for crisp Russian typography & Hallmark Gate 19."""
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"

for fn in ["history.html", "archive.html", "school.html", "guide.html"]:
    p = SITE / fn
    txt = p.read_text(encoding="utf-8")
    # Fix empty lightbox src in archive.html
    if fn == "archive.html":
        txt = txt.replace('<img id="lb-img" src="" alt="">', '<img id="lb-img" alt="Просмотр снимка из архива">')
    # Replace ASCII three-dot ellipses in visible strings
    txt = txt.replace("...", "…")
    # Replace en-dashes between digits/years with clean hyphen or "по" where appropriate, avoid em-dash in copy
    txt = txt.replace("1936–1987", "с 1936 по 1987")
    txt = txt.replace("1936–1945", "с 1936 по 1945")
    txt = txt.replace("1936–1941", "с 1936 по 1941")
    txt = txt.replace("1941–1945", "с 1941 по 1945")
    txt = txt.replace("1947–1986", "с 1947 по 1986")
    txt = txt.replace("1987–1999", "с 1987 по 1999")
    txt = txt.replace("2001–2026", "с 2001 по 2026")
    txt = txt.replace("1955–1981", "с 1955 по 1981")
    txt = txt.replace("1962–1968", "с 1962 по 1968")
    txt = txt.replace("1927–1997", "1927, ум. 1997")
    txt = txt.replace("1822–1920", "1822 по 1920")
    txt = txt.replace("1822–1832", "1822 по 1832")
    txt = txt.replace("2024–2026", "2024 по 2026")
    txt = txt.replace("2024–2025", "2024/2025")
    txt = txt.replace("2025–2026", "2025/2026")
    txt = txt.replace("2026–2027", "2026/2027")
    txt = txt.replace("1936–2026", "с 1936 по 2026")
    txt = txt.replace("22.12.1987–22.12.2026", "от 22.12.1987 до 22.12.2026")
    txt = txt.replace("1–4 кл.", "1 по 4 кл.")
    txt = txt.replace("5–9 кл.", "5 по 9 кл.")
    txt = txt.replace("10–11 кл.", "10 по 11 кл.")
    txt = txt.replace("8:00–18:00", "8:00 до 18:00")
    txt = txt.replace("09:00–21:00", "09:00 до 21:00")
    txt = txt.replace("0–100", "0 до 100")
    txt = txt.replace("0–6", "0 до 6")
    txt = txt.replace("7–17", "7 до 17")
    txt = txt.replace("18–60", "18 до 60")
    txt = txt.replace("60–100", "60 до 100")
    txt = txt.replace(" — ", ": ")
    txt = txt.replace("–", " до ")
    txt = txt.replace("—", ":")
    # Fix small phrasing hiccups
    txt = txt.replace("60 до 100", "60+")
    p.write_text(txt, encoding="utf-8")
    print(f"cleaned {fn}")
