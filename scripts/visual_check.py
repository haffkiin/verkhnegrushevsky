"""Render real screenshots + run automated interactive & layout checks via Playwright."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "scratch" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:4173"

report = {"pages": {}, "interactive": {}}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="ru-RU")
    page = ctx.new_page()

    # Check index.html at 1280x800 (fold), 1440x900 (full), and 375x812 (mobile)
    for w, h, name in [(1280, 800, "index_1280x800"), (1440, 900, "index_1440x900"), (375, 812, "index_375x812")]:
        page.set_viewport_size({"width": w, "height": h})
        errors = []
        page.on("pageerror", lambda e, arr=errors: arr.append(str(e)))
        page.on("console", lambda m, arr=errors: arr.append(m.text) if m.type == "error" else None)
        page.goto(f"{BASE}/index.html", wait_until="networkidle", timeout=20000)
        page.wait_for_timeout(450)
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
        broken_imgs = page.evaluate("[...document.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'))")
        svg_count = page.evaluate("document.querySelectorAll('#home-map svg path, #home-map svg polyline, #home-map svg polygon').length")
        page.screenshot(path=str(OUT / f"{name}.png"), full_page=(name == "index_1440x900"))
        report["pages"][name] = {"overflow": overflow, "broken_imgs": broken_imgs, "map_vectors": svg_count, "errors": [e for e in errors if "open-meteo" not in e.lower() and "fonts.g" not in e.lower()]}

    # Interactive test on index: yearline + street highlight
    page.set_viewport_size({"width": 1440, "height": 900})
    page.click('button[data-era="1987"]')
    report["interactive"]["yearline_1987"] = (page.text_content("#era-date") == "22.12.1987")
    street_opts = page.evaluate("document.querySelectorAll('#home-street-select option').length")
    page.select_option("#home-street-select", "Школьная улица")
    page.wait_for_timeout(200)
    hl_info = page.text_content("#home-map-info")
    report["interactive"]["street_options"] = street_opts
    report["interactive"]["street_highlight_shkolnaya"] = "Школьная улица" in (hl_info or "")

    # History page + people + calendar + tts
    page.goto(f"{BASE}/history.html", wait_until="networkidle", timeout=20000)
    page.wait_for_timeout(300)
    report["interactive"]["history_people_cards"] = page.evaluate("document.querySelectorAll('#people .ruled-item').length")
    report["interactive"]["history_calendar_rows"] = page.evaluate("document.querySelectorAll('#calendar .calendar-list li').length")
    report["interactive"]["history_has_tts"] = page.locator("#tts-btn").count() == 1
    report["interactive"]["history_has_ics"] = page.locator("#ics-btn").count() == 1
    page.screenshot(path=str(OUT / "history_1440.png"), full_page=False)
    page.locator("#people").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.screenshot(path=str(OUT / "history_people_1440.png"), full_page=False)
    page.click('button[data-era-filter="renaming"]')
    vis_chapters = page.evaluate("[...document.querySelectorAll('#chapters-list .chapter')].filter(c => !c.hidden).length")
    page.click('button[data-era-filter="all"]')
    page.wait_for_timeout(150)
    page.click("#chapters-list figure img >> nth=0")
    page.wait_for_timeout(200)
    h_lb_open = not page.get_attribute("#h-lightbox", "hidden")
    page.click("#h-lb-close")
    report["interactive"]["history_filter_renaming"] = vis_chapters
    report["interactive"]["history_lightbox_open"] = h_lb_open
    report["pages"]["history"] = {
        "overflow": page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"),
        "broken_imgs": page.evaluate("[...document.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'))"),
    }

    # Archive page + 9 categories + year filter + sort + load more + compare slider + postcard canvas + lightbox
    page.goto(f"{BASE}/archive.html", wait_until="networkidle", timeout=20000)
    page.wait_for_timeout(700)
    count_txt = page.text_content("#photo-count")
    cat_chips = page.evaluate("document.querySelectorAll('[data-cat]').length")
    has_load_more = not page.get_attribute("#load-more", "hidden")
    page.screenshot(path=str(OUT / "archive_1440.png"), full_page=False)
    page.click('button[data-cat="kindergarten"]')
    page.wait_for_timeout(200)
    kg_txt = page.text_content("#photo-count")
    page.click('button[data-cat="subbotnik"]')
    page.wait_for_timeout(200)
    sub_txt = page.text_content("#photo-count")
    page.click('button[data-cat="all"]')
    page.select_option("#year-select", "2026")
    page.select_option("#sort-select", "year-asc")
    page.wait_for_timeout(200)
    y26_txt = page.text_content("#photo-count")
    page.select_option("#year-select", "all")
    page.select_option("#sort-select", "verified-new")
    page.wait_for_timeout(200)
    page.locator("#compare-park").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.eval_on_selector('input[data-compare="compare-park"]', "el => { el.value = 35; el.dispatchEvent(new Event('input')); }")
    split_val = page.evaluate("getComputedStyle(document.getElementById('compare-park')).getPropertyValue('--split').trim()")
    page.screenshot(path=str(OUT / "archive_compare_1440.png"), full_page=False)
    page.locator("#postcard-canvas").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    page.select_option("#pc-photo", "./assets/photos/tg-ksp-20231021-trees-1-18b8f6b2.jpg")
    page.wait_for_timeout(500)
    pc_png_ok = page.evaluate("document.getElementById('postcard-canvas').toDataURL('image/png').startsWith('data:image/png;base64,')")
    page.screenshot(path=str(OUT / "archive_postcard_1440.png"), full_page=False)

    page.evaluate("window.scrollTo(0, 0)")
    page.click(".photo-item__btn >> nth=0")
    page.wait_for_timeout(250)
    lb_open = not page.get_attribute("#lightbox", "hidden")
    page.click("#lb-fs")
    page.wait_for_timeout(150)
    lb_fs_active = page.evaluate("document.getElementById('lightbox').classList.contains('lightbox--fullscreen')")
    page.click("#lb-fs")
    page.click("#lb-close")
    report["interactive"]["archive_lightbox_fullscreen"] = lb_fs_active
    report["interactive"]["archive_count"] = count_txt
    report["interactive"]["archive_cat_chips"] = cat_chips
    report["interactive"]["archive_kindergarten"] = kg_txt
    report["interactive"]["archive_subbotnik"] = sub_txt
    report["interactive"]["archive_year_2026"] = y26_txt
    report["interactive"]["archive_has_load_more"] = has_load_more
    report["interactive"]["archive_compare_split"] = split_val
    report["interactive"]["archive_postcard_png_ok"] = pc_png_ok
    report["interactive"]["archive_lightbox_open"] = lb_open
    report["pages"]["archive"] = {
        "overflow": page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"),
        "broken_imgs": page.evaluate("[...document.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'))"),
    }

    # Videos page (videos.html)
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(f"{BASE}/videos.html", wait_until="networkidle", timeout=20000)
    page.wait_for_timeout(500)
    vid_count_txt = page.text_content("#vid-count")
    vid_cards = page.evaluate("document.querySelectorAll('.video-card').length")
    vid_all_src = page.evaluate("[...document.querySelectorAll('.video-card video')].every(v => v.getAttribute('src') && v.getAttribute('src').includes('assets/videos/'))")
    page.screenshot(path=str(OUT / "videos_1440.png"), full_page=False)
    page.click('button[data-kind="clip"]')
    page.wait_for_timeout(150)
    clip_cards = page.evaluate("document.querySelectorAll('.video-card').length")
    page.click('button[data-kind="all"]')
    page.wait_for_timeout(150)
    report["interactive"]["videos_count"] = vid_count_txt
    report["interactive"]["videos_cards"] = vid_cards
    report["interactive"]["videos_all_local_src"] = vid_all_src
    report["interactive"]["videos_clip_cards"] = clip_cards
    report["pages"]["videos"] = {
        "overflow": page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"),
    }

    # Check 6-link navbar wrap on 1280x800
    page.set_viewport_size({"width": 1280, "height": 800})
    page.goto(f"{BASE}/index.html", wait_until="networkidle", timeout=20000)
    page.wait_for_timeout(200)
    nav_wrap = page.evaluate("(() => { const items = [...document.querySelectorAll('.nav-links a')]; if (!items.length) return false; const ys = items.map(a => Math.round(a.getBoundingClientRect().top)); return Math.max(...ys) - Math.min(...ys) > 8; })()")
    report["interactive"]["nav_6_links_wraps_1280"] = nav_wrap

    # School page
    page.goto(f"{BASE}/school.html", wait_until="networkidle", timeout=20000)
    page.wait_for_timeout(400)
    link_count = page.text_content("#link-count")
    page.fill("#link-search", "питание")
    page.wait_for_timeout(150)
    filtered_links = page.text_content("#link-count")
    report["interactive"]["school_links_all"] = link_count
    report["interactive"]["school_links_search_pitanie"] = filtered_links
    report["pages"]["school"] = {"overflow": page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")}

    # Guide page + street highlight + quiz + memory notebook
    page.goto(f"{BASE}/guide.html?age=60-100", wait_until="networkidle", timeout=20000)
    page.wait_for_timeout(500)
    age_heading = page.text_content("#age-panel h3")
    page.click(".quiz-option >> nth=1")
    score_after = page.text_content("#quiz-score")
    page.fill("#mem-author", "Тест")
    page.fill("#mem-text", "Проверка локального сохранения.")
    page.click('#memory-form button[type="submit"]')
    mem_msg = page.text_content("#mem-help")
    page.screenshot(path=str(OUT / "guide_1440.png"), full_page=False)
    report["interactive"]["guide_age_60"] = age_heading
    report["interactive"]["guide_quiz_score"] = score_after
    report["interactive"]["guide_mem_honest"] = "не отправлялись" in (mem_msg or "")
    report["interactive"]["guide_street_options"] = page.evaluate("document.querySelectorAll('#guide-street-select option').length")
    report["pages"]["guide"] = {"overflow": page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")}

    browser.close()

print(json.dumps(report, ensure_ascii=False, indent=2))
