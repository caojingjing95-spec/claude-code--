#!/usr/bin/env python3
"""
世界杯赛程查看器

用法：
    python scripts/schedule_analysis.py              # 全部赛程总览
    python scripts/schedule_analysis.py --group A    # 查看 A 组比赛
    python scripts/schedule_analysis.py --team 巴西   # 查看巴西队所有比赛
    python scripts/schedule_analysis.py --upcoming    # 仅未开始比赛
    python scripts/schedule_analysis.py --completed   # 仅已结束比赛
"""

import argparse
import json
import os
import re
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SCRIPTS_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(SCRIPTS_DIR, '..', 'data')
SCHEDULE_FILE = os.path.join(DATA_DIR, 'wc2026_schedule.json')

# Stadium short names
VENUE_SHORT = {
    'MetLife Stadium, New York/New Jersey': '大都会人寿球场 (纽约)',
    'BC Place, Vancouver': 'BC球场 (温哥华)',
    'BMO Field, Toronto': 'BMO球场 (多伦多)',
    'Estadio Azteca, Mexico City': '阿兹特克球场 (墨西哥城)',
    'Hard Rock Stadium, Miami': '硬石球场 (迈阿密)',
    'AT&T Stadium, Dallas': 'AT&T球场 (达拉斯)',
    'Levi\'s Stadium, Santa Clara': '李维斯球场 (圣克拉拉)',
    'Gillette Stadium, Foxborough': '吉列球场 (福克斯巴勒)',
    'Nissan Stadium, Nashville': '日产球场 (纳什维尔)',
    'Lincoln Financial Field, Philadelphia': '林肯金融球场 (费城)',
    'SoFi Stadium, Los Angeles': 'SoFi球场 (洛杉矶)',
    'Arrowhead Stadium, Kansas City': '箭头球场 (堪萨斯城)',
    'Lumen Field, Seattle': '流明球场 (西雅图)',
    'Mercedes-Benz Stadium, Atlanta': '奔驰球场 (亚特兰大)',
    'NRG Stadium, Houston': 'NRG球场 (休斯顿)',
    'Raymond James Stadium, Tampa': '雷蒙德·詹姆斯球场 (坦帕)',
}

# Phase ordering for sorting (must be strictly ascending)
PHASE_ORDER = {
    '小组赛': 0, '64 强': 1, '16 强': 2,
    '八强战': 3, '半决赛': 4, '季军战': 5, '决赛': 6,
}

