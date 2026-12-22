import re
import struct
from pathlib import Path

def read_doc_strings(path: Path):
    data = path.read_bytes()
    # Try olefile first if installed
    try:
        import olefile
        ole = olefile.OleFileIO(str(path))
        if ole.exists("WordDocument"):
            wd = ole.openstream("WordDocument").read()
            # Simple text piece extraction from FIB? Actually fallback to UTF-16LE + cp1251 run extraction on WordDocument stream
            data = wd
    except Exception:
        pass
    # Also try Windows Word COM if needed, or extract Russian UTF-16LE runs
    u16_runs = re.findall(rb'(?:[\x20-\x7e\r\n\t]\x00|[\x00-\xff]\x04){8,}', data)
    decoded = []
    for r in u16_runs:
        try:
            s = r.decode("utf-16le", errors="ignore")
            s = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]+', ' ', s)
            s = re.sub(r'\s+', ' ', s).strip()
            if len(s) >= 8 and re.search(r'[А-Яа-яЁё]', s):
                decoded.append(s)
        except Exception:
            pass
    return "\n".join(decoded)

out_dir = Path("research/passports")
for name in ["passport_0.doc", "passport_1.doc"]:
    p = out_dir / name
    if not p.exists():
        continue
    # First try Word COM (most accurate for tables in .doc)
    txt = ""
    try:
        import subprocess
        ps = f"""
$ErrorActionPreference='Stop'
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$doc = $w.Documents.Open('{str(p.resolve())}', $false, $true)
$t = $doc.Content.Text
$doc.Close($false)
$w.Quit()
[IO.File]::WriteAllText('{str((out_dir / (p.stem + '.txt')).resolve())}', $t, [Text.Encoding]::UTF8)
Write-Output 'WORD_OK'
"""
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=30)
        if "WORD_OK" in res.stdout:
            txt = (out_dir / (p.stem + ".txt")).read_text(encoding="utf-8", errors="replace")
            print(f"{name}: extracted via Word COM ({len(txt)} chars)")
        else:
            raise RuntimeError(res.stderr[:200])
    except Exception as e:
        print(f"{name}: Word COM unavailable ({e}), falling back to UTF-16LE scan")
        txt = read_doc_strings(p)
        (out_dir / (p.stem + ".txt")).write_text(txt, encoding="utf-8")
        print(f"{name}: extracted via UTF-16LE ({len(txt)} chars)")

# Print key sections from passport_0.txt
p0 = (out_dir / "passport_0.txt").read_text(encoding="utf-8", errors="replace")
print("\n=== PASSPORT 2025 PREVIEW (first 3000 chars) ===")
print(p0[:3000].replace("\x07", " | "))
print("\n=== PASSPORT 2025 HITS FOR ВЕРХНЕГРУШ / ШКОЛ / ДЕТС / КЛУБ / ФАП / НАСЕЛ ===")
for kw in ["Верхнегруш", "33", "22", "Солнышко", "Школьная", "Гагарина", "Железнодорож", "Весовая", "Семейный", "часовн", "ФАП", "почт"]:
    for m in re.finditer(re.escape(kw), p0, re.I):
        snip = p0[max(0, m.start()-60): m.end()+140].replace("\r", " ").replace("\x07", " | ")
        print(f"  [{kw}] {snip}")
        if kw in ["33", "22", "Школьная"]:
            break
