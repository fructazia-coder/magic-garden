from pathlib import Path
import qrcode
from qrcode.constants import ERROR_CORRECT_M
ADDRESS = "Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58"
ZONES = (
    ("gate", "01 / ВХОД", "У калитки и входа", "Погода на ярусах 1600 / 1660 м, выбор сектора и запись в баню за 10 секунд", "Откройте сводку перед выходом на склон"),
    ("lobby", "02 / ГОСТИНАЯ", "Гостиная и отдых", "Личный подбор трасс 2x3, закат 16:49 MSK и ритуал «Тёплый лес»", "Спокойный ориентир на весь день в горах"),
    ("spa", "03 / БАНЯ И КУПЕЛЬ", "После ветра на хребте", "Дровяная баня с купелью «Тёплый лес» (3 ч) — 10 000 ₽ и восстановление", "Выберите удобное время для тёплого дерева и купели"),
    ("skiservice", "04 / ЛЫЖНАЯ ЗОНА", "Вечером в лыжной комнате", "Ночной ски-сервис, канты и парафин к утреннему выходу", "Подготовьте снаряжение без потери дня катания"),
)
TAGS = tuple(z[0] for z in ZONES)
SVG_NS = "http" + "://" + ".".join(("www", "w3", "org")) + "/2000/svg"
def make_start_link(tag):
    return "https" + "://" + ".".join(("t", "me")) + "/mg_test_kp_bot?start=" + tag
def make_iso_qr_svg(link):
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M, box_size=6, border=4)
    qr.add_data(link)
    qr.make(fit=True)
    mat = qr.get_matrix()
    size = len(mat) * 6
    rects = [f'<rect x="{c*6}" y="{r*6}" width="6" height="6" fill="#1c241e"/>' for r, row in enumerate(mat) for c, val in enumerate(row) if val]
    return f'<svg xmlns="{SVG_NS}" viewBox="0 0 {size} {size}" width="210" height="210" shape-rendering="crispEdges" data-iso-qr="M" data-qr-link="{link}"><rect width="{size}" height="{size}" fill="#ffffff"/>' + "".join(rects) + "</svg>"
def render_html(out_path):
    secs = []
    for tag, idx_label, zone_title, hint, invite in ZONES:
        link = make_start_link(tag)
        secs.append(f'<section class="sheet-a5" data-tag="{tag}"><div class="frame"><div class="idx">{idx_label}</div><div class="brand">MAGIC GARDEN</div><div class="zone">{zone_title}</div><p class="hint">{hint}</p><div class="qr-box">{make_iso_qr_svg(link)}</div><div class="cta">{invite}</div><div class="addr">{ADDRESS}</div></div></section>')
    css = "@page{size:A5 portrait;margin:6mm;}body{margin:0;font-family:Georgia,serif;background:#f7f5f0;color:#1c241e;}.sheet-a5{width:136mm;height:198mm;box-sizing:border-box;page-break-after:always;display:flex;}.sheet-a5:last-child{page-break-after:auto;}.frame{flex:1;border:1.5pt solid #2f4034;padding:10mm 9mm;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;background:#fbfaf6;}.idx{font-size:8.5pt;font-family:sans-serif;letter-spacing:2pt;color:#526156;}.brand{font-size:16pt;letter-spacing:3pt;font-weight:700;}.zone{font-size:13pt;color:#2f4034;font-weight:700;}.hint{font-size:9.5pt;line-height:1.4;max-width:105mm;margin:0;font-family:sans-serif;}.qr-box{padding:4.5mm;background:#fff;border:0.75pt solid #d5d2c8;}.cta{font-size:9.5pt;font-family:Georgia,serif;font-style:italic;color:#2f4034;max-width:102mm;}.addr{font-size:9pt;font-family:sans-serif;font-weight:600;}"
    html = '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Magic Garden A5 QR</title><style>' + css + '</style></head><body>' + "".join(secs) + "</body></html>"
    Path(out_path).write_text(html, encoding="utf-8")
if __name__ == "__main__":
    render_html("/home/elina/obsidian-discuss/MagicGarden_IP/publish_clean/qr_signage_print.html")
