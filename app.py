"""Local webhook demo for routing fictional guest messages."""
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

RULES = {
    "lockout": r"\b(locked out|can(?:not|'t) get in|door code (?:doesn’t|doesn't) work)\b",
    "water leak": r"\b(water leak|flooding|burst pipe)\b",
    "no heat": r"\b(no heat|heat is out|heater stopped)\b",
}


def classify(message):
    for reason, pattern in RULES.items():
        if re.search(pattern, message, re.IGNORECASE):
            return reason
    return None


def route(event, notify):
    event_id = event.get("event_id") if isinstance(event, dict) else None
    message = event.get("message") if isinstance(event, dict) else None
    if not all(isinstance(value, str) and value.strip() for value in (event_id, message)):
        raise ValueError("event_id and message must be non-empty strings")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", event_id):
        raise ValueError("event_id must be 1–64 letters, digits, underscores, or hyphens")
    reason = classify(message)
    if reason:
        notify(f"Guest escalation: {reason} (event {event_id})")
    return {"event_id": event_id, "escalated": bool(reason), "reason": reason}


def make_notifier(webhook_url):
    if not webhook_url:
        return print

    def send(text):
        request = Request(
            webhook_url,
            data=json.dumps({"text": text}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=5):
            pass

    return send


class WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/webhook":
            self.reply(404, {"error": "unknown route"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                raise ValueError("request body must be between 1 and 16384 bytes")
            event = json.loads(self.rfile.read(length))
            result = route(event, self.server.notify)
        except ValueError as error:
            self.reply(400, {"error": str(error)})
        except OSError:
            self.reply(502, {"error": "notification could not be delivered"})
        else:
            self.reply(200, result)

    def reply(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), WebhookHandler) as server:
        server.notify = make_notifier(os.environ.get("SLACK_WEBHOOK_URL"))
        print("Listening on http://127.0.0.1:8000/webhook")
        server.serve_forever()
