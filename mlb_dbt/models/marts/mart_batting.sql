with joined as (
    select
    b.player_id,
    p.full_name,
    p.bat_side,
    p.position,
    p.birth_country,
    b.team_name,
    b.season,
    b.games,
    b.at_bats,
    b.runs,
    b.hits,
    b.doubles,
    b.triples,
    b.home_runs,
    b.rbi,
    b.stolen_bases,
    b.caught_stealing,
    b.walks,
    b.strikeouts,
    b.batting_avg,
    b.on_base_pct,
    b.slugging,
    b.on_base_plus_slugging

    from stg_batting b
    left join stg_players p
    on b.player_id=p.player_id
),

final as (
    select 
    *,
    round((hits::float / nullif(games,0))::numeric,3) as hits_per_game,
    round((walks::float / nullif(at_bats,0))::numeric,3) as walk_rate,
    round((strikeouts::float / nullif(at_bats,0))::numeric,3) as strikeout_rate,
    round((home_runs::float / nullif(at_bats,0))::numeric,3) as home_run_rate

    from joined

)

select * from final