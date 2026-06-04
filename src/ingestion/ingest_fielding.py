import statsapi
import pandas as pd
from src.db import get_connection

def ingest_fielding():
    conn = get_connection()
    cursor = conn.cursor()
    print('Connected to database successfully')

    try:
        all_fielding=[]

        for season in [2020,2021,2022,2023,2024,2025,2026]:
                print(f'fetching fielding data for {season}...')
                data = statsapi.get('stats', {
                    'stats': 'season',
                    'group': 'fielding',
                    'season': season,
                    'playerPool': 'all',
                    'limit': 3000
                })
                splits=data['stats'][0]['splits']
                print(f"  → {len(splits)} players found for {season}")


                for player in splits:
                    s=player['stat']
                    if not s.get('innings') or s.get('innings') == '0.0':
                        continue
                
                    all_fielding.append({
                        'player_id':              player['player']['id'],
                        'player_name':            player['player']['fullName'],
                        'team_name':              player.get('team', {}).get('name', None),
                        'season':                 season,
                        'games_played':           s.get('gamesPlayed'),
                        'games_started':          s.get('gamesStarted'),
                        'innings':                s.get('innings'),
                        'putouts':                s.get('putOuts'),
                        'assists':                s.get('assists'),
                        'errors':                 s.get('errors'),
                        'chances':                s.get('chances'),
                        'double_plays':           s.get('doublePlays'),
                        'triple_plays':           s.get('triplePlays'),
                        'throwing_errors':        s.get('throwingErrors'),
                        'fielding_pct':           s.get('fielding'),
                        'range_factor_per_game':  s.get('rangeFactorPerGame'),
                        'range_factor_per_9inn':  s.get('rangeFactorPer9Inn'),    
                })
    
        #Create dataframe
        fielding_data = pd.DataFrame(all_fielding)

        # Fix np.int64 and NaN values
        fielding_data = fielding_data.where(pd.notnull(fielding_data), None)

        #Debug the prints
        print(fielding_data.iloc[0].tolist())
        print(len(fielding_data.columns))
        print(len(fielding_data.iloc[0]))  
        
        print(f'fetched {len(fielding_data)} rows of fielding data!')
        
        # Create raw fielding table
        cursor.execute("""
            DROP TABLE IF EXISTS raw_fielding;
            CREATE TABLE raw_fielding (
                player_id               INTEGER,
                player_name             VARCHAR(100),
                team_name               VARCHAR(100),
                season                  INTEGER,
                games_played            INTEGER,
                games_started           INTEGER,
                innings                 VARCHAR(10),
                putouts                 INTEGER,
                assists                 INTEGER,
                errors                  INTEGER,
                chances                 INTEGER,
                double_plays            INTEGER,
                triple_plays            INTEGER,
                throwing_errors         INTEGER,
                fielding_pct            VARCHAR(10),
                range_factor_per_game   VARCHAR(10),
                range_factor_per_9inn   VARCHAR(10)
            )
        """)

        #Clear table for load
        cursor.execute("TRUNCATE TABLE raw_fielding")


        #Insert data into table
        print("Loading data into raw_fielding...")
        for _,row in fielding_data.iterrows():
            cursor.execute("""
                INSERT INTO raw_fielding VALUES(
                           %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                           )
                           """, tuple(row))
        conn.commit()
        print(f"Done! {len(fielding_data)} rows loaded into raw_fielding")

    except Exception as e:
        print(f"Something went wrong: {e}")

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    ingest_fielding()