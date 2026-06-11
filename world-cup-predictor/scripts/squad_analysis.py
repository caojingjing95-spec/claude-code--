#!/usr/bin/env python3
"""
阵容分析 — 查看各队球员名单、位置分布、年龄结构

用法：
    python scripts/squad_analysis.py                     # 全部48队概览
    python scripts/squad_analysis.py --team Japan        # 单队详情
    python scripts/squad_analysis.py --compare Japan Brazil  # 两队对比
"""

import argparse
import sys
import os
import json

SCRIPTS_DIR = os.path.dirname(__file__)
PROJECT_DIR = os.path.dirname(SCRIPTS_DIR)

# Fix Windows console encoding — only re-wrap if stdout is a TTY or buffer is open
def _ensure_stdout():
    if hasattr(sys.stdout, 'closed') and sys.stdout.closed:
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_ensure_stdout()

SCRIPTS_DIR = os.path.dirname(__file__)
PROJECT_DIR = os.path.dirname(SCRIPTS_DIR)
sys.path.insert(0, PROJECT_DIR)

from scripts.report import load_wikipedia_squads, find_wiki_team, create_squad_from_wikipedia
from scripts.elo_scraper import load_elo_cache
from scripts.report import QUALIFIED_TEAMS, HOST_COUNTRY, DEFENDING_CHAMPION


def load_data():
    """加载所有数据"""
    wiki_squads_data = load_wikipedia_squads()
    wiki_teams = wiki_squads_data.get("teams", {})
    cache_path = os.path.join(os.path.dirname(__file__), "..", "data", "elo_cache_2026.json")
    elos = load_elo_cache(cache_path) or {}
    return wiki_teams, elos


def get_squad_for_team(country: str, wiki_teams: dict, elos: dict):
    """获取单支球队的 Squad 对象"""
    elo = elos.get(country, 1650.0)
    wiki_name = find_wiki_team(country, wiki_teams)
    if wiki_name:
        return create_squad_from_wikipedia(country, wiki_teams[wiki_name], elo)
    return None


def position_name(pos: str) -> str:
    names = {"GK": "门将(GK)", "DF": "后卫(DF)", "MF": "中场(MF)", "FW": "前锋(FW)"}
    return names.get(pos, pos)


def format_player(p) -> str:
    caps = getattr(p, "national_caps", 0)
    goals = getattr(p, "national_goals", 0)
    age = getattr(p, "age", "?")
    club = getattr(p, "club", "?")
    return f"  #{getattr(p, 'number', '?'):>2} {p.name:<20} {position_name(p.position):>8} {age:>2}岁 {caps:>4}场 {goals:>2}球 [{club}]"


def print_overview(wiki_teams: dict, elos: dict):
    """打印 48 队概览表"""
    region_map = {
        "南美": ["Argentina", "Brazil", "Uruguay", "Colombia", "Ecuador", "Paraguay"],
        "欧洲": ["France", "Germany", "Spain", "England", "Portugal", "Netherlands",
                 "Italy", "Belgium", "Croatia", "Switzerland", "Austria", "Poland",
                 "Turkey", "Serbia", "Sweden"],
        "非洲": ["Morocco", "Senegal", "Algeria", "Nigeria", "Egypt", "Cameroon",
                 "Ghana", "Ivory Coast", "Tunisia", "Cape Verde"],
        "亚洲": ["Japan", "South Korea", "Iran", "Qatar", "Saudi Arabia", "Australia",
                 "Uzbekistan", "Jordan"],
        "中北美": ["USA", "Mexico", "Canada", "Panama", "Costa Rica", "Honduras",
                  "Jamaica", "Haiti"],
        "大洋洲": ["New Zealand"],
    }

    total_with_data = 0
    total_teams = len(QUALIFIED_TEAMS)

    print(f"\n{'=' * 75}")
    print(f"  2026 世界杯 48 队阵容数据覆盖概览  |  ✅=有数据  ⬜=未公布")
    print(f"{'=' * 75}")

    for region, teams in region_map.items():
        print(f"\n  【{region}】")
        for team in teams:
            elo = elos.get(team, 0)
            wiki_name = find_wiki_team(team, wiki_teams)
            if wiki_name and wiki_name in wiki_teams:
                count = len(wiki_teams[wiki_name].get("players", []))
                status = f"✅ {count}人"
                total_with_data += 1
            else:
                status = "⬜ 未公布"
            print(f"    {team:<18} Elo {elo:>5.0f}  {status}")

    print(f"\n{'─' * 75}")
    print(f"  统计: {total_with_data}/{total_teams} 队有数据  |  覆盖率: {total_with_data/total_teams*100:.0f}%")
    print(f"{'=' * 75}")


