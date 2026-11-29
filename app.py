from flask import Flask, request, redirect
from zoneinfo import ZoneInfo, available_timezones
from datetime import datetime, timezone
from urllib.parse import urlencode
from html import escape

app = Flask(__name__)
ALL_TIMEZONES = sorted(available_timezones())
DEFAULT_ZONES = [
    "Asia/Bangkok", "Asia/Tokyo", "Asia/Seoul", "Asia/Singapore",
    "Europe/London", "Europe/Paris", "Europe/Berlin", "Asia/Dubai",
    "America/New_York", "America/Los_Angeles", "Australia/Sydney",
    "Pacific/Auckland",
]


def get_utc_offset(zone):
    offset = zone.utcoffset(datetime.now(zone))
    if offset is None:
        return "UTC"
    total_minutes = int(offset.total_seconds() // 60)
    sign = "+" if total_minutes >= 0 else "-"
    hours, minutes = divmod(abs(total_minutes), 60)
    return f"UTC{sign}{hours:02d}:{minutes:02d}"


def make_clock(timezone_name):
    try:
        zone = ZoneInfo(timezone_name)
        now = datetime.now(timezone.utc).astimezone(zone)
        return {
            "name": timezone_name.split("/")[-1].replace("_", " "),
            "region": timezone_name,
            "time": now.strftime("%H:%M:%S"),
            "date": now.strftime("%A, %d %B %Y"),
            "offset": get_utc_offset(zone),
        }
    except Exception:
        return None


def make_remove_url(zones, remove_zone):
    remaining = [z for z in zones if z != remove_zone]
    if not remaining:
        return "/"
    return "/?" + urlencode([("zones", z) for z in remaining])


@app.route("/")
def home():
    selected_zones = request.args.getlist("zones")
    if not selected_zones:
        selected_zones = DEFAULT_ZONES[:]
    selected_zones = [z for z in selected_zones if z in ALL_TIMEZONES][:20]

    search = request.args.get("q", "").strip()
    if search:
        filtered_zones = [
            z for z in ALL_TIMEZONES
            if search.lower() in z.lower()
            or search.lower() in z.split("/")[-1].replace("_", " ").lower()
        ][:300]
    else:
        filtered_zones = ALL_TIMEZONES

    option_html = ""
    for zone_name in filtered_zones:
        label = zone_name.replace("_", " ")
        selected = "selected" if zone_name in selected_zones else ""
        option_html += (
            f'<option value="{escape(zone_name)}" {selected}>'
            f'{escape(label)}</option>'
        )

    cards_html = ""
    for zone_name in selected_zones:
        clock = make_clock(zone_name)
        if clock is None:
            continue
        remove_url = make_remove_url(selected_zones, zone_name)
        cards_html += f"""
        <div class="clock-card" data-timezone="{escape(clock["region"], quote=True)}">
            <div class="clock-top">
                <span class="region">{escape(clock["region"])}</span>
                <a class="remove" href="{escape(remove_url)}" title="ลบเมือง">×</a>
            </div>
            <div class="city">{escape(clock["name"])}</div>
            <div class="time">{clock["time"]}</div>
            <div class="date">{escape(clock["date"])}</div>
            <div class="offset">{escape(clock["offset"])}</div>
        </div>
        """

    hidden_zones = "".join(
        f'<input type="hidden" name="zones" value="{escape(z, quote=True)}">'
        for z in selected_zones
                )

    page = """
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>World Clock - Global Time</title>
    <style>
        * { box-sizing: border-box; }
        body {
            margin: 0; min-height: 100vh; background: #101827;
            color: white; font-family: Arial, sans-serif;
        }
        header {
            text-align: center; padding: 45px 20px 30px;
            background: #17243a; border-bottom: 1px solid #34445d;
        }
        header h1 { font-size: 38px; margin: 0 0 12px; letter-spacing: 2px; }
        header p { color: #aabbdd; margin: 8px 0; }
        .container { width: 92%; max-width: 1200px; margin: 35px auto; }
        .section-title { font-size: 23px; margin-bottom: 20px; }
        .search-box { background: #1b2a42; padding: 22px; border-radius: 14px; margin-bottom: 30px; }
        input, select {
            width: 100%; padding: 13px; margin: 8px 0;
            border: 1px solid #40536e; border-radius: 8px;
            background: #101827; color: white; font-size: 15px;
        }
        select { min-height: 48px; }
        button {
            width: 100%; padding: 14px; margin-top: 10px;
            border: none; border-radius: 8px; background: #3978d4;
            color: white; font-size: 16px; cursor: pointer;
        }
        button:hover { background: #5595f0; }
        .clock-grid {
            display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
        }
        .clock-card {
            background: #1b2a42; padding: 25px; border: 1px solid #344963;
            border-radius: 14px; transition: 0.2s;
        }
        .clock-card:hover { transform: translateY(-4px); border-color: #5797ec; }
        .clock-top { display: flex; justify-content: space-between; align-items: center; }
        .region { color: #8fa9ca; font-size: 13px; overflow-wrap: anywhere; }
        .remove { color: #ff7777; text-decoration: none; font-size: 25px; }
        .city { margin-top: 18px; font-size: 22px; font-weight: bold; }
        .time { margin: 15px 0; color: #71b6ff; font-size: 38px; font-weight: bold; font-variant-numeric: tabular-nums; }
        .date { color: #c1cee0; font-size: 14px; }
        .offset { display: inline-block; margin-top: 16px; padding: 6px 12px; background: #293e5c; color: #9ecbff; border-radius: 20px; font-size: 13px; }
        .count { color: #9eb0c8; margin-bottom: 20px; }
        footer { text-align: center; color: #8193aa; padding: 35px 15px; font-size: 13px; }
        @media(max-width: 500px) {
            header h1 { font-size: 28px; }
            .time { font-size: 32px; }
        }
    </style>
</head>
<body>
<header>
    <h1>WORLD CLOCK</h1>
    <p>Global Time Zone Explorer</p>
    <p>นาฬิกาแสดงเวลาจากเขตเวลาทั่วโลก</p>
</header>
<div class="container">
    <h2 class="section-title">เพิ่มเมืองและเขตเวลา</h2>
    <div class="search-box">
        <form method="GET" action="/">
            HIDDEN_ZONES
            <label>ค้นหาประเทศ เมือง หรือเขตเวลา</label>
            <input type="text" name="q" placeholder="ตัวอย่าง: Tokyo, London, America..." value="SEARCH_VALUE">
            <button type="submit">ค้นหาเขตเวลา</button>
        </form>
        <form method="GET" action="/">
            HIDDEN_ZONES
            <label>เลือกเขตเวลาจากทั่วโลก</label>
            <select name="add" required>
                <option value="">-- เลือกเขตเวลา --</option>
                TIMEZONE_OPTIONS
            </select>
            <button type="submit">เพิ่มนาฬิกา</button>
              </form>
    </div>
    <h2 class="section-title">เวลาทั่วโลก</h2>
    <div class="count">
        แสดงนาฬิกา CLOCK_COUNT เมือง (เลือกได้สูงสุด 20 เมืองพร้อมกัน)
    </div>
    <div class="clock-grid">CLOCK_CARDS</div>
</div>
<footer>
    WORLD CLOCK | POWERED by Python & Flask<br><br>
    เวลาอ้างอิงจากมาตรฐานข้อมูลเขตเวลา IANA
</footer>
<script>
function updateClocks() {
    document.querySelectorAll('.clock-card[data-timezone]').forEach(card => {
        const tz = card.dataset.timezone;
        const now = new Date();
        const timeEl = card.querySelector('.time');
        const dateEl = card.querySelector('.date');
        if (timeEl) {
            timeEl.textContent = new Intl.DateTimeFormat('en-GB', {
                hour: '2-digit', minute: '2-digit', second: '2-digit',
                hour12: false, timeZone: tz
            }).format(now);
        }
        if (dateEl) {
            dateEl.textContent = new Intl.DateTimeFormat('en-GB', {
                weekday: 'long', day: '2-digit', month: 'long', year: 'numeric',
                timeZone: tz
            }).format(now);
        }
    });
}
updateClocks();
setInterval(updateClocks, 1000);
</script>
</body>
</html>
"""

    page = page.replace("HIDDEN_ZONES", hidden_zones)
    page = page.replace("SEARCH_VALUE", escape(search, quote=True))
    page = page.replace("TIMEZONE_OPTIONS", option_html)
    page = page.replace("CLOCK_COUNT", str(len(selected_zones)))
    page = page.replace("CLOCK_CARDS", cards_html)

    add_zone = request.args.get("add")
    if add_zone and add_zone in ALL_TIMEZONES:
        if add_zone not in selected_zones and len(selected_zones) < 20:
            new_zones = selected_zones + [add_zone]
            return redirect("/?" + urlencode([("zones", z) for z in new_zones]))

    return page


if __name__ == "__main__":
    print("=========================================")
    print("       WORLD CLOCK WEBSITE")
    print("=========================================")
    print("เปิดเว็บไซต์ที่ http://127.0.0.1:5000")
    print("รองรับเขตเวลาทั่วโลกจากฐานข้อมูล IANA")
    print("=========================================")
    print(app.url_map)
    app.run(host="127.0.0.1", port=5000, debug=True)
