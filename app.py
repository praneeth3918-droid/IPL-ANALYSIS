import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="IPL Analytics Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY = "#1f4e8c"
ACCENT = "#e6572a"
PALETTE = ["#1f4e8c", "#e6572a", "#2a9d8f", "#f4a261", "#264653",
           "#8ab6d6", "#e76f51", "#457b9d", "#ffb703", "#606c38"]

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem;}
    div[data-testid="stMetric"] {
        background-color: #1c2333;
        border: 1px solid #2d3648;
        border-radius: 10px;
        padding: 12px 16px;
    }
    div[data-testid="stMetricLabel"] {font-weight: 600; color: #b8c2d6 !important;}
    div[data-testid="stMetricValue"] {color: #4cc9f0 !important;}
    div[data-testid="stMetricDelta"] {color: #2a9d8f !important;}
    h1, h2, h3 {font-family: 'Segoe UI', sans-serif;}
    .insight-box {
        background-color: #1c2333;
        border-left: 4px solid #4cc9f0;
        padding: 10px 16px;
        border-radius: 6px;
        margin-top: 8px;
        margin-bottom: 18px;
        font-size: 0.95rem;
        color: #e6ebf5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_FILES = {
    "matches": "matches.csv",
    "batting_stats": "batting_stats.csv",
    "bowling_stats": "bowling_stats.csv",
    "points_table": "points_table.csv",
    "squads": "squads.csv",
    "fielding_stats": "fielding_stats.csv",
}

@st.cache_data
def load_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)

def get_data():
    data = {}
    missing = []

    for key, filename in DATA_FILES.items():
        if Path(filename).exists():
            data[key] = load_csv(filename)
        else:
            missing.append((key, filename))

    if missing:
        st.sidebar.warning("Some files weren't found next to app.py. Upload them below.")
        for key, filename in missing:
            uploaded = st.sidebar.file_uploader(f"Upload {filename}", type="csv", key=key)
            if uploaded is not None:
                data[key] = pd.read_csv(uploaded)

    return data

data = get_data()

required = ["matches", "batting_stats", "bowling_stats", "points_table"]
if not all(k in data for k in required):
    st.title("🏏 IPL Analytics Dashboard")
    st.info(
        "Waiting on data. Place matches.csv, batting_stats.csv, bowling_stats.csv, "
        "points_table.csv (and optionally squads.csv / fielding_stats.csv) in this "
        "folder, or upload them from the sidebar, to load the dashboard."
    )
    st.stop()

matches = data["matches"]
batting_stats = data["batting_stats"]
bowling_stats = data["bowling_stats"]
points_table = data["points_table"]
squads = data.get("squads")
fielding_stats = data.get("fielding_stats")

st.sidebar.title("🏏 IPL Dashboard")
st.sidebar.caption("Filter the data to explore specific slices.")

raw_teams = pd.unique(matches[["match_winner", "toss_winner"]].values.ravel("K"))
all_teams = sorted(t for t in raw_teams if isinstance(t, str))

team_filter = st.sidebar.multiselect(
    "Filter by team (match winner / toss winner)",
    options=all_teams,
    default=[],
    help="Leave empty to see all teams.",
)

if team_filter:
    matches_view = matches[
        matches["match_winner"].isin(team_filter) | matches["toss_winner"].isin(team_filter)
    ]
else:
    matches_view = matches

st.sidebar.markdown("---")
top_n = st.sidebar.slider("Top N players / teams to show in rankings", 5, 15, 10)

st.sidebar.markdown("---")
st.sidebar.caption("Built with pandas, plotly & Streamlit.")

st.title("🏏 IPL Analytics Dashboard")
st.caption("An interactive breakdown of match results, player performance and points table standings.")

total_matches = len(matches_view)
total_teams = matches["match_winner"].nunique()
most_wins_team = matches["match_winner"].value_counts().idxmax()
best_sr_player = batting_stats.sort_values("strike_rate", ascending=False).iloc[0]
top_wicket_player = bowling_stats.sort_values("wickets", ascending=False).iloc[0]

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Matches", f"{total_matches}")
k2.metric("Teams", f"{total_teams}")
k3.metric("Most Successful Team", most_wins_team)
k4.metric("Best Strike Rate", best_sr_player["batsman"], f"{best_sr_player['strike_rate']:.1f}")
k5.metric("Most Wickets", top_wicket_player["bowler"], f"{int(top_wicket_player['wickets'])} wkts")

st.markdown("---")

tab_matches, tab_batting, tab_bowling, tab_points, tab_data = st.tabs(
    ["📊 Match Insights", "🏏 Batting", "🎯 Bowling", "🏆 Points Table", "🔍 Raw Data"]
)

with tab_matches:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Matches Won by Each Team")
        win_counts = matches_view["match_winner"].value_counts().reset_index()
        win_counts.columns = ["team", "wins"]
        fig = px.bar(
            win_counts, x="team", y="wins", color="team",
            color_discrete_sequence=PALETTE, text="wins",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Wins")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            f"<div class='insight-box'>💡 <b>{win_counts.iloc[0]['team']}</b> leads with "
            f"{win_counts.iloc[0]['wins']} wins in the filtered dataset.</div>",
            unsafe_allow_html=True,
        )

    with col2:
        st.subheader("Toss Wins by Each Team")
        toss_counts = matches_view["toss_winner"].value_counts().reset_index()
        toss_counts.columns = ["team", "toss_wins"]
        fig = px.bar(
            toss_counts, x="team", y="toss_wins", color="team",
            color_discrete_sequence=PALETTE, text="toss_wins",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Toss Wins")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            "<div class='insight-box'>💡 Winning the toss can hand teams a strategic "
            "edge depending on pitch and dew conditions.</div>",
            unsafe_allow_html=True,
        )

    col3, col4 = st.columns(2)

    with col3:
        st.subheader(f"Top {top_n} Player of the Match Awards")
        potm = matches_view["player_of_the_match"].value_counts().head(top_n).reset_index()
        potm.columns = ["player", "awards"]
        fig = px.bar(
            potm.sort_values("awards"), x="awards", y="player", orientation="h",
            color="awards", color_continuous_scale="Blues", text="awards",
        )
        fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Awards")
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.subheader("Toss Decision Preference")
        decision_counts = matches_view["toss_decision"].value_counts().reset_index()
        decision_counts.columns = ["decision", "count"]
        fig = px.pie(
            decision_counts, names="decision", values="count",
            color_discrete_sequence=PALETTE, hole=0.45,
        )
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)

    col5, col6 = st.columns(2)

    with col5:
        st.subheader(f"Top {top_n} Venues by Matches Hosted")
        venue_counts = matches_view["venue"].value_counts().head(top_n).reset_index()
        venue_counts.columns = ["venue", "matches"]
        fig = px.bar(
            venue_counts.sort_values("matches"), x="matches", y="venue", orientation="h",
            color="matches", color_continuous_scale="Teal", text="matches",
        )
        fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Matches")
        st.plotly_chart(fig, use_container_width=True)

    with col6:
        st.subheader("Super Over Matches")
        if "super_over_match" in matches_view.columns:
            so_counts = matches_view["super_over_match"].value_counts().reset_index()
            so_counts.columns = ["super_over", "count"]
            fig = px.bar(
                so_counts, x="super_over", y="count", color="super_over",
                color_discrete_sequence=["#2a9d8f", "#e63946"], text="count",
            )
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Matches")
            st.plotly_chart(fig, use_container_width=True)
            st.markdown(
                "<div class='insight-box'>💡 Most matches were settled in regulation play — "
                "tied games needing a Super Over were rare.</div>",
                unsafe_allow_html=True,
            )
        else:
            st.info("super_over_match column not found in matches.csv")

    col7, col8 = st.columns(2)
    with col7:
        st.subheader(f"Top {top_n} — Most Times as Top Scorer")
        if "top_scorer" in matches_view.columns:
            ts = matches_view["top_scorer"].value_counts().head(top_n).reset_index()
            ts.columns = ["player", "times"]
            fig = px.bar(ts, x="player", y="times", color="times",
                         color_continuous_scale="Blues", text="times")
            fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Times Top Scorer")
            st.plotly_chart(fig, use_container_width=True)

    with col8:
        st.subheader(f"Top {top_n} — Best Bowling Performances")
        if "best_bowling" in matches_view.columns:
            bb = matches_view["best_bowling"].value_counts().head(top_n).reset_index()
            bb.columns = ["player", "times"]
            fig = px.bar(bb, x="player", y="times", color="times",
                         color_continuous_scale="Oranges", text="times")
            fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Best Bowling Count")
            st.plotly_chart(fig, use_container_width=True)

with tab_batting:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader(f"Top {top_n} — Highest Strike Rate")
        top_sr = batting_stats.sort_values("strike_rate", ascending=False).head(top_n)
        fig = px.bar(
            top_sr, x="batsman", y="strike_rate", color="strike_rate",
            color_continuous_scale="Greens", text="strike_rate",
        )
        fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
        fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Strike Rate")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            "<div class='insight-box'>💡 High strike-rate batters scored faster, "
            "making them valuable in the powerplay and death overs.</div>",
            unsafe_allow_html=True,
        )

    with col2:
        st.subheader(f"Top {top_n} — Highest Batting Average")
        top_avg = batting_stats.sort_values("average", ascending=False).head(top_n)
        fig = px.bar(
            top_avg, x="batsman", y="average", color="average",
            color_continuous_scale="Oranges", text="average",
        )
        fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
        fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Average")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            "<div class='insight-box'>💡 A higher average reflects consistency — "
            "these batters scored heavily without getting out often.</div>",
            unsafe_allow_html=True,
        )

    st.subheader("Strike Rate vs Average — Full Comparison")
    fig = px.scatter(
        batting_stats, x="average", y="strike_rate", hover_name="batsman",
        color="strike_rate", size="strike_rate",
        color_continuous_scale="Bluered",
        labels={"average": "Batting Average", "strike_rate": "Strike Rate"},
    )
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("View full batting stats table"):
        st.dataframe(batting_stats, use_container_width=True)

