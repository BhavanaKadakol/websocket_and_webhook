#!/usr/bin/env python3
"""
Simple CLI Webhook Client
Simulates an external service pushing an event notification
to our webhook receiver.
"""

import sys
import json
import requests

WEBHOOK_URL = "http://localhost:5000/webhook"

def trigger(message="External script event triggered"):
    # Pre-configured payload simulating a user signup event
    payload = {
        "event": "user.signup",
        "service": "Authentication-System",
        "data": {
            "user_id": 4209,
            "username": "learning_champion",
            "email": "champion@example.com",
            "message": message
        }
    }

    headers = {
        "Content-Type": "application/json",
        "X-Event-Type": "user.signup",
        "X-Webhook-Signature": "sha256_abcdef_mock_sig"
    }

    print(f"📡 Sending HTTP POST Webhook event to: {WEBHOOK_URL}")
    print(f"Headers: {json.dumps(headers, indent=2)}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(WEBHOOK_URL, json=payload, headers=headers)
        print("-" * 50)
        print(f"Status Code Returned by Receiver: {response.status_code}")
        print(f"Response Received: {response.text}")
        if response.status_code == 200:
            print("\n🎉 SUCCESS!")
            print("The webhook hit your server successfully.")
            print("Check your browser UI dashboard at http://localhost:5000")
            print("You will see the webhook appeared in the logs via HTTP Polling!")
    except requests.exceptions.ConnectionError:
        print("\n❌ CONNECTION FAILED!")
        print("Please check if step1_webhook/server.py is running on http://localhost:5000")

if __name__ == "__main__":
    msg = "External script event triggered"
    if len(sys.argv) > 1:
        msg = " ".join(sys.argv[1:])
    trigger(msg)
