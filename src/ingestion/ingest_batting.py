import statsapi
import pandas as pd
from src.db import get_connection

def ingest_batting():
    conn = get_connection()
    cursor = conn.cursor()
    print("Connected to database successfully!")

    try:
        all_batting = []

        for season in [2020, 2021, 2022, 2023, 2024, 2025, 2026]:
            print(f"Fetching batting data for {season}...")
            data = statsapi.get('stats', {
                'stats': 'season',
                'group': 'hitting',
                'season': season,
                'playerPool': 'all',
                'limit': 2000
            })
            splits = data['stats'][0]['splits']
            print(f"  → {len(splits)} players found for {season}")

            for player in splits:
                s = player['stat']
                if not s.get('atBats') or s.get('atBats') == 0:
                    continue
                all_batting.append({
                    'player_id':       player['player']['id'],
                    'player_name':     player['player']['fullName'],
                    'team_name':       player.get('team', {}).get('name', None),
                    'season':          season,
                    'games':           s.get('gamesPlayed'),
                    'at_bats':         s.get('atBats'),
                    'runs':            s.get('runs'),
                    'hits':            s.get('hits'),
                    'doubles':         s.get('doubles'),
                    'triples':         s.get('triples'),
                    'home_runs':       s.get('homeRuns'),
                    'rbi':             s.get('rbi'),
                    'stolen_bases':    s.get('stolenBases'),
                    'caught_stealing': s.get('caughtStealing'),
                    'walks':           s.get('baseOnBalls'),
                    'strikeouts':      s.get('strikeOuts'),
                    'avg':             s.get('avg'),
                    'obp':             s.get('obp'),
                    'slg':             s.get('slg'),
                    'ops':             s.get('ops')
                })

        # Both loops finished — now create the dataframe
        batting_data = pd.DataFrame(all_batting)

        # Fix np.int64 and NaN values
        batting_data = batting_data.where(pd.notnull(batting_data), None)

        # Debug prints
        print(batting_data.iloc[0].tolist())
        print(len(batting_data.columns))
        print(len(batting_data.iloc[0]))

        print(f"Fetched {len(batting_data)} rows of batting data!")

        # Create raw batting table
        cursor.execute("""
            DROP TABLE IF EXISTS raw_batting;
            CREATE TABLE raw_batting (
                player_id       INTEGER,
                player_name     VARCHAR(100),
                team_name       VARCHAR(100),
                season          INTEGER,
                games           INTEGER,
                at_bats         INTEGER,
                runs            INTEGER,
                hits            INTEGER,
                doubles         INTEGER,
                triples         INTEGER,
                home_runs       INTEGER,
                rbi             INTEGER,
                stolen_bases    INTEGER,
                caught_stealing INTEGER,
                walks           INTEGER,
                strikeouts      INTEGER,
                avg             VARCHAR(10),
                obp             VARCHAR(10),
                slg             VARCHAR(10),
                ops             VARCHAR(10)
            )
        """)

        # Clear table before loading
        cursor.execute("TRUNCATE TABLE raw_batting")

        # Insert rows
        print("Loading data into raw_batting...")
        for _, row in batting_data.iterrows():
            cursor.execute("""
                INSERT INTO raw_batting VALUES (
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                )
            """, tuple(row))

        conn.commit()
        print(f"Done! {len(batting_data)} rows loaded into raw_batting.")

    except Exception as e:
        print(f"Something went wrong: {e}")

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    ingest_batting()