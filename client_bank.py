# ==============================================================================
# PROJECT: BANKING API V1 (CLIENT)
# DESCRIPTION: Interaction script (client) that communicates with the web server
# via HTTP requests to create, update, and delete wallets.
# ==============================================================================

# 1. TOOL IMPORTATION
# requests: The industry-standard library for sending messages (GET, POST, etc.) over the internet.
import requests

# ==============================================================================
# 2. GLOBAL CONFIGURATION (THE MAP AND THE KEY)
# ==============================================================================
# URL_BASE: The main address where our local server is listening.
URL_BASE = "http://127.0.0.1:8000/api/wallets"
# HEADERS: Hidden data traveling in the message "envelope".
# Here we send the key to pass the server's security gatekeeper.
HEADERS = {"x-api-key": "DEV-BANK-2026"}

# ==============================================================================
# 3. INTERACTION FUNCTIONS (MODULARITY)
# Each function is an independent tool that performs a single task.
# ==============================================================================


def create_wallet(wallet_id, title, balance):
    print(f"\n[POST] Creating wallet: {wallet_id}...")
    # payload: The data dictionary (JSON) the server expects to receive (NewWallet model)
    payload = {
        "id_wallet": wallet_id,
        "title": title,
        "balance": balance
    }
    # try/except: Our anti-crash shield. If the server is offline, the code won't crash.
    try:
        response = requests.post(URL_BASE, headers=HEADERS, json=payload)
        display_response(response)
        # Returns True only if the server responded with an "OK" status (200 or 201)
        return response.status_code in [200, 201]
    except Exception as e:
        print(f"Connection Error: {e}")


def update_balance(wallet_id, new_balance):
    print(f"\n[PUT] Updating balance for: {wallet_id} to {new_balance}...")
    # Dynamic URL construction: Targeting the specific client path exactly
    # Example: http://127.0.0.1:8000/api/wallets/WALLET-X99
    url = f"{URL_BASE}/{wallet_id}"
    # payload: The dictionary that matches the server's UpdateWallet model
    payload = {"new_balance": new_balance}
    try:
        response = requests.put(url, headers=HEADERS, json=payload)
        display_response(response)
    except Exception as e:
        print(f"Connection Error: {e}")


def delete_wallet(wallet_id):
    print(f"\n[DELETE] Deleting wallet: {wallet_id}...")
    url = f"{URL_BASE}/{wallet_id}"
    # Note: The DELETE method does not require a 'json=payload', only the URL and the key.
    try:
        response = requests.delete(url, headers=HEADERS)
        display_response(response)
    except Exception as e:
        print(f"Connection Error: {e}")

# ==============================================================================
# 4. AUXILIARY TOOLS (DRY PRINCIPLE: Don't Repeat Yourself)
# ==============================================================================


def display_response(response):
    print(f"Status Code: {response.status_code}")
    # Attempts to translate the response into JSON format (readable text)
    try:
        print("Response:", response.json())
    except:
        # If the server did not return a JSON, notify instead of crashing
        print("Response: (No JSON response)")


# ==============================================================================
# 5. CONTROL ROOM (ENTRY POINT)
# The code above consists only of definitions. Nothing runs until reaching here.
# ==============================================================================

if __name__ == "__main__":
    # Define the Test ID to avoid typing it multiple times
    ID_TEST = "WALLET-X99"

    # Conditional logic: If the wallet is created successfully, proceed with the following operations
    if create_wallet(ID_TEST, "Antonio", 500.00):
        update_balance(ID_TEST, 2500.50)
        # You can comment out the line below using '#' to verify that data is saved
        delete_wallet(ID_TEST)