with tab_bowling:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader(f"Top {top_n} — Wicket Takers")
        top_wkts = bowling_stats.sort_values("wickets", ascending=False).head(top_n)
        fig = px.bar(
            top_wkts, x="bowler", y="wickets", color="wickets",
            color_continuous_scale="Blues", text="wickets",
        )
        fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Wickets")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            "<div class='insight-box'>💡 These bowlers were the biggest wicket-takers — "
            "consistently breaking partnerships.</div>",
            unsafe_allow_html=True,
        )

    with col2:
        st.subheader(f"Top {top_n} — Best Economy Rate")
        best_econ = bowling_stats.sort_values("economy").head(top_n)
        fig = px.bar(
            best_econ, x="bowler", y="economy", color="economy",
            color_continuous_scale="Greens_r", text="economy",
        )
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Economy Rate")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            "<div class='insight-box'>💡 A lower economy rate shows disciplined bowling "
            "that restricted opposition scoring.</div>",
            unsafe_allow_html=True,
        )

    st.subheader(f"Top {top_n} — Best Bowling Average")
    if "avg" in bowling_stats.columns:
        best_avg = bowling_stats.sort_values("avg").head(top_n)
        fig = px.bar(
            best_avg, x="bowler", y="avg", color="avg",
            color_continuous_scale="Purples_r", text="avg",
        )
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Bowling Average")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            "<div class='insight-box'>💡 A lower bowling average means taking wickets "
            "while conceding fewer runs per dismissal.</div>",
            unsafe_allow_html=True,
        )

    with st.expander("View full bowling stats table"):
        st.dataframe(bowling_stats, use_container_width=True)

