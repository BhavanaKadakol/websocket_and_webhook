import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# This in-memory list will store any webhook events received by the server.
# In a production app, you would save this data to a database (like PostgreSQL or MongoDB).
received_webhooks = []

@app.route('/')
def home():
    """Renders the simple Webhook dashboard page."""
    return render_template('index.html')

@app.route('/sender')
def sender():
    """Renders the Webhook sender page."""
    return render_template('sender.html')

@app.route('/webhook', methods=['POST'])
def webhook_receiver():
    """
    This is the Webhook Endpoint.
    External systems (like Stripe, GitHub, or our CLI script) send an HTTP POST 
    request to this URL when an event occurs.
    """
    # 1. Read the HTTP headers sent by the client/provider
    event_type = request.headers.get('X-Event-Type', 'generic.event')
    signature = request.headers.get('X-Webhook-Signature', 'none')
    
    # 2. Read the JSON payload from the request body
    payload = request.get_json(silent=True) or {}
    
    # 3. Create a log entry containing the timestamp, headers, and payload
    webhook_entry = {
        "id": len(received_webhooks) + 1,
        "received_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "event_type": event_type,
        "signature": signature,
        "payload": payload,
        "headers": {
            "Content-Type": request.headers.get('Content-Type'),
            "User-Agent": request.headers.get('User-Agent'),
            "Host": request.headers.get('Host')
        }
    }
    
    # 4. Save to our in-memory list
    received_webhooks.append(webhook_entry)
    
    # 5. Print to the terminal console so the developer can see it live
    print(f"\n=========================================")
    print(f"📥 WEBHOOK RECEIVED AT {webhook_entry['received_at']}")
    print(f"Event Type: {webhook_entry['event_type']}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print(f"=========================================\n")
    
    # 6. Respond to the event provider.
    # It is critical to return a 200 (OK) or 201 (Created) status quickly 
    # to tell the provider we received the event successfully.
    return jsonify({
        "status": "success",
        "message": "Webhook event received and recorded."
    }), 200

@app.route('/api/webhooks', methods=['GET'])
def get_webhooks():
    """
    An API endpoint for our dashboard.
    Since we don't have WebSockets in this step, our frontend webpage will 'poll'
    (send requests to) this endpoint every 2 seconds to get the list of webhooks.
    """
    return jsonify(received_webhooks)

@app.route('/api/clear', methods=['POST'])
def clear_webhooks():
    """Clear the in-memory log list."""
    global received_webhooks
    received_webhooks = []
    return jsonify({"status": "success", "message": "Logs cleared"})

if __name__ == '__main__':
    # Start the Flask development server on port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
