"""
Single-command updater for the Verkhnegrushevsky village portal.
Re-crawls public sources, downloads new unique photos, rebuilds JSON datasets,
and writes site/data/last_updated.json.

Usage:
  python scripts/update_all.py
"""
import datetime
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEPS = [
    ["crawl_all.py"],
    ["extract_content.py"],
    ["download_photos.py"],
    ["enrich_photos_and_news.py"],
    ["build_data.py"],
    ["crawl_vk_tg.py"],
    ["extract_vk_json.py"],
    ["harvest_social.py"],
    ["download_vk_widget_photos.py"],
    ["merge_social_data.py"],
    ["harvest_tg_kommunarskoe.py"],
    ["build_categorized_archive.py"],
    ["enrich_zwonok_titles_and_cats.py"],
    ["fix_11_titles.py"],
    ["purge_non_photos.py"],
    ["verify_assets.py"],
]


def main():
    log = []
    for args in STEPS:
        script = ROOT / "scripts" / args[0]
        print(f"==> Running {script.name} ...", flush=True)
        res = subprocess.run([sys.executable, str(script)], cwd=str(ROOT), capture_output=True, text=True)
        log.append({"script": script.name, "returncode": res.returncode})
        if res.returncode != 0:
            print(res.stdout[-800:])
            print(res.stderr[-800:])
            raise SystemExit(f"Step {script.name} failed with code {res.returncode}")
    # Write timestamp metadata
    data_dir = ROOT / "site" / "data"
    photos = json.loads((data_dir / "photos.json").read_text(encoding="utf-8"))
    news = json.loads((data_dir / "news.json").read_text(encoding="utf-8"))
    links = json.loads((data_dir / "school_links.json").read_text(encoding="utf-8"))
    meta = {
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "photos_count": len(photos),
        "news_count": len(news),
        "school_links_count": len(links),
        "steps": log,
    }
    (data_dir / "last_updated.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE:", json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