with tab_points:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Points Earned by Each Team")
        pts_sorted = points_table.sort_values("points", ascending=False)
        fig = px.bar(
            pts_sorted, x="team", y="points", color="team",
            color_discrete_sequence=PALETTE, text="points",
        )
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Points")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Net Run Rate (NRR) by Team")
        nrr_sorted = points_table.sort_values("nrr", ascending=False)
        colors = ["#2a9d8f" if v >= 0 else "#e63946" for v in nrr_sorted["nrr"]]
        fig = go.Figure(go.Bar(
            x=nrr_sorted["team"], y=nrr_sorted["nrr"],
            marker_color=colors,
            text=[f"{v:.2f}" for v in nrr_sorted["nrr"]],
            textposition="outside",
        ))
        fig.update_layout(xaxis_title="", yaxis_title="Net Run Rate")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            "<div class='insight-box'>💡 Teams with a higher NRR generally dominated "
            "their opponents by bigger margins.</div>",
            unsafe_allow_html=True,
        )

    st.subheader("Full Standings")
    st.dataframe(
        points_table.sort_values("points", ascending=False).reset_index(drop=True),
        use_container_width=True,
    )

with tab_data:
    st.subheader("Explore the Underlying Datasets")
    dataset_choice = st.selectbox(
        "Choose a dataset to preview",
        [k for k in data.keys()],
    )
    df_to_show = data[dataset_choice]
    st.write(f"**Shape:** {df_to_show.shape[0]} rows × {df_to_show.shape[1]} columns")
    st.dataframe(df_to_show, use_container_width=True)

    csv = df_to_show.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download this table as CSV",
        data=csv,
        file_name=f"{dataset_choice}_export.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("Data source: IPL match, batting, bowling and standings datasets.")