"""Fast parallel Real-ESRGAN GPU upscaler (RTX 4060 via Vulkan -g 1) for low-res & archival photos."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_JSON = ROOT / "site" / "data" / "photos.json"
UP_DIR = ROOT / "site" / "assets" / "photos_upscaled"
UP_DIR.mkdir(parents=True, exist_ok=True)
EXE = ROOT / "tools" / "realesrgan" / "realesrgan-ncnn-vulkan.exe"

MAX_OUT_DIM = 1920
THRESHOLD_PX = 720  # Upscale all low-res ("шакальные") photos <= 720px + all 'archive' photos

def upscale_one(p):
    fp = ROOT / "site" / p["file"]
    if not fp.exists():
        return p, False, "missing"
    out_name = fp.stem + "_up.jpg"
    out_path = UP_DIR / out_name
    rel_up = f"assets/photos_upscaled/{out_name}"

    if out_path.exists() and out_path.stat().st_size > 15000:
        uw, uh = Image.open(out_path).size
        p["upscaled_file"] = rel_up
        p["upscaled_width"] = uw
        p["upscaled_height"] = uh
        return p, True, "cached"

    tmp_out = UP_DIR / (fp.stem + "_tmp.png")
    cmd = [
        str(EXE),
        "-i", str(fp),
        "-o", str(tmp_out),
        "-n", "realesrgan-x4plus",
        "-g", "1",
        "-t", "256",
        "-j", "2:2:2",
        "-f", "png",
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if r.returncode != 0 or not tmp_out.exists():
            return p, False, r.stderr.strip()[:100]
        im = Image.open(tmp_out).convert("RGB")
        if max(im.width, im.height) > MAX_OUT_DIM:
            im.thumbnail((MAX_OUT_DIM, MAX_OUT_DIM), Image.Resampling.LANCZOS)
        im.save(out_path, "JPEG", quality=92, optimize=True)
        tmp_out.unlink(missing_ok=True)
        uw, uh = im.size
        p["upscaled_file"] = rel_up
        p["upscaled_width"] = uw
        p["upscaled_height"] = uh
        return p, True, f"{p.get('width')}x{p.get('height')}->{uw}x{uh}"
    except Exception as e:
        tmp_out.unlink(missing_ok=True)
        return p, False, str(e)[:100]

def main():
    photos = json.loads(PHOTOS_JSON.read_text(encoding="utf-8"))
    # Clean any stale tmp files from earlier interrupted run
    for f in UP_DIR.glob("*_tmp.png"):
        f.unlink(missing_ok=True)

    # First link any already-upscaled files (even if > THRESHOLD_PX)
    linked = 0
    targets = []
    for p in photos:
        fp = ROOT / "site" / p["file"]
        if not fp.exists():
            continue
        w, h = p.get("width") or 0, p.get("height") or 0
        out_path = UP_DIR / (fp.stem + "_up.jpg")
        if out_path.exists() and out_path.stat().st_size > 15000:
            uw, uh = Image.open(out_path).size
            p["upscaled_file"] = f"assets/photos_upscaled/{out_path.name}"
            p["upscaled_width"] = uw
            p["upscaled_height"] = uh
            linked += 1
        elif max(w, h) <= THRESHOLD_PX or p.get("category") == "archive":
            targets.append(p)

    print(f"Already cached: {linked}. Remaining to upscale on RTX 4060 (2 workers): {len(targets)}", flush=True)
    ok = linked
    fail = 0
    done_new = 0
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(upscale_one, p) for p in targets]
        for fut in as_completed(futs):
            p, success, msg = fut.result()
            done_new += 1
            if success:
                ok += 1
            else:
                fail += 1
                print(f"FAIL {p['file']}: {msg}", flush=True)
            if done_new % 15 == 0 or done_new == len(targets):
                PHOTOS_JSON.write_text(json.dumps(photos, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"[{done_new:3d}/{len(targets)}] total_upscaled={ok} fail={fail} last={msg}", flush=True)

    PHOTOS_JSON.write_text(json.dumps(photos, ensure_ascii=False, indent=2), encoding="utf-8")
    total_mb = sum(f.stat().st_size for f in UP_DIR.glob("*.jpg")) / (1024 * 1024)
    print(f"UPSCALE DONE: total_upscaled={ok}, fail={fail}, dir_size={total_mb:.1f} MB")

if __name__ == "__main__":
    main()
