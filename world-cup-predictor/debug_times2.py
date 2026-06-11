import re

html_file = r"C:\Users\zhouyingchen\Downloads\世界杯赛程 - 搜索.html"
with open(html_file, encoding='utf-8') as f:
    html = f.read()

# Find the exact HTML structure around time elements
target = "查看 墨西哥 对阵 南非 的详细信息"
idx = html.find(target)

# Show the raw HTML bytes around this area
if idx > 0:
    # Show context before and after the target
    window = html[max(0, idx-500):idx+500]
    print("=== Raw HTML around 墨西哥 vs 南非 ===")
    # Find bsp_game_time in this window
    for m in re.finditer(r'bsp_game_time[^>]*"[^>]*>[^<]*', window):
        print(f"  {m.group()}")
    print()

    # Show the aria-label and what comes after
    aria_match = re.search(r'aria-label="[^"]*"', window)
    if aria_match:
        print(f"  aria-label: {aria_match.group()}")
        # Show what's after aria-label
        after_aria = html[aria_match.end():idx+200]
        print(f"  After aria-label (up to target): {after_aria[:300]}")
        print()

# Let's look at the full HTML segment around ALL match time elements
print("\n=== All time element patterns ===")
time_pattern = r'bsp_game_time[^>]*>[^<]*'
time_matches = re.findall(time_pattern, html)
print(f"Found {len(time_matches)} bsp_game_time elements")
for t in time_matches[:30]:
    print(f"  {t}")

print("\n=== Specifically looking for time values (03:00, 10:00 etc) ===")
# The time value appears inside bsp_game_time bsp_no_video">XX:XX"
for t in re.findall(r'bsp_game_time[^"]*"[^>]*>.*?(?:<|$)', html, re.DOTALL)[:30]:
    clean = t.replace('\n', ' ').replace('  ', ' ')[:100]
    print(f"  {clean}")

print("\n=== Let me look at the actual structure ===")
# Find a match link and trace the structure
links = re.findall(r'aria-label="([^"]*详细信息[^"]*组[^",]*,[^",]*,\s*\d{1,2}月[^"]*)"', html)
print(f"Found {len(links)} match links")
if links:
    print(f"First: {links[0][:100]}")
    # Now find what comes AFTER this aria-label
    idx1 = html.find(links[0])
    after = html[idx1+20:idx1+400]
    print(f"\nAfter first aria-label ({len(after)} chars):")
    print(repr(after[:300]))
