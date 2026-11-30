# Guest Escalation Webhook

A Python demo for routing urgent short-term rental messages to an operations team. It accepts fictional guest events over HTTP, checks them for lockouts, water leaks, and heating issues, then prints an alert or sends it to a Slack test channel. Alerts contain an event ID and a reason.

## Run locally

Requires Python 3.10+ and uses only the standard library.

```sh
python app.py
```

In another terminal:

```sh
curl -H "Content-Type: application/json" --data-binary "@sample-event.json" http://127.0.0.1:8000/webhook
```

On Windows PowerShell, use `curl.exe`. The sample returns an escalation with reason `lockout`. Change the message to `Thanks!` to see a non-escalated result.

## Slack test channel

Set the `SLACK_WEBHOOK_URL` environment variable to an incoming webhook for a test channel before starting the app. Leave it unset to preview notifications in the terminal. Keep the Slack URL out of Git.

## Tests

```sh
python -m unittest -v
```

## Scope

The service binds to localhost for demos with fictional events. Matching is rule-based and can miss ambiguous messages. For a live integration, add request authentication, idempotency, delivery retries, and human review for uncertain messages.
