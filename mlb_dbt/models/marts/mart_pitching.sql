with joined as (
    select
    p.player_id,
    pl.full_name,
    pl.position,
    pl.birth_country,
    pl.pitch_hand,
    p.team_name,
    p.season,
    p.games,
    p.games_started,
    p.wins,
    p.losses,
    p.saves,
    p.innings_pitched_decimal,
    p.hits_allowed,
    p.runs_allowed,
    p.earned_runs,
    p.home_runs_allowed,
    p.walks_allowed,
    p.strikeouts,
    p.era,
    p.whip,
    p.avg_against

    from stg_pitching p
    left join stg_players pl on p.player_id = pl.player_id
),

regular_stats as (
    select
    *,
    round((hits_allowed::float / nullif(innings_pitched_decimal,0)*9)::numeric,3) as hits_per_9inn,
    round((strikeouts::float / nullif(innings_pitched_decimal,0)*9)::numeric,3) as strikeouts_per_9inn,
    round((walks_allowed::float / nullif(innings_pitched_decimal,0)*9)::numeric,3) as walks_per_9inn

    from joined
)
select * from regular_stats