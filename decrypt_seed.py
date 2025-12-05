import base64
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding

# Path to your private key
PRIVATE_KEY_FILE = "student_private.pem"

# Path to the encrypted seed
ENCRYPTED_SEED_FILE = "encrypted_seed.txt"

# Path to store decrypted seed
OUTPUT_SEED_FILE = "data/seed.txt"

def load_private_key(file_path):
    """Load RSA private key from PEM file"""
    with open(file_path, "rb") as f:
        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None
        )
    return private_key

def decrypt_seed(encrypted_seed_b64: str, private_key) -> str:
    """Decrypt base64-encoded seed using RSA/OAEP with SHA-256"""
    
    # 1. Base64 decode
    encrypted_bytes = base64.b64decode(encrypted_seed_b64)
    
    # 2. RSA/OAEP decryption
    decrypted_bytes = private_key.decrypt(
        encrypted_bytes,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    
    # 3. Decode to UTF-8 string
    decrypted_hex = decrypted_bytes.decode("utf-8")
    
    # 4. Validate: must be 64-character hex string
    if len(decrypted_hex) != 64:
        raise ValueError("Decrypted seed length is not 64 characters")
    if not all(c in "0123456789abcdef" for c in decrypted_hex.lower()):
        raise ValueError("Decrypted seed contains invalid characters")
    
    return decrypted_hex

def main():
    # Load private key
    private_key = load_private_key(PRIVATE_KEY_FILE)
    
    # Read encrypted seed
    with open(ENCRYPTED_SEED_FILE, "r") as f:
        encrypted_seed_b64 = f.read().strip()
    
    # Decrypt
    seed_hex = decrypt_seed(encrypted_seed_b64, private_key)
    print("Decrypted seed:", seed_hex)
    
    # Ensure output folder exists
    import os
    os.makedirs(os.path.dirname(OUTPUT_SEED_FILE), exist_ok=True)
    
    # Save decrypted seed
    with open(OUTPUT_SEED_FILE, "w") as f:
        f.write(seed_hex)
    
    print(f"Seed saved to {OUTPUT_SEED_FILE}")

if __name__ == "__main__":
    main()
