from odoo import fields


def check_subscription_status(self):
    today = fields.Date.today()

    subscriptions = self.search(
        [
            ("state", "=", "active"),
            ("end_date", "<", today),
        ]
    )

    for sub in subscriptions:
        sub.state = "expired"
        sub.missed_months += 1

        # Cancel member if missed 3 times
        if sub.missed_months >= 3:
            sub.member_id.state = "cancelled"
            sub.state = "cancelled"
