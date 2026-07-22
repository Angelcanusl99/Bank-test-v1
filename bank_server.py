# ==============================================================================
# PROJECT: BANKING API V1 (BACKEND)
# DESCRIPTION: Local FastAPI server with SQLite database to manage
# CRUD (Create, Read, Update, Delete) operations for digital wallets.
# ==============================================================================

import sqlite3
from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel

# Initialize the FastAPI application
app = FastAPI(title="Digital Bank API")

# Configuration Constants
API_KEY_SECRET = "DEV-BANK-2026"  # Security key (Simulating an Auth Token)
DB_NAME = "digital_bank.db"       # Database filename

# ==============================================================================
# 1. DATA MODELS (PYDANTIC)
# These models ensure that incoming data meets strict type requirements.
# ==============================================================================


class NewWallet(BaseModel):
    id_wallet: str
    title: str
    balance: float  # Forces the balance to be a decimal number


class UpdateWallet(BaseModel):
    new_balance: float

# ==============================================================================
# 2. SECURITY DEPENDENCY
# Logic to verify the API Key before allowing access to the endpoints.
# ==============================================================================


def verify_api_key(x_api_key: str = Header(...)):
    """Validates the security header; raises 401 if key is missing or wrong."""
    if x_api_key != API_KEY_SECRET:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

# ==============================================================================
# 3. DATABASE INITIALIZATION
# ==============================================================================


def prepare_vault():
    """Connects to SQLite and creates the table if it doesn't exist."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        # PRIMARY KEY prevents duplicate IDs
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS wallets (
                id_wallet TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                balance REAL NOT NULL
            )
            """
        )
        conn.commit()


# Run initialization on startup
prepare_vault()

# ==============================================================================
# 4. API ROUTES (HTTP METHODS)
# ==============================================================================

# [POST] - CREATE A NEW WALLET


@app.post("/api/wallets", status_code=201)
def create_wallet(wallet: NewWallet, _=Depends(verify_api_key)):
    """Injects new wallet data into the database."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO wallets (id_wallet, title, balance) VALUES (?, ?, ?)",
                (wallet.id_wallet, wallet.title, wallet.balance)
            )
            conn.commit()
        return {"status": "ok", "message": f"Wallet {wallet.id_wallet} created successfully."}

    except sqlite3.IntegrityError:
        # Triggers if the client sends an id_wallet that already exists in the DB
        raise HTTPException(
            status_code=400, detail="Error: Wallet with this ID already exists."
        )

# [PUT] - UPDATE BALANCE


@app.put("/api/wallets/{id_wallet}")
def modify_balance(id_wallet: str, data: UpdateWallet, _=Depends(verify_api_key)):
    """Updates the balance of an existing wallet."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE wallets SET balance = ? WHERE id_wallet = ?",
            (data.new_balance, id_wallet)
        )
        conn.commit()

        # Check if any row was actually modified
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Wallet not found.")

    return {"status": "ok", "message": f"Balance of {id_wallet} updated to {data.new_balance}"}

# [DELETE] - REMOVE ACCOUNT


@app.delete("/api/wallets/{id_wallet}")
def delete_account(id_wallet: str, _=Depends(verify_api_key)):
    """Permanently deletes a wallet from the vault."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM wallets WHERE id_wallet = ?", (id_wallet,))
        conn.commit()

        # Check if a row was actually deleted
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Wallet not found.")

    return {"status": "ok", "message": f"Wallet {id_wallet} deleted permanently."}

# [GET] - LIST ALL WALLETS (Optional addition for testing)


@app.get("/api/wallets")
def list_wallets(_=Depends(verify_api_key)):
    """Retrieves all registered wallets."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM wallets")
        rows = cursor.fetchall()
        return {"wallets": [dict(row) for row in rows]}