def load_schedule():
    if not os.path.exists(SCHEDULE_FILE):
        print(f"错误: 未找到赛程数据: {SCHEDULE_FILE}")
        sys.exit(1)
    with open(SCHEDULE_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_phase(team_str):
    """判断比赛阶段"""
    if ' vs ' not in team_str:
        return '小组赛'
    teams = team_str.split(' vs ')
    phases = set()
    w_nums = []
    l_nums = []
    for t in teams:
        t = t.strip()
        if t == '世界杯赛程':
            continue
        if t.startswith('W') and len(t) > 1 and t[1:].isdigit():
            n = int(t[1:])
            w_nums.append(n)
        elif t.startswith('L') and len(t) > 1 and t[1:].isdigit():
            l_nums.append(int(t[1:]))
            phases.add('季军战')
        elif re.match(r'^\d+[A-L]$', t) or re.match(r'^3[ABCDEFGHJKLM]', t):
            phases.add('64 强')
        else:
            phases.add('小组赛')

    if not phases:
        phases.add('小组赛')

    # W-pairs indicate knockout matches
    if w_nums and len(w_nums) == 2:
        # Final: W101 vs W102 (semifinal winners face off)
        if w_nums[0] >= 101 and w_nums[1] >= 101:
            return '决赛'
        if w_nums[0] >= 97 and w_nums[1] >= 97:
            return '八强战'
        if w_nums[0] >= 89 and w_nums[1] >= 89:
            return '16 强'
        return '64 强'
    if w_nums:
        # W vs group-letter pattern (e.g., 1A vs 2B)
        return '64 强'

    # Determine from mixed phases
    priority = {'小组赛': -1, '64 强': 0, '16 强': 1, '八强战': 2, '半决赛': 3, '季军战': 4, '决赛': 5}
    return max(phases, key=lambda p: priority.get(p, 0))


def short_venue(venue):
    """转换为简写 venue 名称"""
    for k, v in VENUE_SHORT.items():
        if k in venue:
            return v
    return venue


def display_matches(matches, title):
    """格式化显示比赛"""
    if not matches:
        print("未找到匹配的比赛")
        return

    print()
    print(f"  {'=' * 58}")
    print(f"  {title}")
    print(f"  共 {len(matches)} 场")
    print(f"  {'=' * 58}")

    def sort_key(m):
        phase = get_phase(m['teams'])
        return (PHASE_ORDER.get(phase, 99), m.get('date', ''), m.get('time', ''))

    matches = sorted(matches, key=sort_key)

    current_phase = ""
    current_date = ""

    for i, m in enumerate(matches, 1):
        teams = m['teams']
        if teams in ('世界杯赛程', ''):
            continue

        phase = get_phase(teams)
        date = re.sub(r'<[^>]+>', '', m.get('date', '')).strip()
        time = m.get('time', 'TBD') or 'TBD'
        venue = short_venue(m.get('venue', ''))
        group = m.get('group', '')
        status = m['status']

        status_mark = "[已结束]" if status == 'completed' else "[未开始]"

        # Phase separator
        if phase != current_phase:
            current_phase = phase
            current_date = ""
            print(f"\n  {'─' * 46}")
            print(f"  >>> {phase} <<<")
            print(f"  {'─' * 46}")

        # Date separator
        if date != current_date and date:
            current_date = date
            print(f"\n  日 {date}")

        group_str = f"组{group} " if group else ""
        print(f"  {i:3d}. {time}  {group_str}{teams}")
        print(f"       🏟 {venue}    {status_mark}")

    print()


def filter_matches(matches, group=None, team=None, status=None):
    """按条件过滤"""
    result = matches
    if group:
        g = group.upper()
        result = [m for m in result if m.get('group', '').upper() == g]
    if team:
        result = [m for m in result if team.lower() in m['teams'].lower()]
    if status == 'upcoming':
        result = [m for m in result if m['status'] == 'upcoming']
    elif status == 'completed':
        result = [m for m in result if m['status'] == 'completed']
    return result


def main():
    parser = argparse.ArgumentParser(description="世界杯赛程查看器")
    parser.add_argument("--group", type=str, default=None, help="按组过滤 (A-L)")
    parser.add_argument("--team", type=str, default=None, help="按球队名称搜索")
    parser.add_argument("--upcoming", action="store_true", help="仅未开始比赛")
    parser.add_argument("--completed", action="store_true", help="仅已结束比赛")
    parser.add_argument("--group-stage", action="store_true", help="仅小组赛")
    args = parser.parse_args()

    status_filter = None
    if args.upcoming:
        status_filter = 'upcoming'
    if args.completed:
        status_filter = 'completed'

    matches = load_schedule()
    filtered = filter_matches(matches, group=args.group, team=args.team, status=status_filter)

    # Filter group stage only
    if args.group_stage:
        filtered = [m for m in filtered if get_phase(m['teams']) == '小组赛']

    # Title
    if args.group:
        title = f"2026 FIFA 世界杯赛程 - 第 {args.group.upper()} 组"
    elif args.team:
        title = f"2026 FIFA 世界杯赛程 - {args.team}"
    elif args.upcoming:
        title = "2026 FIFA 世界杯赛程 - 未开始"
    elif args.completed:
        title = "2026 FIFA 世界杯赛程 - 已结束"
    else:
        title = "2026 FIFA 世界杯赛程"

    display_matches(filtered, title)

    upcoming = sum(1 for m in filtered if m['status'] == 'upcoming')
    completed = sum(1 for m in filtered if m['status'] == 'completed')
    print(f"  统计: 未开始 {upcoming} 场 | 已结束 {completed} 场")
    print()


if __name__ == "__main__":
    main()
