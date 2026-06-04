with source as (
    select * from public.raw_teams
),

renamed as (
    select
    team_id,
    team_name,
    abbreviation,
    team_code,
    location_name,
    venue_name,
    league,
    division,
    first_year::integer as innagural_year,
    active,
    season
    from source
)

select * from renamed