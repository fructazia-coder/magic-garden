(function () {
  var bar = document.createElement("aside");
  bar.id = "mg-online-kp-bar";
  bar.style.cssText = [
    "margin:28px auto 36px",
    "max-width:420px",
    "padding:20px 22px",
    "background:#f6f5f1",
    "color:#1c1b18",
    "border-top:1px solid #dedbd2",
    "border-bottom:1px solid #dedbd2",
    "font:14px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif",
    "-webkit-font-smoothing:antialiased"
  ].join(";");
  bar.textContent = "Сводка проверяется…";
  document.body.appendChild(bar);

  function esc(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function isFresh(snap) {
    var ts = Date.parse(snap && snap.checked_at);
    var ttl = (snap && snap.ttl_minutes ? snap.ttl_minutes : 30) * 60000;
    var age = Date.now() - ts;
    return !Number.isNaN(ts) && age >= 0 && age <= ttl;
  }

  function formatStamp(snap, fresh) {
    var ts = Date.parse(snap && snap.checked_at);
    if (Number.isNaN(ts)) return "Сводка не подтверждена";
    var hhmm = new Date(ts).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" });
    return fresh
      ? "Актуально · проверено в " + hhmm
      : "Старше 30 минут · проверено в " + hhmm;
  }

  function draw(snap) {
    var fresh = isFresh(snap);
    var a = snap && snap.alerts ? snap.alerts : {};
    var aq = typeof a.quote === "string" ? a.quote.trim() : "";
    var isStop = fresh && a.status === "закрыто" && aq;
    var head = "Сочи и МЧС — этого я не знаю";
    var sub = "";

    if (isStop) {
      head = "Сочи и МЧС — выход закрыт";
      sub = "«" + esc(aq) + "»";
    } else if (fresh && a.status === "ok" && aq) {
      head = "Сочи и МЧС — сводка получена";
      sub = "«" + esc(aq) + "»";
    }

    var zones = (snap && Array.isArray(snap.zones)) ? snap.zones : [];
    var opts = zones.map(function (z) {
      var st = (fresh && z.quote) ? z.status : "этого я не знаю";
      return '<option value="' + esc(z.id) + '">' + esc(z.label) + " · " + esc(st) + "</option>";
    }).join("");

    bar.innerHTML =
      '<div style="font-size:11px;letter-spacing:0.12em;text-transform:uppercase;color:#6b6860;">' +
        esc(formatStamp(snap, fresh)) +
      "</div>" +
      '<div style="margin-top:8px;font-weight:500;color:' + (isStop ? "#9e2a2b" : "#1c1b18") + ';">' +
        head +
      "</div>" +
      (sub ? '<div style="margin-top:4px;font-size:13px;color:#6b6860;">' + sub + "</div>" : "") +
      (zones.length
        ? '<select id="mg-okp-sel" style="margin-top:14px;width:100%;padding:6px 0;border:0;border-bottom:1px solid #1c1b18;border-radius:0;background:transparent;color:#1c1b18;font:14px/1.4 inherit;outline:none;">' +
            opts +
          "</select>" +
          '<div id="mg-okp-q" style="margin-top:8px;font-size:13px;color:#6b6860;"></div>'
        : "");

    var sel = document.getElementById("mg-okp-sel");
    var qBox = document.getElementById("mg-okp-q");
    function sync() {
      if (!sel || !qBox) return;
      var z = zones.find(function (x) { return x.id === sel.value; });
      if (fresh && z && z.quote) {
        qBox.style.color = z.status === "закрыто" ? "#9e2a2b" : "#6b6860";
        qBox.textContent = "«" + z.quote + "»";
      } else {
        qBox.style.color = "#6b6860";
        qBox.textContent = "этого я не знаю — нужна дословная официальная строка.";
      }
    }
    if (sel) {
      sel.addEventListener("change", sync);
      sync();
    }
  }

  fetch("./bundle_snapshot.json", { cache: "no-store" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (data) { if (data) draw(data); else draw({}); })
    .catch(function () { draw({}); });
})();
