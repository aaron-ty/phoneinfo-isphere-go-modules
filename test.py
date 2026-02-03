import os
import json
import requests

# Load Hasura endpoint and admin secret from environment variables
HASURA_ENDPOINT = "https://profound-seagull-24.hasura.app/v1/graphql"
HASURA_ADMIN_SECRET = "b59rB5****5Dwsh"

# GraphQL query
query = """
query ($regionCode: Int!, $number: Int!) {
    rossvyaz_rossvyaz(
        where: {
            abcdef: { _eq: $regionCode },
            phone_poolstart: { _lte: $number },
            phone_poolend: { _gte: $number }
        }
    ) {
        operator
        regions
        regioncode
    }
}
"""

variables = {
    "regionCode": 495,
    "number": 1234567
}

# Build the request payload
payload = {
    "query": query,
    "variables": variables
}

# Set headers
headers = {
    "Content-Type": "application/json",
    "X-Hasura-Admin-Secret": HASURA_ADMIN_SECRET
}

# Send the request
response = requests.post(HASURA_ENDPOINT, headers=headers, data=json.dumps(payload))

# Print status and raw response
print("Status:", response.status_code)
try:
    print("Body:", json.dumps(response.json(), indent=2))
except Exception:
    print("Body:", response.text)
