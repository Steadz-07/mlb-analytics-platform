with source as (
    select * from public.raw_fielding
),

renamed as (
    select
    player_id,
    player_name,
    team_name,
    season,
    games_played,
    games_started,
    round(((split_part(innings,'.',1)::float) + (split_part(innings,'.',2)::float/3))::numeric, 3) as innings_decimal,
    putouts,
    assists,
    errors,
    chances,
    double_plays,
    triple_plays,
    throwing_errors,
    round(fielding_pct::numeric,3) as fielding_pct,
    round(range_factor_per_game::numeric,3) as range_factor_game,
    round(range_factor_per_9inn ::numeric,3) as range_factor_9inn
    from source
    )

select * from renamed