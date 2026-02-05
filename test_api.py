import requests
import json

# URL aur API Key
url = "http://127.0.0.1:8000/api/chat"
api_key = "sk_test_123456789"

# Fake Data (Jo Hackathon mein aayega)
payload = {
    "sessionId": "hackathon-test-001",
    "message": {
        "sender": "scammer",
        "text": "Sir your SBI account is blocked. Update KYC immediately at http://fake-link.com",
        "timestamp": 170707070
    },
    "conversationHistory": [],
    "metadata": {
        "channel": "SMS"
    }
}

headers = {
    "Content-Type": "application/json",
    "x-api-key": api_key
}

try:
    print("📨 Bhej raha hoon...")
    response = requests.post(url, json=payload, headers=headers)
    
    print(f"\n✅ Status Code: {response.status_code}")
    print("🤖 Agent Reply:")
    print(json.dumps(response.json(), indent=2))

except Exception as e:
    print(f"❌ Error: {e}")