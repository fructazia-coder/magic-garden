(function () {
  var old = document.getElementById("mg-online-kp-bar");
  if (old) old.remove();

  var bar = document.createElement("aside");
  bar.id = "mg-online-kp-bar";
  bar.style.cssText = [
    "margin:32px auto 44px",
    "max-width:440px",
    "padding:24px 22px",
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
      ? "Актуально · проверено в " + hhmm + " (TTL 30 мин)"
      : "Старше 30 минут · проверено в " + hhmm;
  }

  function groupTitle(id) {
    if (id.indexOf("kp_") === 0) return "Курорт Красная Поляна";
    if (id.indexOf("rh_") === 0) return "Роза Хутор";
    if (id.indexOf("gp_") === 0) return "Газпром Поляна";
    return "Направления";
  }

  function statusColor(st, fresh) {
    if (!fresh) return "#6b6860";
    if (st === "закрыто") return "#9e2a2b";
    if (st === "открыто") return "#1c1b18";
    return "#6b6860";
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
      head = "Сочи и МЧС — предупреждение учтено";
      sub = "«" + esc(aq) + "»";
    }

    var zones = (snap && Array.isArray(snap.zones)) ? snap.zones : [];
    var groups = {};
    var order = [];
    zones.forEach(function (z) {
      var g = groupTitle(String(z.id || ""));
      if (!groups[g]) {
        groups[g] = [];
        order.push(g);
      }
      groups[g].push(z);
    });

    var rowsHtml = order.map(function (gName) {
      var items = groups[gName].map(function (z) {
        var hasQ = fresh && z.quote && String(z.quote).trim();
        var isSched = hasQ && (String(z.id).indexOf("rh_") === 0 || String(z.id).indexOf("gp_") === 0);
        var st = hasQ ? (isSched ? "по расписанию" : z.status) : "этого я не знаю";
        var qText = hasQ
          ? esc(z.quote)
          : "этого я не знаю — нужна дословная официальная строка.";
        return (
          '<div style="padding:10px 0;border-top:1px solid #e6e3da;">' +
            '<div style="display:flex;justify-content:space-between;gap:12px;align-items:baseline;">' +
              '<span style="font-weight:500;color:#1c1b18;">' + esc(z.label) + "</span>" +
              '<span style="font-size:12px;white-space:nowrap;color:' + statusColor(st, fresh) + ';">' +
                esc(st) +
              "</span>" +
            "</div>" +
            '<div style="margin-top:3px;font-size:12.5px;line-height:1.45;color:#6b6860;">' +
              qText +
            "</div>" +
          "</div>"
        );
      }).join("");

      return (
        '<div style="margin-top:18px;">' +
          '<div style="font-size:11px;letter-spacing:0.12em;text-transform:uppercase;color:#6b6860;margin-bottom:4px;">' +
            esc(gName) +
          "</div>" +
          items +
        "</div>"
      );
    }).join("");

    var rosaMeta = "";
    if (fresh && snap && (snap.rosa_avalanche || snap.rosa_weather)) {
      rosaMeta =
        '<div style="margin-top:10px;padding-top:10px;border-top:1px solid #dedbd2;font-size:12px;line-height:1.45;color:#6b6860;">' +
          "Роза Хутор: " +
          esc([snap.rosa_avalanche, snap.rosa_weather].filter(Boolean).join(" · ")) +
        "</div>";
    }

    bar.innerHTML =
      '<div style="font-size:11px;letter-spacing:0.12em;text-transform:uppercase;color:#6b6860;">' +
        esc(formatStamp(snap, fresh)) +
      "</div>" +
      '<div style="margin-top:8px;font-size:15px;font-weight:500;color:' + (isStop ? "#9e2a2b" : "#1c1b18") + ';">' +
        head +
      "</div>" +
      (sub ? '<div style="margin-top:4px;font-size:13px;color:#6b6860;">' + sub + "</div>" : "") +
      rosaMeta +
      rowsHtml;
  }

  fetch("./bundle_snapshot.json", { cache: "no-store" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (data) { if (data) draw(data); else draw({}); })
    .catch(function () { draw({}); });
})();
