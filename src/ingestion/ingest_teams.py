import statsapi
import pandas as pd
from src.db import get_connection

def ingest_teams():
    conn = get_connection()
    cursor = conn.cursor()
    print("Connected to database successfully")

    try:
        all_teams=[]

        for season in [2026]:
            print(f'fetching team data for {season}...')
            data = statsapi.get('teams', {
                'season': season,
                'sportId': 1
            })

            t=data['teams']
            print(f'{len(t)} teams found for {season}')

            for team in t:
                all_teams.append({
                    'team_id':          team['id'],
                    'team_name':        team['name'],
                    'abbreviation':     team['abbreviation'],
                    'team_code':        team['teamCode'],
                    'location_name':    team['locationName'],
                    'venue_name':       team.get('venue', {}).get('name'),
                    'league':           team.get('league', {}).get('name'),
                    'division':         team.get('division', {}).get('name'),
                    'first_year':       team.get('firstYearOfPlay'),
                    'active':           team.get('active'),
                    'season':           team['season'],                  
                })

        #Create Dataframe
        teams_data=pd.DataFrame(all_teams)

        teams_data = teams_data.astype(object).where(pd.notnull(teams_data), None)

        print(teams_data.iloc[0].to_list())
        print(len(teams_data.columns))
        print(len(teams_data.iloc[0]))

        #Create Raw Table
        cursor.execute("""
            DROP TABLE IF EXISTS raw_teams;
            CREATE TABLE raw_teams(
                team_id         INTEGER,
                team_name       VARCHAR(100),
                abbreviation    VARCHAR(10),
                team_code       VARCHAR(10),
                location_name   VARCHAR(100),
                venue_name      VARCHAR(100),
                league          VARCHAR(50),
                division        VARCHAR(50),
                first_year      VARCHAR(10),
                active          BOOLEAN,
                season          INTEGER
                       )
            """)
        
        #Clear Table for loads
        cursor.execute("TRUNCATE TABLE raw_teams")

        #Insert rows into table
        print(f"loading data into teams_raw...")
        for _, row in teams_data.iterrows():
            try:
                cursor.execute("""
                    INSERT INTO raw_teams VALUES(
                        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s       
                    )           
                """, tuple(row))
            except Exception as e:
                print(f"Error on row: {tuple(row)}")
                print(f"Error: {e}")
                break
        
        conn.commit()
        print(f"Done! {len(teams_data)} rows loaded into raw_teams")

    except Exception as e:
        print(f"Something went wrong: {e}")

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    ingest_teams()
