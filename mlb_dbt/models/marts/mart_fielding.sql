WITH joined AS (
    SELECT
    f.player_id,
    pl.full_name,
    pl.position,
    pl.birth_country,
    pl.pitch_hand as throwing_hand,
    f.team_name,
    f.season,
    f.games_played,
    f.games_started,
    f.innings_decimal,
    f.putouts,
    f.assists,
    f.errors,
    f.chances,
    f.double_plays,
    f.triple_plays,
    f.throwing_errors,
    f.fielding_pct,
    f.range_factor_game,
    f.range_factor_9inn

    FROM stg_fielding f
    LEFT JOIN stg_players pl
    ON pl.player_id = f.player_id
),

regular_stats AS (
    SELECT
    *,
    round((errors::float / nullif(games_played, 0))::numeric,3) AS errors_per_game,
    round((putouts::float / nullif(games_played, 0))::numeric,3) AS putouts_per_game,
    round((assists::float / nullif(games_played, 0))::numeric,3) AS assists_per_game

    FROM joined
)
SELECT * FROM regular_stats