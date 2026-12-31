from pathlib import Path
import smart_upsell_engine as eng
ADDRESS = "Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58"
CASES = (
    ("10:00 MSK · У калитки и входа · Новичок", 10, "gate", "ski", "beginner", False),
    ("17:00 MSK · После бани и купели · Фрирайд", 17, "spa", "ski", "freeride", False),
    ("21:00 MSK · Вечером в лыжной комнате · Уверенный", 21, "skiservice", "snowboard", "confident", False),
    ("После нажатия «Достаточно»", 17, "spa", "ski", "freeride", True),
)
def render_demo(out_path):
    cards = []
    for label, hr, tag, gear, lvl, quiet in CASES:
        rec = eng.recommend_upsell(hr, tag, gear, lvl, free_ok=quiet)
        if rec["quiet"]:
            body = '<p class="quiet">Коммерческий блок и кнопка ритуала скрыты. Гость спокойно остаётся на выбранном секторе.</p>'
        else:
            body = f'<div class="pin">{rec["pinned"]["title"]}</div><div class="offer">{rec["title"]}</div><p class="why">Почему сейчас: {rec["reason"]}</p>'
        cards.append(f'<article class="card"><h2>{label}</h2>{body}</article>')
    css = "body{margin:0;padding:28px;font-family:Georgia,serif;background:#f7f5f0;color:#1c241e;}h1{margin:0 0 8px;font-size:23px;font-weight:700;}.sub{font-family:sans-serif;font-size:13px;color:#4a5a4e;margin:0 0 20px;line-height:1.45;}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;}.card{background:#fbfaf6;border:1.5px solid #2f4034;padding:18px;}.card h2{font-size:15px;margin:0 0 12px;color:#2f4034;line-height:1.35;}.pin{font-family:sans-serif;font-size:13px;font-weight:700;padding:9px 10px;background:#eceae1;margin-bottom:10px;}.offer{font-family:sans-serif;font-size:14px;font-weight:700;color:#1c241e;margin-bottom:7px;}.why,.quiet{font-family:sans-serif;font-size:12.5px;line-height:1.45;margin:0;color:#3f4e43;}"
    html = f'<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Magic Garden — подбор допуслуг по ритму дня</title><style>{css}</style></head><body><h1>Magic Garden — тёплый ритм дня на горе</h1><p class="sub">{ADDRESS} · Порядок подсказок обновляется мягко после 30 обезличенных откликов гостей без сбора личных данных.</p><div class="grid">' + "".join(cards) + "</div></body></html>"
    Path(out_path).write_text(html, encoding="utf-8")
if __name__ == "__main__":
    render_demo("/home/elina/obsidian-discuss/MagicGarden_IP/publish_clean/NATALIA_SMART_UPSELL_DEMO.html")
