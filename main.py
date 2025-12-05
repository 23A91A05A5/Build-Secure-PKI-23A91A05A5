from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
from decrypt_seed import decrypt_seed, load_private_key
from totp import generate_totp_code, verify_totp_code
import time

app = FastAPI()

DATA_DIR = "data"
SEED_FILE = os.path.join(DATA_DIR, "seed.txt")
PRIVATE_KEY_FILE = "student_private.pem"

# -------------------- Request Models --------------------
class DecryptSeedRequest(BaseModel):
    encrypted_seed: str

class Verify2FARequest(BaseModel):
    code: str

# -------------------- Endpoint 1: POST /decrypt-seed --------------------
@app.post("/decrypt-seed")
def decrypt_seed_endpoint(request: DecryptSeedRequest):
    try:
        private_key = load_private_key(PRIVATE_KEY_FILE)
        decrypted_seed = decrypt_seed(request.encrypted_seed, private_key)

        # Save decrypted hex seed
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(SEED_FILE, "w") as f:
            f.write(decrypted_seed)

        return {"status": "ok"}
    except Exception:
        raise HTTPException(status_code=500, detail="Decryption failed")

# -------------------- Endpoint 2: GET /generate-2fa --------------------
@app.get("/generate-2fa")
def generate_2fa_endpoint():
    if not os.path.exists(SEED_FILE):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
    try:
        with open(SEED_FILE, "r") as f:
            hex_seed = f.read().strip()

        code = generate_totp_code(hex_seed)
        # Calculate remaining seconds in current period
        valid_for = 30 - (int(time.time()) % 30)

        return {"code": code, "valid_for": valid_for}
    except Exception:
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")

# -------------------- Endpoint 3: POST /verify-2fa --------------------
@app.post("/verify-2fa")
def verify_2fa_endpoint(request: Verify2FARequest):
    if not request.code:
        raise HTTPException(status_code=400, detail="Missing code")
    if not os.path.exists(SEED_FILE):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
    try:
        with open(SEED_FILE, "r") as f:
            hex_seed = f.read().strip()

        is_valid = verify_totp_code(hex_seed, request.code, valid_window=1)
        return {"valid": is_valid}
    except Exception:
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
