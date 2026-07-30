import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from pathlib import Path
import psycopg2
import os

#Load Env
load_dotenv(dotenv_path=Path(__file__).parent / '.env')

#Page Config
st.set_page_config(
    page_title='MLB Analytics Dashboard',
    page_icon='⚾',
    layout='wide'
)

#Database conneciton
@st.cache_data(ttl=600)
def run_query(query):
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD')
    )
    try:
        df = pd.read_sql(query, conn)
        return df
    finally:
        conn.close()

#Title and Markdown
st.title("⚾ MLB Analytics Dashboard")
st.markdown("---")

#Sidebar filters
st.sidebar.header('Filters')

#Season Selector
seasons = run_query(f'SELECT DISTINCT season FROM mart_batting ORDER BY season DESC')
selected_season = st.sidebar.selectbox('Select Season', seasons['season'].tolist())

#Team Selector
teams = run_query(f'SELECT DISTINCT team_name FROM mart_batting WHERE season = {selected_season} ORDER BY team_name')
selected_team = st.sidebar.selectbox('Selected Team' , ['All Teams'] + teams['team_name'].tolist())

team_filter=f"AND team_name = '{selected_team}'" if selected_team != 'All Teams' else ''

#Creating Tabs
tab1, tab2, tab3 = st.tabs(["⚾ Batting", "🎯 Pitching", "🧤 Fielding"])

with tab1:
    st.header('Batting Stats')
    

    query=f"""
        SELECT 
            full_name,
            team_name,
            bat_side,
            position,
            birth_country,
            games,
            at_bats,
            hits,
            home_runs,
            rbi,
            batting_avg,
            on_base_pct,
            slugging,
            on_base_plus_slugging,
            hits_per_game,
            walk_rate,
            strikeout_rate,
            home_run_rate
        FROM mart_batting
        WHERE season = {selected_season}
        {team_filter}
        ORDER BY home_runs DESC
    """
    batting_df = run_query(query)

    batting_df.columns= [
            'Player', 'Team', 'Bat Side', 'Position', 'Country',
            'G', 'AB', 'H', 'HR', 'RBI',
            'AVG', 'OBP', 'SLG', 'OPS',
            'H/G', 'BB%', 'K%', 'HR%'
    ]

    st.caption(f"Showing {len(batting_df)} players for the {selected_season} season")

    st.dataframe(batting_df, use_container_width=True, hide_index=True)

    st.subheader('Top 10 Home Run Leaders')
    top_hr = batting_df.nlargest(10, 'HR').sort_values('HR', ascending=False).reset_index(drop=True)
    fig = px.bar(
        top_hr,
        x='Player',
        y='HR',
        color='Team',
        title=f'Top 10 HR leaders {selected_season}',
        category_orders={'Player': top_hr['Player'].tolist()}
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header('Pitching Stats')

    query=f"""
        SELECT 
            full_name, team_name, pitch_hand, birth_country, games, wins, losses, saves,
            innings_pitched_decimal, era, whip, strikeouts,
            hits_per_9inn, strikeouts_per_9inn, walks_per_9inn
        FROM mart_pitching
        WHERE season = {selected_season}
        {team_filter}
        ORDER BY innings_pitched_decimal DESC
    """
    pitching_df = run_query(query)
    
    pitching_df.columns= [
            'Player', 'Team', 'Pitch Hand', 'Country', 'G', 'W', 'L', 'Saves',
            'IP_decimal', 'ERA', 'WHIP', 'K',
            'H_P9', 'K_P9', 'BB_P9'
    ]

    st.caption(f"Showing {len(pitching_df)} players for the {selected_season} season")

    st.dataframe(pitching_df, use_container_width=True, hide_index=True)

    st.subheader('Top 10 Strikeout Leaders')
    top_k=pitching_df.nlargest(10, 'K').sort_values('K', ascending=False).reset_index(drop=True)
    fig= px.bar(
        top_k,
        x='Player',
        y='K',
        color='Team',
        title=f"Top 10 Strikeout Leader for {selected_season}",
        category_orders={'Player': top_k['Player'].tolist()}
    )
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.header('Fielding Stats')

    query=f"""
        SELECT 
            full_name, team_name, position, throwing_hand, games_played, innings_decimal,
            putouts, assists, errors, fielding_pct,
            errors_per_game, putouts_per_game, assists_per_game
        FROM mart_fielding
        WHERE season = {selected_season}
        {team_filter}  
        ORDER BY fielding_pct DESC
    """
    fielding_df = run_query(query)

    fielding_df.columns= [
        'Player', 'Team', 'Position', 'Throw Hand', 'G', 'Inn_decimal',
        'Putouts', 'Assists', 'Errors', 'Fielding%',
        'Errors_PG', 'Putouts_PG', 'Assists_PG'
    ]

    st.caption(f"Showing {len(fielding_df)} players for the {selected_season} season")

    st.dataframe(fielding_df, use_container_width=True, hide_index=True)

    st.subheader('Top 10 Putouts Leaders')
    top_f = fielding_df.nlargest(10, 'Putouts').sort_values('Putouts', ascending=False).reset_index(drop=True)
    fig=px.bar(
        top_f,
        x='Player',
        y='Putouts',
        color='Team',
        title=f'Top 10 Putouts Leaders for {selected_season}',
        category_orders={'Player': top_f['Player'].tolist()}
    )

    st.plotly_chart(fig, use_container_width=True)