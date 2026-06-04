with source as (
    select * from public.raw_pitching
),

renamed as (
    select
        player_id::bigint as player_id,
        player_name,
        team_name,
        season,
        games,
        games_started,
        wins,
        losses,
        saves,
        round(((split_part(innings_pitched, '.', 1)::float) +
        (split_part(innings_pitched, '.',2)::float/3))::numeric,3)
        as innings_pitched_decimal,
        hits_allowed,
        runs_allowed,
        earned_runs,
        home_runs_allowed,
        walks as walks_allowed,
        strikeouts,
        era::float as era,
        whip::float as whip,
        avg::float as avg_against
    from source
)

select * from renamed