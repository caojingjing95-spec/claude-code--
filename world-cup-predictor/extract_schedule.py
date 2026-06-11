import re
import sys
import json
import urllib.parse

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

html_file = r"C:\Users\zhouyingchen\Downloads\世界杯赛程 - 搜索.html"
with open(html_file, encoding='utf-8') as f:
    html = f.read()

# Venue mapping
venue_map = {
    '1004': 'MetLife Stadium, New York/New Jersey',
    '15672': 'BC Place, Vancouver',
    '16526': 'BMO Field, Toronto',
    '1833': 'Estadio Azteca, Mexico City',
    '1981': 'Hard Rock Stadium, Miami',
    '20343': 'AT&T Stadium, Dallas',
    '21306': 'Levi\'s Stadium, Santa Clara',
    '2291': 'Gillette Stadium, Foxborough',
    '2293': 'Nissan Stadium, Nashville',
    '2294': 'Lincoln Financial Field, Philadelphia',
    '2379': 'SoFi Stadium, Los Angeles',
    '2401': 'Arrowhead Stadium, Kansas City',
    '2402': 'Lumen Field, Seattle',
    '52183': 'Mercedes-Benz Stadium, Atlanta',
    '6650': 'NRG Stadium, Houston',
    '8189': 'Raymond James Stadium, Tampa',
}

# Find all match URLs
url_pattern = r'href="([^"]*sportsdetails[^"]*seasonyear=2026[^"]*)"'
urls = re.findall(url_pattern, html, re.I)
urls = [u for u in urls if 'q=世界杯赛程' not in u]

matches = []
for url in urls:
    decoded = url.replace('&amp;', '&')

    # Extract q parameter (team names)
    q_match = re.search(r'q=([^&]+)', decoded)
    q_text = ""
    if q_match:
        q_text = urllib.parse.unquote(q_match.group(1)).replace('+', ' ')

    # Skip non-match entries
    if '世界杯赛程' in q_text:
        continue

    # Extract venue ID
    venue_ids_match = re.findall(r'Venue_(\d+)', decoded)
    venue_id = venue_ids_match[0] if venue_ids_match else ""
    venue_name = venue_map.get(venue_id, "Unknown")

    # Check if match is completed
    is_complete = "iscelebratedgame=True" in decoded
    status = "completed" if is_complete else "upcoming"

    # Find position in HTML
    base_url = decoded.split('&')[0]
    link_idx = html.find(base_url)

    # Extract group, date, time from aria-label context
    group = ""
    date = ""
    time = ""

    if link_idx > 200:
        before = html[max(0, link_idx-500):link_idx]

        # Find time from aria-label (time is at the end: 详细信息, 组 A, 6月12日周五, 03:00")
        # Pattern: capture group letter + date + time all from same aria-label
        aria_match = re.search(r'aria-label="[^"]*详细信息[,，]\s*组\s*([A-Z]+)[^"]*(\d{1,2}月\d{1,2}日)[^"]*,\s*(\d{1,2}:\d{2})"', before, re.I)
        if aria_match:
            group = aria_match.group(1)
            date = aria_match.group(2)
            time = aria_match.group(3)

        # Fallback: if time not found in group+date pattern, try time-only aria-label
        if not time:
            aria_time = re.search(r'aria-label="[^"]*详细信息[,，]\s*([^"]*)\s*,\s*(\d{1,2}:\d{2})"', before, re.I)
            if aria_time:
                time = aria_time.group(2)
                # Try to extract date from the same aria-label
                date_only = re.search(r'(\d{1,2}月\d{1,2}日)', aria_time.group(1))
                if date_only:
                    date = date_only.group(1)
                group_only = re.search(r'组\s*([A-Z])', aria_time.group(1))
                if group_only:
                    group = group_only.group(1)

    match_data = {
        'id': len(matches) + 1,
        'teams': q_text,
        'venue': venue_name,
        'date': date,
        'time': time,
        'group': group,
        'status': status,
    }
    matches.append(match_data)

# Write to JSON
output_path = r"C:\Users\zhouyingchen\.claude\skills\world-cup-predictor\data\wc2026_schedule.json"
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(matches, f, ensure_ascii=False, indent=2)
print(f"Saved {len(matches)} matches to: {output_path}")

# Print summary
print(f"\n=== 2026 FIFA World Cup Schedule ===\n")
completed = sum(1 for m in matches if m['status'] == 'completed')
upcoming = sum(1 for m in matches if m['status'] == 'upcoming')
print(f"总计: {len(matches)} 场比赛 | 已结束: {completed} | 未开始: {upcoming}\n")

# Group by date
dates = sorted(set(m['date'] for m in matches if m['date']))
for date in dates:
    date_matches = [m for m in matches if m['date'] == date]
    print(f"--- {date} ({len(date_matches)} 场) ---")
    for m in date_matches:
        status = "[已结束]" if m['status'] == 'completed' else "[未开始]"
        group_str = f"组{m['group']}" if m['group'] else ""
        score_str = ""
        if m['status'] == 'completed':
            score_str = " (比分待补充)"
        print(f"  {m['time']} {group_str:>4} | {m['teams']:<35} {status}{score_str}")
    print()
