#!/usr/bin/env python3
"""
世界杯预测主菜单

用法：
    python scripts/menu.py
    python scripts/menu.py --option 1    # 赛程赛况
    python scripts/menu.py --option 2    # 比赛预测（进入子菜单）
    python scripts/menu.py --option 2 --sub 1  # 比赛预测 > 联网刷新后预测
    python scripts/menu.py --option 2 --sub 2    # 比赛预测 > 玄学模式预测
"""

import argparse
import sys
import os
import subprocess

# Fix Windows console encoding for emoji output
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SCRIPTS_DIR = os.path.dirname(__file__)
PROJECT_DIR = os.path.dirname(SCRIPTS_DIR)


def run_schedule():
    """运行赛程分析"""
    cmd = [sys.executable, os.path.join(SCRIPTS_DIR, "schedule_analysis.py")]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(cmd, cwd=PROJECT_DIR, env=env)
    return proc.returncode


def run_prediction(update: bool = False, mystic: bool = False):
    """运行预测（直接调用 report.py）"""
    cmd = [sys.executable, os.path.join(SCRIPTS_DIR, "report.py"), "--top", "10"]
    if update:
        cmd.append("--update")
    if mystic:
        cmd.extend(["--mystic", "aggressive"])
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(cmd, cwd=PROJECT_DIR, env=env)
    return proc.returncode


def show_main_menu():
    """显示主菜单"""
    print()
    print("╔══════════════════════════════════════════════════════╗")
    print("║          ⚽ 2026 美加墨世界杯                        ║")
    print("║          功能菜单                                     ║")
    print("╠══════════════════════════════════════════════════════╣")
    print("║                                                      ║")
    print("║   赛程赛况 — 查看 105 场完整赛程、分组及比赛时间       ║")
    print("║   比赛预测 — 冠军概率排名 + 玄学分析                    ║")
    print("║                                                      ║")
    print("╚══════════════════════════════════════════════════════╝")
    print()


def show_prediction_submenu():
    """显示比赛预测子菜单"""
    print()
    print("╔══════════════════════════════════════════════════════╗")
    print("║          🏆 比赛预测 — 请选择模式                     ║")
    print("╠══════════════════════════════════════════════════════╣")
    print("║                                                      ║")
    print("║   联网刷新数据后预测（获取最新 Elo + Wikipedia 大名单）║")
    print("║   玄学模式预测（激进哲学因子 + 彩票悖论）               ║")
    print("║                                                      ║")
    print("╚══════════════════════════════════════════════════════╝")
    print()


def main():
    parser = argparse.ArgumentParser(description="世界杯预测主菜单")
    parser.add_argument("--option", type=int, default=None, choices=[1, 2], help="主选项")
    parser.add_argument("--sub", type=int, default=None, choices=[1, 2], help="子选项（用于选项 2）")
    args = parser.parse_args()

    # CLI 直接指定选项 → 执行
    if args.option == 1:
        sys.exit(run_schedule())
    if args.option == 2:
        if args.sub == 1:
            sys.exit(run_prediction(update=True))
        if args.sub == 2:
            sys.exit(run_prediction(mystic=True))
        # 没有 sub → 显示子菜单
        show_prediction_submenu()
        return

    # 没有指定 option → 显示主菜单
    show_main_menu()


if __name__ == "__main__":
    main()
