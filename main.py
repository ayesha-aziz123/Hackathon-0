import os
import requests
import base64
import hashlib
import secrets
from requests_oauthlib import OAuth2Session
from dotenv import load_dotenv
import webbrowser

# ---- LOCALHOST HTTP fix for testing ----
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"  # ONLY for testing

load_dotenv()

CLIENT_ID = os.getenv("TWITTER_CLIENT_ID")
CLIENT_SECRET = os.getenv("TWITTER_CLIENT_SECRET")
REDIRECT_URI = os.getenv("TWITTER_REDIRECT_URI")

AUTH_URL = "https://twitter.com/i/oauth2/authorize"
TOKEN_URL = "https://api.x.com/2/oauth2/token"

SCOPES = ["tweet.read", "tweet.write", "users.read", "offline.access"]

# ---- PKCE generate ----
code_verifier = secrets.token_urlsafe(64)
code_challenge = base64.urlsafe_b64encode(
    hashlib.sha256(code_verifier.encode()).digest()
).rstrip(b"=").decode("utf-8")

# ---- OAuth session ----
oauth = OAuth2Session(
    CLIENT_ID,
    redirect_uri=REDIRECT_URI,
    scope=SCOPES
)

authorization_url, state = oauth.authorization_url(
    AUTH_URL,
    code_challenge=code_challenge,
    code_challenge_method="S256"
)

# ---- Auto open browser ----
print("🔗 Browser open ho raha hai, login aur authorize karo app ko...")
webbrowser.open(authorization_url)

# ---- Ask user for redirect URL (still needed for PKCE) ----
redirect_response = input("\nBrowser me redirect URL paste karo yahan:\n").strip()

# ---- Fetch token ----
token = oauth.fetch_token(
    TOKEN_URL,
    authorization_response=redirect_response,
    client_secret=CLIENT_SECRET,
    code_verifier=code_verifier
)

access_token = token["access_token"]
print("\n✅ Access Token mil gaya!")

# ---- Short auto tweet ----
tweet_text = "🚀 Test post from Python script!"

response = requests.post(
    "https://api.x.com/2/tweets",
    headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"},
    json={"text": tweet_text}
)

print("\nStatus Code:", response.status_code)
print("Response:", response.json())