def print_squad_detail(country: str, wiki_teams: dict, elos: dict):
    """打印单队阵容详情"""
    squad = get_squad_for_team(country, wiki_teams, elos)
    if not squad:
        print(f"  ⚠️ 暂无 {country} 的阵容数据")
        return

    players = squad.players
    if not players:
        print(f"  ⚠️ {country} 暂无球员数据")
        return

    # 统计
    pos_count = {"GK": 0, "DF": 0, "MF": 0, "FW": 0}
    ages = []
    total_caps = 0
    total_goals = 0
    for p in players:
        pos_count[p.position] = pos_count.get(p.position, 0) + 1
        if hasattr(p, "age"):
            ages.append(p.age)
        if hasattr(p, "national_caps"):
            total_caps += p.national_caps
        if hasattr(p, "national_goals"):
            total_goals += p.national_goals

    avg_age = sum(ages) / len(ages) if ages else 0
    elo = elos.get(country, 0)

    is_host = country == HOST_COUNTRY
    is_def = country == DEFENDING_CHAMPION
    host_str = " 🏠 东道主" if is_host else ""
    champ_str = " 👑 卫冕冠军" if is_def else ""

    print(f"\n{'=' * 75}")
    print(f"  {country}{host_str}{champ_str} 阵容分析  |  Elo {elo:.0f}")
    print(f"{'=' * 75}")
    print(f"  人数: {len(players):>3}  |  平均年龄: {avg_age:.1f}岁  |  总出场: {total_caps:>4}  |  总进球: {total_goals:>4}")
    print(f"  位置: GK {pos_count.get('GK', 0)}  DF {pos_count.get('DF', 0)}  MF {pos_count.get('MF', 0)}  FW {pos_count.get('FW', 0)}")
    print(f"{'─' * 75}")

    # 按位置分组
    by_pos = {"GK": [], "DF": [], "MF": [], "FW": []}
    for p in players:
        by_pos.setdefault(p.position, []).append(p)

    for pos_key in ["GK", "DF", "MF", "FW"]:
        pos_players = by_pos[pos_key]
        if not pos_players:
            continue
        print(f"\n  【{position_name(pos_key)}】")
        # 按出场数排序
        pos_players.sort(key=lambda p: getattr(p, "national_caps", 0), reverse=True)
        for p in pos_players:
            print(format_player(p))

    print(f"\n{'=' * 75}")


def print_comparison(team_a: str, team_b: str, wiki_teams: dict, elos: dict):
    """两队对比"""
    squad_a = get_squad_for_team(team_a, wiki_teams, elos)
    squad_b = get_squad_for_team(team_b, wiki_teams, elos)

    if not squad_a and not squad_b:
        print(f"  ⚠️ 两队均暂无数据")
        return
    if not squad_a:
        print(f"  ⚠️ 暂无 {team_a} 的阵容数据")
        return
    if not squad_b:
        print(f"  ⚠️ 暂无 {team_b} 的阵容数据")
        return

    def stats(squad):
        players = squad.players
        if not players:
            return None
        pos_count = {"GK": 0, "DF": 0, "MF": 0, "FW": 0}
        ages = []
        total_caps = 0
        total_goals = 0
        top_players = sorted(players, key=lambda p: getattr(p, "national_caps", 0), reverse=True)[:3]
        for p in players:
            pos_count[p.position] = pos_count.get(p.position, 0) + 1
            if hasattr(p, "age"):
                ages.append(p.age)
            if hasattr(p, "national_caps"):
                total_caps += p.national_caps
            if hasattr(p, "national_goals"):
                total_goals += p.national_goals
        avg_age = sum(ages) / len(ages) if ages else 0
        top_names = "、".join(p.name for p in top_players)
        return {
            "players": len(players),
            "avg_age": avg_age,
            "total_caps": total_caps,
            "total_goals": total_goals,
            "pos": pos_count,
            "top3": top_names,
        }

    sa = stats(squad_a)
    sb = stats(squad_b)
    elo_a = elos.get(team_a, 0)
    elo_b = elos.get(team_b, 0)

    print(f"\n{'=' * 75}")
    print(f"  ⚔️ 阵容对比: {team_a} vs {team_b}")
    print(f"  Elo: {elo_a:.0f} vs {elo_b:.0f}")
    print(f"{'=' * 75}")

    labels = ["人数", "平均年龄", "总出场", "总进球", "门将", "后卫", "中场", "前锋"]
    vals_a = [sa["players"], f"{sa['avg_age']:.1f}", sa["total_caps"], sa["total_goals"],
              sa["pos"].get("GK", 0), sa["pos"].get("DF", 0), sa["pos"].get("MF", 0), sa["pos"].get("FW", 0)]
    vals_b = [sb["players"], f"{sb['avg_age']:.1f}", sb["total_caps"], sb["total_goals"],
              sb["pos"].get("GK", 0), sb["pos"].get("DF", 0), sb["pos"].get("MF", 0), sb["pos"].get("FW", 0)]

    print(f"\n  {'项目':<8} {team_a:<14} vs {team_b:<14}")
    print(f"  {'─' * 40}")
    for label, va, vb in zip(labels, vals_a, vals_b):
        marker = "▲" if va > vb else "▼" if va < vb else "="
        print(f"  {label:<8} {str(va):>6} {marker}       vs {str(vb):>6}")

    print(f"\n  核心球员:")
    print(f"    {team_a}: {sa['top3']}")
    print(f"    {team_b}: {sb['top3']}")
    print(f"{'=' * 75}")


def main():
    parser = argparse.ArgumentParser(description="阵容分析")
    parser.add_argument("--team", type=str, default=None, help="查看单队阵容详情")
    parser.add_argument("--compare", type=str, nargs=2, default=None, metavar=("TEAM_A", "TEAM_B"), help="两队阵容对比")
    parser.add_argument("--overview", action="store_true", help="显示 48 队概览（默认行为）")
    args = parser.parse_args()

    wiki_teams, elos = load_data()

    if args.team:
        print_squad_detail(args.team, wiki_teams, elos)
    elif args.compare:
        print_comparison(args.compare[0], args.compare[1], wiki_teams, elos)
    else:
        print_overview(wiki_teams, elos)


if __name__ == "__main__":
    main()
