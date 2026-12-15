# IPL-ANALYSIS
An end-to-end IPL Data Analysis project built using Python, Pandas, Matplotlib, and Streamlit. The project explores match, batting, bowling, fielding, venue, and team statistics through interactive visualizations and meaningful business insights.


## Run and reproduce

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The dashboard reads the checked-in CSV files: `matches.csv`, `batting_stats.csv`, `bowling_stats.csv`, `fielding_stats.csv`, `points_table.csv`, and `squads.csv`. The notebook `IPL_Analysis.ipynb` contains additional exploration. The repository does **not** use SQL or MySQL, and analysis should be described as exploratory rather than as evidence of causal business impact. Results reflect the included IPL dataset, not live results.

**Data-quality considerations:** Missing score or award values should be interpreted carefully; team names and season-specific fields may not be standardized. Validate counts and missing values before reporting statistics. No live cricket data API is configured.
