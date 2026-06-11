import re
import sys
import urllib.parse

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

html_file = r"C:\Users\zhouyingchen\Downloads\世界杯赛程 - 搜索.html"
with open(html_file, encoding='utf-8') as f:
    html = f.read()

url_pattern = r'href="([^"]*sportsdetails[^"]*seasonyear=2026[^"]*)"'
urls = re.findall(url_pattern, html, re.I)
urls = [u for u in urls if 'q=世界杯赛程' not in u]

print("=== Extracting times with proper bsp_game_time selector ===")
print()

time_dist = {}
all_correct = []
all_wrong = []

for i, url in enumerate(urls):
    decoded = url.replace('&amp;', '&')

    q_match = re.search(r'q=([^&]+)', decoded)
    teams = urllib.parse.unquote(q_match.group(1)).replace('+', ' ') if q_match else "?"

    base_url = decoded.split('&')[0]
    link_idx = html.find(base_url)

    after = html[link_idx:link_idx + 800] if link_idx > 0 else ""

    # Find time from bsp_game_time element
    time_match = re.search(r'bsp_game_time[^"]*"[^>]*>(\d{1,2}:\d{2})', after)
    time_val = time_match.group(1).strip() if time_match else "?"

    time_dist[time_val] = time_dist.get(time_val, 0) + 1
    all_correct.append((i+1, teams, time_val))

print("=== Time distribution ===")
for t in sorted(time_dist.keys()):
    print(f"  {t}: {time_dist[t]} matches")

print("\n=== Matches with 10:00 time ===")
for num, teams, time in all_correct:
    if time == "10:00":
        print(f"  Match {num}: {teams} @ {time}")

print("\n=== Matches with 0:00 or 00:00 time ===")
for num, teams, time in all_correct:
    if time in ("0:00", "00:00"):
        print(f"  Match {num}: {teams} @ {time}")

print("\n=== First 15 matches for comparison ===")
for num, teams, time in all_correct[:15]:
    print(f"  Match {num:3d}: {teams:<35} @ {time}")
