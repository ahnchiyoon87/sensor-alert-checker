import csv
from datetime import datetime, timedelta
from html import escape
from pathlib import Path

THRESHOLD = 58
BAR_BASE_TEMPERATURE = 45


def find_missing_times(records):
    """Return hourly timestamps missing between the first and last records."""
    times = sorted({datetime.strptime(record["시간"], "%H:%M") for record in records})
    missing_times = []

    for previous, current in zip(times, times[1:]):
        expected = previous + timedelta(hours=1)
        while expected < current:
            missing_times.append(expected.strftime("%H:%M"))
            expected += timedelta(hours=1)

    return missing_times


def create_report(records, output_path):
    """Create a self-contained HTML dashboard next to this script."""
    temperatures = [float(record["온도"]) for record in records]
    count = len(records)

    if count:
        average = sum(temperatures) / count
        highest_index = temperatures.index(max(temperatures))
        highest = temperatures[highest_index]
        highest_time = records[highest_index]["시간"]
        alert_count = sum(value > THRESHOLD for value in temperatures)
    else:
        average = highest = None
        highest_time = ""
        alert_count = 0

    chart_records = sorted(records, key=lambda item: item["시간"])
    missing_times = find_missing_times(records)
    missing_time_text = ", ".join(missing_times) if missing_times else "없음"
    chart_max = max([THRESHOLD, *temperatures], default=THRESHOLD)
    chart_max = max(chart_max, BAR_BASE_TEMPERATURE + 1)
    chart_max += 2
    scale = chart_max - BAR_BASE_TEMPERATURE
    threshold_position = (THRESHOLD - BAR_BASE_TEMPERATURE) / scale * 100

    rows = []
    for record in chart_records:
        value = float(record["온도"])
        width = max(0, (value - BAR_BASE_TEMPERATURE) / scale * 100)
        is_alert = value > THRESHOLD
        bar_class = "bar alert" if is_alert else "bar"
        rows.append(
            '<div class="chart-row">'
            f'<span class="chart-time">{escape(record["시간"])}</span>'
            '<div class="track">'
            f'<div class="{bar_class}" style="width:{width:.2f}%"></div>'
            '</div>'
            f'<span class="chart-value">{value:.1f}°C</span>'
            '</div>'
        )

    if rows:
        chart_html = (
            '<div class="chart" role="img" aria-label="시간 순서별 온도 막대 그래프">'
            + "".join(rows)
            + '</div>'
            '<div class="axis"><span>45°C</span>'
            f'<span class="threshold-label">기준값 {THRESHOLD}°C</span><span>{chart_max}°C</span></div>'
            '<p class="legend"><span class="legend-green"></span> 정상 '
            '<span class="legend-red"></span> 기준값 초과</p>'
        )
    else:
        chart_html = '<p class="empty">표시할 센서 기록이 없습니다.</p>'

    average_text = f"{average:.1f}°C" if average is not None else "기록 없음"
    highest_text = (
        f"{highest:.1f}°C"
        if highest is not None
        else "기록 없음"
    )
    highest_detail = escape(highest_time) if highest_time else "시간 정보 없음"

    table_rows = "".join(
        '<tr>'
        f'<td>{escape(record["시간"])}</td>'
        f'<td>{float(record["온도"]):.1f}°C</td>'
        f'<td><span class="status {"alert-text" if float(record["온도"]) > THRESHOLD else "normal-text"}">'
        f'{"경보" if float(record["온도"]) > THRESHOLD else "정상"}</span></td>'
        '</tr>'
        for record in chart_records
    )
    if not table_rows:
        table_rows = '<tr><td colspan="3" class="empty">기록이 없습니다.</td></tr>'

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>창원 1공장 온도 상황실</title>
<style>
:root {{ color-scheme: light; --green: #16834a; --green-light: #e9f6ee; --red: #dc4545; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; padding: 32px 18px 48px; background: #f4f7f5; color: #203128;
       font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
main {{ max-width: 1080px; margin: 0 auto; }}
header {{ margin-bottom: 26px; }}
h1 {{ margin: 0 0 8px; color: #12683b; font-size: clamp(1.6rem, 4vw, 2.2rem); }}
.subtitle {{ margin: 0; color: #66756c; }}
.cards {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 22px; }}
.card, section {{ background: white; border: 1px solid #e2ebe5; border-radius: 14px;
                  box-shadow: 0 3px 12px #183c2810; }}
.card {{ padding: 18px; min-width: 0; }}
.card-label {{ color: #68786e; font-size: .9rem; }}
.card-value {{ display: block; margin-top: 9px; color: #12683b; font-size: 1.55rem; font-weight: 750; overflow-wrap: anywhere; }}
.card-detail {{ display: block; margin-top: 5px; color: #78857d; font-size: .82rem; }}
.missing-times {{ margin: -6px 0 22px; padding: 13px 16px; border: 1px solid #e2ebe5; border-radius: 10px; background: white; color: #53645a; }}
section {{ padding: 22px; margin-top: 18px; }}
h2 {{ margin: 0 0 18px; font-size: 1.2rem; }}
.chart-row {{ display: grid; grid-template-columns: 64px minmax(0, 1fr) 66px; gap: 12px;
              align-items: center; margin: 13px 0; }}
.chart-time, .chart-value {{ color: #53645a; font-size: .9rem; font-variant-numeric: tabular-nums; }}
.chart-value {{ text-align: right; }}
.track {{ position: relative; height: 18px; overflow: visible; border-radius: 5px;
          background: #edf2ee; }}
.track::after {{ content: ""; position: absolute; z-index: 2; top: -5px; bottom: -5px;
                 left: {threshold_position:.2f}%; border-left: 2px dashed var(--red); }}
.bar {{ height: 100%; min-width: 2px; border-radius: 5px; background: var(--green); }}
.bar.alert {{ background: var(--red); }}
.axis {{ position: relative; display: flex; justify-content: space-between; margin: 8px 78px 0 76px;
         color: #78857d; font-size: .78rem; }}
.axis .threshold-label {{ position: absolute; left: {threshold_position:.2f}%;
                         transform: translateX(-50%); white-space: nowrap; }}
.legend {{ display: flex; align-items: center; gap: 7px; margin: 18px 0 0; color: #637168; font-size: .85rem; }}
.legend-green, .legend-red {{ width: 10px; height: 10px; border-radius: 3px; background: var(--green); }}
.legend-red {{ margin-left: 12px; background: var(--red); }}
.table-wrap {{ overflow-x: auto; }}
table {{ width: 100%; border-collapse: collapse; text-align: left; }}
th, td {{ padding: 12px 14px; border-bottom: 1px solid #edf1ee; }}
th {{ color: #52645a; background: #f5faf6; font-size: .88rem; }}
td {{ font-variant-numeric: tabular-nums; }}
.status {{ font-weight: 700; }}
.normal-text {{ color: var(--green); }}
.alert-text {{ color: var(--red); }}
.empty {{ padding: 20px; color: #78857d; text-align: center; }}
footer {{ margin-top: 22px; color: #89958d; text-align: center; font-size: .8rem; }}
@media (max-width: 760px) {{
  .cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  body {{ padding: 22px 12px 36px; }}
  section {{ padding: 16px 12px; }}
  .chart-row {{ grid-template-columns: 48px minmax(0, 1fr) 58px; gap: 7px; }}
  .axis {{ margin-left: 55px; margin-right: 65px; font-size: .7rem; }}
}}
</style>
</head>
<body>
<main>
<header>
  <h1>창원 1공장 온도 상황실</h1>
  <p class="subtitle">저장된 센서 기록을 한눈에 확인하는 온도 리포트</p>
</header>
<div class="cards">
  <div class="card"><span class="card-label">기록 수</span><strong class="card-value">{count}건</strong></div>
  <div class="card"><span class="card-label">평균 온도</span><strong class="card-value">{average_text}</strong></div>
  <div class="card"><span class="card-label">가장 높은 온도</span><strong class="card-value">{highest_text}</strong><span class="card-detail">{highest_detail}</span></div>
  <div class="card"><span class="card-label">경보 수</span><strong class="card-value">{alert_count}회</strong><span class="card-detail">{THRESHOLD}°C 초과</span></div>
</div>
<p class="missing-times">빠진 시간: {escape(missing_time_text)}</p>
<section>
  <h2>시간별 온도 그래프</h2>
  {chart_html}
</section>
<section>
  <h2>전체 센서 기록</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>시간</th><th>온도</th><th>상태</th></tr></thead>
      <tbody>{table_rows}</tbody>
    </table>
  </div>
</section>
<footer>온도 경보 기준: {THRESHOLD}°C 초과 · 창원 1공장 온도 상황실</footer>
</main>
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")


def main():
    base_dir = Path(__file__).resolve().parent
    csv_path = base_dir / "sensor_log.csv"
    report_path = base_dir / "report.html"

    with csv_path.open(newline="", encoding="utf-8") as file:
        records = list(csv.DictReader(file))

    temperatures = [float(record["온도"]) for record in records]
    record_count = len(records)

    print("창원 1공장 온도 상황실")

    if record_count:
        average_temperature = sum(temperatures) / record_count
        highest_index = temperatures.index(max(temperatures))
        highest_temperature = temperatures[highest_index]
        highest_time = records[highest_index]["시간"]
        exceeded_count = sum(temperature > THRESHOLD for temperature in temperatures)

        print(f"기록 수: {record_count}건")
        print(f"평균 온도: {average_temperature:.1f}도")
        print(f"가장 높은 온도: {highest_temperature:.1f}도 ({highest_time})")
        print(f"기준값({THRESHOLD}도) 초과 횟수: {exceeded_count}회")
        missing_times = find_missing_times(records)
        print(f"빠진 시간: {', '.join(missing_times) if missing_times else '없음'}")
    else:
        print("기록 수: 0건")
        print("평균 온도: 기록 없음")
        print("가장 높은 온도: 기록 없음")
        print(f"기준값({THRESHOLD}도) 초과 횟수: 0회")
        print("빠진 시간: 없음")

    print("시간 온도 막대:")
    for record in sorted(records, key=lambda item: item["시간"]):
        temperature = float(record["온도"])
        bar_length = max(0, int(temperature) - BAR_BASE_TEMPERATURE)
        alert_label = " 경보" if temperature > THRESHOLD else ""
        print(f'{record["시간"]} {temperature:.1f}도 {"■" * bar_length}{alert_label}')

    create_report(records, report_path)


if __name__ == "__main__":
    main()
