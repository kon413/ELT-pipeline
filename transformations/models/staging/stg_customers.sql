select
    id as customer_id,
    name,
    email,
    phone,
    description,
    currency,
    livemode,
    timestamp_seconds(created) as stripe_created_at
from {{ source('stripe_raw', 'customers_raw') }}
