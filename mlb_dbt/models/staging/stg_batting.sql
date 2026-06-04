with source as (
    select * from public.raw_batting
),

renamed as (
    select
    player_id,
    player_name,
    team_name,
    season,
    games,
    at_bats,
    runs,
    hits,
    doubles,
    triples,
    home_runs,
    rbi,
    stolen_bases,
    caught_stealing,
    walks,
    strikeouts,
    round(avg::numeric, 3) as batting_avg,
    round(obp::numeric, 3) as on_base_pct,
    round(slg::numeric, 3) as slugging,
    round(ops::numeric, 3) as on_base_plus_slugging
    from source

)

select * from renamed