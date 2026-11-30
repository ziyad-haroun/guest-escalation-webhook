import unittest

from app import route


class RoutingTests(unittest.TestCase):
    def test_lockout_notifies_without_forwarding_guest_message(self):
        alerts = []
        result = route(
            {"event_id": "demo-101", "message": "I'm locked out. My name is Alex."},
            alerts.append,
        )
        self.assertEqual(result["reason"], "lockout")
        self.assertEqual(alerts, ["Guest escalation: lockout (event demo-101)"])

    def test_acknowledgment_does_not_notify(self):
        alerts = []
        result = route({"event_id": "demo-102", "message": "Thanks!"}, alerts.append)
        self.assertFalse(result["escalated"])
        self.assertEqual(alerts, [])

    def test_missing_message_is_rejected(self):
        with self.assertRaises(ValueError):
            route({"event_id": "demo-103"}, self.fail)

    def test_event_id_with_slack_markup_is_rejected(self):
        with self.assertRaises(ValueError):
            route({"event_id": "<!channel>", "message": "No heat"}, self.fail)


if __name__ == "__main__":
    unittest.main()
