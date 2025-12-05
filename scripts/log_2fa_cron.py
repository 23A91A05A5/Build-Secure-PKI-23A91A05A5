#!/usr/bin/env python3
import os
from datetime import datetime
from totp import generate_totp_code  # Correct import

# 1️⃣ Read hex seed from /data/seed.txt
seed_file = "/data/seed.txt"
try:
    with open(seed_file, "r") as f:
        hex_seed = f.read().strip()
except FileNotFoundError:
    print(f"{datetime.utcnow():%Y-%m-%d %H:%M:%S} - Seed file not found!")
    exit(1)

# 2️⃣ Generate TOTP code
current_code = generate_totp_code(hex_seed)

# 3️⃣ Get current UTC timestamp
timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

# 4️⃣ Output to stdout (cron appends to file)
print(f"{timestamp} - 2FA Code: {current_code}")
