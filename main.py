API_URL = "https://tinyurl.com"
API_TOKEN = "5gx2rEqqAHk8Up5yyHEPw2GV3a2iYxkQN847QDQZMxDR0aFHFOFImrGwpnBB"  # Get from TinyURL -> Profile -> API

# Inside shorten():
response = await pyfetch(
    API_URL,
    method="POST",
    headers={
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    },
    body=json.dumps({"url": url, "domain": "tinyurl.com"}),
)
result = await response.json()
short_url = result.get("data", {}).get("tiny_url")
