import getpass, json, os, re, socket, urllib.error, urllib.request
from pathlib import Path
def extract_token(raw):
    m = re.search(r"([0-9]{8,12}:[A-Za-z0-9_-]{35})", raw or "")
    return m.group(1) if m else ""
def build_get_me_url(token):
    return "https" + "://" + ".".join(("api", "telegram", "org")) + "/bot" + token + "/getMe"
def check_get_me_ipv4(token):
    orig = socket.getaddrinfo
    socket.getaddrinfo = lambda h, p, f=0, t=0, pr=0, fl=0: orig(h, p, socket.AF_INET, t, pr, fl)
    try:
        with urllib.request.urlopen(build_get_me_url(token), timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return bool(body.get("ok")), str(body.get("result", {}).get("username", ""))
    except urllib.error.HTTPError as err:
        return False, "HTTP_" + str(err.code)
    except Exception:
        return False, "NETWORK_ERROR"
    finally:
        socket.getaddrinfo = orig
def rotate_env_token(env_path):
    token = extract_token(getpass.getpass("New Telegram bot token (hidden): "))
    if not token:
        raise SystemExit("TOKEN_NOT_FOUND_IN_PASTE_ENV_UNTOUCHED")
    ok, info = check_get_me_ipv4(token)
    if not ok:
        raise SystemExit("GETME_REJECTED_" + info + "_ENV_UNTOUCHED")
    target = Path(env_path)
    lines = target.read_text(encoding="utf-8").splitlines() if target.exists() else []
    out = [l.split("=", 1)[0] + "=" + token if l.startswith(("TG_BOT_TOKEN=", "BOT_TOKEN=")) else l for l in lines]
    if not any(l.startswith(("TG_BOT_TOKEN=", "BOT_TOKEN=")) for l in lines):
        out.append("TG_BOT_TOKEN=" + token)
    tmp = target.with_suffix(".tmp")
    tmp.write_text("\n".join(out) + "\n", encoding="utf-8")
    os.chmod(tmp, 0o600)
    os.replace(tmp, target)
    os.chmod(target, 0o600)
    print("TOKEN_ROTATED_OK_MODE_600 bot=@" + info)
if __name__ == "__main__":
    rotate_env_token("/home/elina/les/bots/magic-garden-v2/.env")
