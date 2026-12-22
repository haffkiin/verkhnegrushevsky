"""Find perceptual duplicates (same photo in different resolution/compression/crop) using dHash + RGB histogram."""
import json
import math
from collections import defaultdict
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_JSON = ROOT / "site" / "data" / "photos.json"

def dhash_16(im: Image.Image) -> int:
    # 17x16 grayscale -> 16*16 = 256-bit difference hash
    g = im.convert("L").resize((17, 16), Image.Resampling.LANCZOS)
    px = list(g.get_flattened_data()) if hasattr(g, "get_flattened_data") else list(g.getdata())
    bits = 0
    for y in range(16):
        row = y * 17
        for x in range(16):
            bits = (bits << 1) | (1 if px[row + x] > px[row + x + 1] else 0)
    return bits

def rgb_hist(im: Image.Image):
    h = im.convert("RGB").resize((64, 64)).histogram()
    # 3 channels * 256 -> downsample to 3 * 16 bins
    bins = []
    for c in range(3):
        base = c * 256
        for b in range(16):
            bins.append(sum(h[base + b*16 : base + (b+1)*16]))
    norm = math.sqrt(sum(v*v for v in bins)) or 1.0
    return [v / norm for v in bins]

def cos_sim(a, b):
    return sum(x*y for x, y in zip(a, b))

def main():
    photos = json.loads(PHOTOS_JSON.read_text(encoding="utf-8"))
    sigs = []
    for idx, p in enumerate(photos):
        fp = ROOT / "site" / p["file"]
        if not fp.exists():
            continue
        try:
            im = Image.open(fp)
            w, h = im.size
            dh = dhash_16(im)
            hist = rgb_hist(im)
            sigs.append((idx, p, w, h, fp.stat().st_size, dh, hist))
        except Exception as e:
            print("ERR", p["file"], e)

    n = len(sigs)
    # Union-Find for duplicate clusters
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    pairs = []
    for i in range(n):
        _, pi, wi, hi, _, dhi, histi = sigs[i]
        ri = wi / max(hi, 1)
        for j in range(i + 1, n):
            _, pj, wj, hj, _, dhj, histj = sigs[j]
            rj = wj / max(hj, 1)
            # Aspect ratio must be reasonably close (within 25%)
            if max(ri / rj, rj / ri) > 1.25:
                continue
            dist = (dhi ^ dhj).bit_count()
            if dist <= 26:
                sim = cos_sim(histi, histj)
                if dist <= 12 or (dist <= 26 and sim >= 0.96):
                    union(i, j)
                    pairs.append((dist, sim, pi["file"], wi, hi, pj["file"], wj, hj))

    clusters = defaultdict(list)
    for i in range(n):
        clusters[find(i)].append(sigs[i])

    dup_clusters = [c for c in clusters.values() if len(c) > 1]
    total_dups = sum(len(c) - 1 for c in dup_clusters)
    print(f"Scanned {n} photos -> found {len(dup_clusters)} duplicate clusters ({total_dups} lower-quality/redundant duplicates)")
    for c in sorted(dup_clusters, key=lambda x: -len(x))[:35]:
        c_sorted = sorted(c, key=lambda x: (x[2]*x[3], x[4]), reverse=True)
        best = c_sorted[0]
        others = [f"{o[1]['file']}({o[2]}x{o[3]})" for o in c_sorted[1:]]
        print(f"  KEEP {best[1]['file']} ({best[2]}x{best[3]}) <- MERGE {', '.join(others)}")

    # Also check how many low-res ("шакальных") photos exist (< 800px max dim)
    lowres = [s for s in sigs if max(s[2], s[3]) < 800]
    very_low = [s for s in sigs if max(s[2], s[3]) <= 500]
    print(f"\nResolution stats: total={n}, max_dim<800: {len(lowres)}, max_dim<=500: {len(very_low)}")

if __name__ == "__main__":
    main()
