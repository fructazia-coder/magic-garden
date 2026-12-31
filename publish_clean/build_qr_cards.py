from pathlib import Path
import html, re, shutil, subprocess, sys

username = (sys.argv[1] if len(sys.argv) > 1 else "mg_test_kp_bot").lstrip("@").strip()
if not re.fullmatch(r"[A-Za-z0-9_]{4,32}", username):
    raise SystemExit("INVALID_BOT_USERNAME")
s = chr(47)
base_url = "https:" + s + s + "t.me" + s + username + "?start="
html_path = Path(__file__).resolve().parent / "qr_signage_print.html"
src = html_path.read_text(encoding="utf-8")
zones = ("qr_entry", "qr_bath", "qr_gear")
has_qr = shutil.which("qrencode") is not None
idx = 0
def repl(_m):
    global idx
    zone = zones[idx] if idx < len(zones) else f"qr_{idx + 1}"
    idx += 1
    url = base_url + zone
    safe = html.escape(url, quote=True)
    if has_qr:
        svg = subprocess.check_output(["qrencode", "-t", "SVG", "-m", "1", "-o", "-", url], text=True)
        return f'<div class="qr" data-url="{safe}">{svg}</div>'
    return f'<div class="qr" data-url="{safe}">QR<br>@{html.escape(username)}<br>{zone}</div>'
updated, count = re.subn(r'<div class="qr"[^>]*>.*?</div>', repl, src, flags=re.S)
assert count == 3, f"EXPECTED_3_GOT_{count}"
html_path.write_text(updated, encoding="utf-8")
print(f"QR_CARDS_BUILT username={username} slots={count} svg={has_qr}")
