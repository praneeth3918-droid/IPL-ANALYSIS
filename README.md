# IPL Analytics Dashboard 🏏

**Interactive cricket data exploration using Python, Pandas, Plotly, and Streamlit.**

[Browse the code](https://github.com/praneeth3918-droid/IPL-ANALYSIS)

## Project overview

Explore a checked-in IPL dataset through an interactive dashboard covering match results, team performance, batting, bowling, fielding, and venues.

### What you can explore

| Analysis | Questions |
| --- | --- |
| Matches and teams | Which teams won, and how did matches play out? |
| Batting | How do players compare across batting metrics? |
| Bowling and fielding | How do player performances vary? |
| Venues | What patterns are visible across venues? |

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The included notebook `IPL_Analysis.ipynb` contains additional exploratory analysis.

## Repository contents

- `app.py` — Streamlit dashboard
- `IPL_Analysis.ipynb` — analysis notebook
- `matches.csv`, `batting_stats.csv`, `bowling_stats.csv`, `fielding_stats.csv` — cricket data
- `points_table.csv`, `squads.csv`, `venues.csv` — supporting data
- `requirements.txt` — Python dependencies

## Data and interpretation

Results describe the **checked-in dataset**, not live IPL updates. Some fields may contain missing values or inconsistent team labels; comparisons should be checked before drawing conclusions. This project uses Pandas and visualization tools, **not a SQL or MySQL data pipeline**. Correlation and descriptive trends do not establish causality.

## Skills

Python · Pandas · Data exploration · Data visualization · Streamlit · Plotly
