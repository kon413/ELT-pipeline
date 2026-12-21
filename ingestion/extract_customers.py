import json
import os
from pathlib import Path

import stripe
from dotenv import load_dotenv


load_dotenv()

stripe.api_key = os.getenv("STRIPE_API_KEY")
if not stripe.api_key:
    raise RuntimeError("STRIPE_API_KEY is missing from the .env file")


def extract_customers():
    """Download Stripe test-mode customers and save them as JSONL."""
    project_root = Path(__file__).resolve().parent.parent
    output_file = project_root / "data" / "landing" / "customers.jsonl"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    customer_count = 0

    with output_file.open("w", encoding="utf-8") as file:
        customers = stripe.Customer.list(limit=100)

        while True:
            for customer in customers.data:
                customer_data = customer.to_dict(for_json=True)
                customer_data["metadata"] = json.dumps(customer_data.get("metadata", {}))
                file.write(json.dumps(customer_data) + "\n")
                customer_count += 1

            if not customers.has_more:
                break

            customers = stripe.Customer.list(
                limit=100,
                starting_after=customers.data[-1]["id"],
            )

    return customer_count


if __name__ == "__main__":
    count = extract_customers()
    print(f"Extracted {count} customers")