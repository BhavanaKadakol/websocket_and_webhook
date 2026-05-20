import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO

app = Flask(__name__)
# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory list to store webhooks
received_webhooks = []

@app.route('/')
def home():
    """Renders the Webhook receiver dashboard page."""
    return render_template('index.html')

@app.route('/sender')
def sender():
    """Renders the Webhook sender simulator page."""
    return render_template('sender.html')

@app.route('/webhook', methods=['POST'])
def webhook_receiver():
    """
    Webhook Endpoint.
    When a POST request hits here, we save it and INSTANTLY push 
    the new data to the browser via WebSockets!
    """
    event_type = request.headers.get('X-Event-Type', 'generic.event')
    signature = request.headers.get('X-Webhook-Signature', 'none')
    payload = request.get_json(silent=True) or {}
    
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
    
    received_webhooks.append(webhook_entry)
    
    print(f"\n=========================================")
    print(f"📥 WEBHOOK RECEIVED AT {webhook_entry['received_at']}")
    print(f"Event Type: {webhook_entry['event_type']}")
    print(f"=========================================\n")
    
    # === THE MAGIC HAPPENS HERE ===
    # Push the new webhook data directly to all connected browsers!
    socketio.emit('new_webhook', webhook_entry)
    
    return jsonify({"status": "success", "message": "Webhook received"}), 200

@app.route('/api/webhooks', methods=['GET'])
def get_webhooks():
    """Used only once when the page first loads to get history."""
    return jsonify(received_webhooks)

@app.route('/api/clear', methods=['POST'])
def clear_webhooks():
    """Clear logs and tell all connected browsers to clear their screens."""
    global received_webhooks
    received_webhooks = []
    
    # Broadcast clear event to browsers
    socketio.emit('clear_webhooks')
    
    return jsonify({"status": "success"})

if __name__ == '__main__':
    # We use socketio.run instead of app.run for WebSockets
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
