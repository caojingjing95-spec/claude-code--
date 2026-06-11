"""
数据获取脚本 — Elo评分

使用手动维护的2026世界杯参赛队Elo评分
基于FIFA排名、FiveThirtyEight SPI历史数据和球队实力评估
"""

import requests
from typing import Dict
import os
import json

# 手动维护的2026世界杯48支参赛队Elo评分
# 数据参考：FIFA排名、FiveThirtyEight SPI退役数据、球队综合实力
MANUAL_ELO_DATA = {
    # ==================== 南美（6队） ====================
    "Brazil": 1860.0,      # 世界排名第5-6级别
    "Argentina": 1870.0,   # 卫冕冠军，世界顶级
    "Uruguay": 1760.0,     # 传统强队
    "Colombia": 1750.0,
    "Ecuador": 1710.0,
    "Paraguay": 1660.0,

    # ==================== 欧洲（16队） ====================
    "France": 1875.0,      # 世界冠军，世界顶级
    "Germany": 1820.0,
    "Spain": 1815.0,
    "England": 1810.0,
    "Portugal": 1800.0,
    "Netherlands": 1780.0,
    "Italy": 1770.0,       # 通过附加赛晋级
    "Belgium": 1755.0,
    "Croatia": 1735.0,
    "Switzerland": 1720.0,
    "Austria": 1700.0,
    "Poland": 1690.0,      # 莱万多夫斯基领衔
    "Turkey": 1680.0,
    "Serbia": 1670.0,
    "Sweden": 1665.0,
    "Romania": 1640.0,     # 通过附加赛晋级

    # ==================== 非洲（10队） ====================
    "Morocco": 1690.0,     # 非洲最强，2022四强
    "Senegal": 1660.0,
    "Algeria": 1650.0,
    "Nigeria": 1640.0,
    "Egypt": 1630.0,
    "Cameroon": 1620.0,
    "Ghana": 1610.0,
    "Ivory Coast": 1605.0,
    "Tunisia": 1590.0,
    "Cape Verde": 1570.0,

    # ==================== 亚洲（8队） ====================
    "Japan": 1700.0,       # 亚洲最强，欧洲俱乐部球员众多
    "South Korea": 1670.0,
    "Iran": 1640.0,
    "Saudi Arabia": 1610.0,
    "Qatar": 1580.0,       # 2023亚洲杯冠军
    "Australia": 1615.0,   # 常归入亚洲区
    "Uzbekistan": 1575.0,
    "Jordan": 1565.0,

    # ==================== 中北美（8队） ====================
    "USA": 1710.0,         # 东道主之一，主场优势
    "Mexico": 1695.0,
    "Canada": 1660.0,      # 近5年上升最快球队之一
    "Panama": 1610.0,
    "Costa Rica": 1620.0,  # 传统中北美强队
    "Honduras": 1580.0,
    "Jamaica": 1560.0,
    "Haiti": 1530.0,

    # ==================== 大洋洲（1队） ====================
    "New Zealand": 1545.0,
}


def get_team_elo(country: str) -> float:
    """
    获取球队Elo评分
    """
    # 精确匹配
    if country in MANUAL_ELO_DATA:
        return MANUAL_ELO_DATA[country]

    # 模糊匹配（处理大小写和简称）
    for key, elo in MANUAL_ELO_DATA.items():
        if key.lower() in country.lower() or country.lower() in key.lower():
            return elo

    # 默认值
    return 1650.0


def get_all_team_elos(countries: list) -> Dict[str, float]:
    """
    获取多个球队的Elo评分
    """
    return {country: get_team_elo(country) for country in countries}


def save_elo_cache(elos: Dict[str, float], cache_path: str):
    """保存Elo数据到缓存"""
    os.makedirs(os.path.dirname(cache_path) if os.path.dirname(cache_path) else '.', exist_ok=True)
    with open(cache_path, 'w', encoding='utf-8') as f:
        json.dump(elos, f, indent=2, ensure_ascii=False)


def load_elo_cache(cache_path: str) -> Dict[str, float]:
    """从缓存加载Elo数据，不存在则返回空字典"""
    if os.path.exists(cache_path):
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


if __name__ == "__main__":
    # 测试
    teams = ["Brazil", "Argentina", "France", "England", "Spain", "Japan", "Mexico", "USA"]
    elos = get_all_team_elos(teams)
    for team, elo in elos.items():
        print(f"{team}: {elo:.1f}")
    print(f"\n总数据量: {len(MANUAL_ELO_DATA)} 支球队")
