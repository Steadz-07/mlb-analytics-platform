import statsapi
import pandas as pd
from src.db import get_connection

def ingest_pitching():
    conn = get_connection()
    cursor = conn.cursor()
    print('Connected to database sucessfully!')

    try:
        all_pitching=[]

        for season in [2020,2021,2022,2023,2024,2025,2026]:
            print(f"fetching pitching data for {season}...")
            data = statsapi.get('stats',{
                'stats': 'season',
                'group': 'pitching',
                'season': season,
                'playerPool': 'all',
                'limit': 1500
            } )
            splits = data['stats'][0]['splits']
            print(f"  → {len(splits)} players found for {season}")

            for player in data['stats'][0]['splits']:
                s = player['stat']
                if not s.get('inningsPitched') or s.get('inningsPitched') == '0.0':
                    continue
                all_pitching.append({
                    'player_id':        player['player']['id'],
                    'player_name':      player['player']['fullName'],
                    'team_name':        player.get('team', {}).get('name', None),
                    'season':           season,
                    'games':            s.get('gamesPlayed'),
                    'games_started':    s.get('gamesStarted'),
                    'wins':             s.get('wins'),
                    'losses':           s.get('losses'),
                    'saves':            s.get('saves'),
                    'innings_pitched':  s.get('inningsPitched'),
                    'hits_allowed':     s.get('hits'),
                    'runs_allowed':     s.get('runs'),
                    'earned_runs':      s.get('earnedRuns'),
                    'home_runs_allowed':s.get('homeRuns'),
                    'walks':            s.get('baseOnBalls'),
                    'strikeouts':       s.get('strikeOuts'),
                    'era':              s.get('era'),
                    'whip':             s.get('whip'),
                    'avg':              s.get('avg'),
                })

        # Both loops finished — now create the dataframe
        pitching_data = pd.DataFrame(all_pitching)

        # Fix np.int64 and NaN values
        pitching_data = pitching_data.where(pd.notnull(pitching_data), None)

        #Debug the prints
        print(pitching_data.iloc[0].tolist())
        print(len(pitching_data.columns))
        print(len(pitching_data.iloc[0]))   

        print(f"Fetched {len(pitching_data)} rows of pitching data!")     

        # Create raw pitching table
        cursor.execute("""
            DROP TABLE IF EXISTS raw_pitching;
            CREATE TABLE raw_pitching (
                player_id           VARCHAR(20),
                player_name         VARCHAR(100),
                team_name           VARCHAR(100),
                season              INTEGER,
                games               INTEGER,
                games_started       INTEGER,
                wins                INTEGER,
                losses              INTEGER,
                saves               INTEGER,
                innings_pitched     VARCHAR(10),
                hits_allowed        INTEGER,
                runs_allowed        INTEGER,
                earned_runs         INTEGER,
                home_runs_allowed   INTEGER,
                walks               INTEGER,
                strikeouts          INTEGER,
                era                 FLOAT,
                whip                FLOAT,
                avg                 FLOAT
                    )
            """)

        #Clear table before loading
        cursor.execute("TRUNCATE TABLE raw_pitching")

        #Insert rows
        print('Loading data into raw_pitching...')
        for _,row in pitching_data.iterrows():
            cursor.execute("""
                INSERT INTO raw_pitching VALUES(
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                )           
            """, tuple(row))

        conn.commit()
        print(f"Done! {len(pitching_data)} rows loaded into raw_pitching")

    except Exception as e:
        print(f'Something went wrong: {e}')


    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    ingest_pitching()