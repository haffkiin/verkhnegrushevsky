import json
from pathlib import Path

conv_dir = Path(r"C:\Users\haffkin\.gemini\antigravity\brain\090d7363-c6a3-4d6d-aa44-b3f904826c09\.system_generated\logs")
sub_log = Path(r"C:\Users\haffkin\.gemini\antigravity\brain\ac68ee7e-efea-4842-8e28-ae101fe68307\.system_generated\logs\transcript_full.jsonl")
sub_log_compact = Path(r"C:\Users\haffkin\.gemini\antigravity\brain\ac68ee7e-efea-4842-8e28-ae101fe68307\.system_generated\logs\transcript.jsonl")
out_path = Path(r"c:\Users\haffkin\Documents\верхнегрушевский\research\vk_ssh33_b1_raw.txt")
out_path.parent.mkdir(parents=True, exist_ok=True)

found = []

# First inspect main transcript_full.jsonl for messages from ac68ee7e
main_full = conv_dir / "transcript_full.jsonl"
if main_full.exists():
    lines = main_full.read_text(encoding="utf-8", errors="replace").splitlines()
    for idx, line in enumerate(lines):
        if "ac68ee7e-efea-4842-8e28-ae101fe68307" in line and ("_2148" in line or "NEXT_STOP" in line or "Portion B1" in line):
            try:
                obj = json.loads(line)
                role = obj.get("role", obj.get("type", ""))
                text = json.dumps(obj, ensure_ascii=False)
                if "vk.ru/wall-211382737" in text or "userapi.com" in text or "vkuserphoto" in text:
                    found.append(("main", idx, len(text), obj))
            except Exception as e:
                print(f"main parse err line {idx}: {e}")

print(f"Main transcript matches: {len(found)}")
for src, idx, ln, obj in found[-5:]:
    print(f"  {src} line={idx} len={ln} keys={list(obj.keys())}")

# Also inspect subagent full log tail
sub_src = sub_log if sub_log.exists() else sub_log_compact
if sub_src.exists():
    slines = sub_src.read_text(encoding="utf-8", errors="replace").splitlines()
    print(f"Subagent log ({sub_src.name}) lines: {len(slines)}")
    for idx in range(max(0, len(slines) - 5), len(slines)):
        try:
            obj = json.loads(slines[idx])
            content = obj.get("content", "")
            cstr = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
            print(f"  sub line={idx} keys={list(obj.keys())} len={len(cstr)} head={cstr[:180].replace(chr(10),' ')}")
        except Exception as e:
            print(f"  sub parse err {idx}: {e}")

# Extract best text containing the Portion B1 result
best_text = ""
for src, idx, ln, obj in reversed(found):
    # Check common fields
    for key in ("content", "message", "text", "parts"):
        val = obj.get(key)
        if not val:
            continue
        s = val if isinstance(val, str) else json.dumps(val, ensure_ascii=False)
        if "userapi.com" in s or "vk.ru/wall-211382737" in s:
            if len(s) > len(best_text):
                best_text = s

if not best_text and sub_src.exists():
    slines = sub_src.read_text(encoding="utf-8", errors="replace").splitlines()
    for idx in range(len(slines) - 1, max(-1, len(slines) - 10), -1):
        try:
            obj = json.loads(slines[idx])
            for key in ("content", "message", "text", "response", "output"):
                val = obj.get(key)
                if not val:
                    continue
                s = val if isinstance(val, str) else json.dumps(val, ensure_ascii=False)
                if ("userapi.com" in s or "sun" in s or "NEXT_STOP" in s) and len(s) > len(best_text):
                    best_text = s
        except Exception:
            pass

out_path.write_text(best_text, encoding="utf-8")
print(f"Wrote {len(best_text)} chars to {out_path}")
lines_out = best_text.splitlines()
print(f"Line count: {len(lines_out)}")
print("--- FIRST 5 LINES ---")
for l in lines_out[:5]:
    print(l[:200])
print("--- LAST 15 LINES ---")
for l in lines_out[-15:]:
    print(l[:260])
