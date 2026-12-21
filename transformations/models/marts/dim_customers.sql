select
    customer_id,
    coalesce(nullif(trim(name), ''), 'Unknown') as customer_name,
    email,
    phone,
    description,
    currency,
    livemode,
    stripe_created_at
from {{ ref('stg_customers') }}
