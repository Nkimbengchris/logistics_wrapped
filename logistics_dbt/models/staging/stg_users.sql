with source as (
    select * from {{ source('logistics', 'users') }}
),

renamed as (
    select
        user_id,
        name,
        email,
        address,
        signup_date
    from source
)

select * from renamed
