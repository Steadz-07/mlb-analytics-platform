import statsapi
import pandas as pd
from src.db import get_connection

def ingest_players():
    conn = get_connection()
    cursor = conn.cursor()
    print("Connected to database successfully")

    try:
        all_players=[]

        for season in [2020, 2021, 2022, 2023, 2024, 2025, 2026]:
            print(f'fetching player data for {season}...')
            data = statsapi.get('sports_players', {
                'season': season,
                'sportId': 1
            })

            p=data['people']
            print(f'{len(p)} players found for {season}')

            for player in p:
                all_players.append({
                    'player_id':      player['id'],
                    'full_name':      player['fullName'],
                    'first_name':     player['firstName'],
                    'last_name':      player['lastName'],
                    'birth_date':     player.get('birthDate'),
                    'birth_city':     player.get('birthCity'),
                    'birth_country':  player.get('birthCountry'),
                    'height':         player.get('height'),
                    'weight':         player.get('weight'),
                    'active':         player.get('active'),
                    'current_team':   player.get('currentTeam', {}).get('name'),
                    'position':       player.get('primaryPosition', {}).get('name'),
                    'bat_side':       player.get('batSide', {}).get('description'),
                    'pitch_hand':     player.get('pitchHand', {}).get('description'),
                    'draft_year':     player.get('draftYear'),
                    'mlb_debut_date': player.get('mlbDebutDate'),                    
                })

        #Create Dataframe
        player_data=pd.DataFrame(all_players)
        player_data=player_data.drop_duplicates(subset='player_id', keep='last')

        player_data = player_data.astype(object).where(pd.notnull(player_data), None)

        print(player_data.iloc[0].to_list())
        print(len(player_data.columns))
        print(len(player_data.iloc[0]))

        #Create Raw Table
        cursor.execute("""
            DROP TABLE IF EXISTS raw_players;
            CREATE TABLE raw_players(
                player_id       BIGINT,
                full_name       VARCHAR(100),
                first_name      VARCHAR(50),
                last_name       VARCHAR(50),
                birth_date      VARCHAR(20),
                birth_city      VARCHAR(100),
                birth_country   VARCHAR(100),
                height          VARCHAR(10),
                weight          INTEGER,
                active          BOOLEAN,
                current_team    VARCHAR(100),
                position        VARCHAR(50),
                bat_side        VARCHAR(10),
                pitch_hand      VARCHAR(10),
                draft_year      INTEGER,
                mlb_debut_date  VARCHAR(20)
                       )
            """)
        
        #Clear Table for loads
        cursor.execute("TRUNCATE TABLE raw_players")

        #Insert rows into table
        print(f"loading data into players_raw...")
        for _, row in player_data.iterrows():
            try:
                cursor.execute("""
                    INSERT INTO raw_players VALUES(
                        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s       
                    )           
                """, tuple(row))
            except Exception as e:
                print(f"Error on row: {tuple(row)}")
                print(f"Error: {e}")
                break
        
        conn.commit()
        print(f"Done! {len(player_data)} rows loaded into raw_player")

    except Exception as e:
        print(f"Something went wrong: {e}")

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    ingest_players()
