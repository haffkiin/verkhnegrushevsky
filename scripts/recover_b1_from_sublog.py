import json
import re
from pathlib import Path

sub_log = Path(r"C:\Users\haffkin\.gemini\antigravity\brain\ac68ee7e-efea-4842-8e28-ae101fe68307\.system_generated\logs\transcript_full.jsonl")
out_json = Path(r"c:\Users\haffkin\Documents\верхнегрушевский\research\vk_ssh33_b1_parsed.json")

lines = sub_log.read_text(encoding="utf-8", errors="replace").splitlines()
print(f"Total subagent log lines: {len(lines)}")

# Show recent tool_calls / send_message and script outputs
for i in range(max(0, len(lines) - 25), len(lines)):
    obj = json.loads(lines[i])
    t = obj.get("type", "")
    c = str(obj.get("content", ""))
    tcs = obj.get("tool_calls") or []
    tc_names = [tc.get("name") for tc in tcs]
    if "send_message" in tc_names or "vkuserphoto" in c or "userapi.com" in c or "NEXT_STOP" in c or len(c) > 3000:
        print(f"line={i} step={obj.get('step_index')} type={t} tcs={tc_names} content_len={len(c)} head={c[:180].replace(chr(10),' ')}")
    for tc in tcs:
        if tc.get("name") == "send_message":
            args = tc.get("args") or tc.get("arguments") or {}
            msg = str(args.get("Message", ""))
            print(f"  -> send_message len={len(msg)}")
            if len(msg) > 500:
                Path(r"c:\Users\haffkin\Documents\верхнегрушевский\research\vk_ssh33_b1_msg_full.txt").write_text(msg, encoding="utf-8")
                mlines = msg.splitlines()
                print(f"     lines={len(mlines)} first={mlines[0][:100]}")
                print(f"     last 5:")
                for ml in mlines[-5:]:
                    print("      ", ml[:180])

# Also parse ALL full JSON arrays from browser script outputs in steps 204..225
best_items = []
seen_urls = set()
for i in range(max(0, len(lines) - 25), len(lines)):
    obj = json.loads(lines[i])
    c = obj.get("content", "")
    if not isinstance(c, str):
        continue
    if "vkuserphoto" not in c and "userapi.com" not in c:
        continue
    # Try to find JSON block inside content
    m = re.search(r'(\[\s*\{.*\}\s*\])', c, re.S)
    if m:
        try:
            arr = json.loads(m.group(1))
            print(f"Parsed JSON array from line={i}: {len(arr)} items")
            if arr:
                print("  sample:", json.dumps(arr[0], ensure_ascii=False)[:260])
        except Exception as e:
            print(f"  JSON parse err line={i}: {e}")
    # Also save line 221 raw text so we can inspect exact schema
    if i == 221:
        Path(r"c:\Users\haffkin\Documents\верхнегрушевский\research\sub_line_221.txt").write_text(c, encoding="utf-8")
        print(f"Saved line 221 ({len(c)} chars) to research/sub_line_221.txt")
        # print sample lines around result
        idx = c.find("vkuserphoto")
        if idx == -1:
            idx = c.find("userapi")
        if idx != -1:
            print("  sample around first img url:", c[max(0, idx-200):idx+350].replace("\n", " "))
        print("  tail 600:", c[-600:].replace("\n", " "))
