with source as (
    select * from public.raw_players
),

renamed as (
    select
    player_id,
    full_name,
    first_name,
    last_name,
    birth_date::date as birth_date,
    birth_city,
    birth_country,
    height,
    weight,
    active,
    current_team,
    position,
    bat_side,
    pitch_hand,
    draft_year,
    mlb_debut_date::date as mlb_debut
    from source
)

select * from renamed