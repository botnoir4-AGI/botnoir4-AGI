import requests

# The Pollinations legacy text API is being deprecated for authenticated users.
# Migrating to the new service at https://enter.pollinations.ai is recommended for better performance and access to all the latest models.
# This script gathers initial OSINT on the new API endpoint.

NEW_POLLINATIONS_API_URL = "https://enter.pollinations.ai"

print(f"Attempting to gather information from the new Pollinations API endpoint: {NEW_POLLINATIONS_API_URL}")

try:
    response = requests.get(NEW_POLLINATIONS_API_URL, timeout=10)
    response.raise_for_status()  # Raise HTTPError for bad responses (4xx or 5xx)

    print(f"Successfully connected to {NEW_POLLINATIONS_API_URL}")
    print(f"HTTP Status Code: {response.status_code}")

    # Display a snippet of the response content to get an initial understanding
    content_snippet = response.text[:500]  # Get first 500 characters
    print("\n--- Response Content Snippet (first 500 chars) ---")
    print(content_snippet)
    print("--------------------------------------------------")

except requests.exceptions.HTTPError as http_err:
    print(f"HTTP error occurred while accessing {NEW_POLLINATIONS_API_URL}: {http_err}")
    print(f"Status Code: {http_err.response.status_code}")
except requests.exceptions.ConnectionError as conn_err:
    print(f"Connection error occurred while accessing {NEW_POLLINATIONS_API_URL}: {conn_err}")
except requests.exceptions.Timeout as timeout_err:
    print(f"Timeout error occurred while accessing {NEW_POLLINATIONS_API_URL}: {timeout_err}")
except requests.exceptions.RequestException as req_err:
    print(f"An unexpected error occurred while accessing {NEW_POLLINATIONS_API_URL}: {req_err}")
except Exception as e:
    print(f"An unknown error occurred: {e}")

print("\nOSINT gathering complete for Pollinations API migration preparation.")