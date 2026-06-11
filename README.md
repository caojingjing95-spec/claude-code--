[SKILL.md](https://github.com/user-attachments/files/28828178/SKILL.md)
---
name: world-cup-predictor
description: 2026 FIFA World Cup prediction system — Elo-based team scoring, Monte Carlo tournament simulation (10000 runs), and philosophical factor analysis. Predict championship probabilities for any team and get ranked team rankings. Includes full schedule viewer with 105 matches across 16 venues. Trigger when users ask about World Cup predictions, team strength ratings, championship odds, tournament brackets, FIFA World Cup forecasts, match schedules, 世界杯, 赛程, 大名单, 数据覆盖. Use it for: "who will win the 2026 World Cup", "predict France vs Brazil", "show me team rankings", "tournament predictions", "champion probability", "view schedule", "赛程".
author: Miko & Hermes
version: 0.1.0
tags: [world-cup, football, soccer, prediction, monte-carlo, elo-rating]
---

# 2026 World Cup Predictor

A Poisson xG + Elo differential model with Monte Carlo simulation for World Cup predictions.

## When You Are Invoked

When the user asks about World Cup predictions, always show these 2 options first:

```
╔══════════════════════════════════════════════════════╗
║          ⚽ 2026 美加墨世界杯                        ║
║          功能菜单                                     ║
╠══════════════════════════════════════════════════════╣
║                                                      ║
║   赛程赛况 — 查看 105 场完整赛程、分组及比赛时间       ║
║   比赛预测 — 冠军概率排名 + 玄学分析                    ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
```

Then run the corresponding command based on user choice:

| User choice | Command |
|-------------|---------|
| 赛程赛况 | 运行 `python scripts/menu.py --option 1` 查看赛程 |
| 比赛预测 | 运行 `python scripts/menu.py --option 2` 显示子菜单 |

If the user just says "预测" without specifying, default to 联网刷新后预测: `python scripts/menu.py --option 2 --sub 1`.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt
```

All modes produce the same report format — different data sources and philosophy strength.

## How It Works

### Scoring Pipeline

1. **Data** — FIFA Elo ratings (from `data/elo_cache_2026.json`), player squads (from `data/wc2026_squads_wikipedia.json`)
2. **Player Score** — 4-year growth cycle model (age 22-28 prime, position-weighted)
3. **Team Score** — Elo 35% + Age Structure 20% + Tournament Experience 25% + Recent Form 15% + Coach 10% + Mystic 5%
4. **Modified Elo** — Factors adjust base Elo by -10% to +12%
5. **Monte Carlo** — 10000 tournament simulations (8 groups x 6 teams, Bradley-Terry knockout)
6. **Calibration** — 55% MC + 35% Logistic-Elo + 10% historical penalty for teams without finals experience

### Philosophy Engine (`src/models/mystic_factor.py`)

Optional analysis layer for each team:
- **Zen Three Stages**: Raw probability → Bias detection → Team essence
- **Tao Te Ching**: Reversal risk, softness power, natural flow
- **I Ching**: Hexagram assignment based on Elo and team profile
- **Factors**: Lottery paradox, favorite curse, group stage volatility, knockout uncertainty

## Configuration

Edit `config.py` to adjust weights, age peaks, position multipliers, and mystic mode.

```python
# config.py
ModelWeights:
    elo: 0.30       # Elo baseline
    age_structure: 0.20
    tournament_exp: 0.25
    recent_form: 0.15
    coaching: 0.10
    mystic: 0.05
```

Three mystic modes available: `conservative`, `aggressive`, `mystical`.

## File Structure

```
├── config.py          # Model weights & mystic config
├── scripts/
│   ├── report.py      # 比赛预测 — 冠军概率 + 玄学分析
│   ├── schedule_analysis.py  # 赛程查看 — 赛程总览/按组/按球队
│   ├── menu.py        # 主菜单入口
│   ├── elo_scraper.py # Fetch Elo ratings
│   ├── wikipedia_squads.py      # Fetch squad data from Wikipedia
│   └── ingest_wikipedia_squads.py  # Convert squad data
├── src/
│   ├── models/
│   │   ├── team_scoring.py      # Core scoring + probability
│   │   ├── player_scoring.py    # Player 4-year cycle model
│   │   ├── mystic_factor.py     # Philosophy engine (Zen/Tao/Hexagram)
│   │   └── ucl_final_mentality.py  # Champions League final mindset signal
│   └── simulation/
│       └── monte_carlo.py       # Tournament simulation engine
└── data/
    ├── elo_cache_2026.json      # 48 team Elo ratings
    ├── wc2026_squads_wikipedia.json  # Raw Wikipedia squad data
    ├── wc2026_players_processed.json  # Processed player data
    └── wc2026_schedule.json     # Full 105-match schedule
```

## Updating Data

```bash
# Refresh Elo ratings from FiveThirtyEight SPI
python scripts/elo_scraper.py

# Reprocess Wikipedia squad data
python scripts/wikipedia_squads.py --output data/wc2026_squads_wikipedia.json
python scripts/ingest_wikipedia_squads.py --input data/wc2026_squads_wikipedia.json --output data/wc2026_players_processed.json
```
