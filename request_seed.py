import requests
import json

STUDENT_ID = "23A91A05A5"
GITHUB_REPO_URL = "https://github.com/23A91A05A5/Build-Secure-PKI-23A91A05A5.git"
API_URL = "https://eajeyq4r3zljoq4rpovy2nthda0vtjqf.lambda-url.ap-south-1.on.aws"

def request_seed(student_id, github_repo_url, api_url):
    with open("student_public.pem", "r") as f:
        public_key = f.read().strip()  # keep real line breaks

    payload = {
        "student_id": student_id,
        "github_repo_url": github_repo_url,
        "public_key": public_key  # do not replace newlines
    }

    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(api_url, headers=headers, data=json.dumps(payload), timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("status") == "success":
            with open("encrypted_seed.txt", "w") as f:
                f.write(data.get("encrypted_seed"))
            print("Encrypted seed saved to encrypted_seed.txt")
        else:
            print("API returned error:", data)

    except requests.RequestException as e:
        print("HTTP Request failed:", e)

if __name__ == "__main__":
    request_seed(STUDENT_ID, GITHUB_REPO_URL, API_URL)
