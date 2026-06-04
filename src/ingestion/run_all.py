from prefect import flow, task
from prefect.schedules import Cron
from src.ingestion.ingest_batting import ingest_batting
from src.ingestion.ingest_fielding import ingest_fielding
from src.ingestion.ingest_pitching import ingest_pitching
from src.ingestion.ingest_players import ingest_players
from src.ingestion.ingest_teams import ingest_teams

@task
def run_teams():
    ingest_teams()

@task
def run_players():
    ingest_players()

@task
def run_pitching():
    ingest_pitching()

@task
def run_batting():
    ingest_batting()

@task
def run_fielding():
    ingest_fielding()

@flow(name='mlb_ingestion_pipeline')
def run_all():
    print('starting ingestion pipeline...')

    run_teams()
    run_players()
    run_pitching()
    run_batting()
    run_fielding()

    print('pipeline loaded!')

if __name__=='__main__':
    run_all.serve(
        name='mlb-daily-pipeline',
        cron= '0 7 * * *'
        )