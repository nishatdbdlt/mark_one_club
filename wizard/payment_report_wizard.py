from odoo import models, fields


class PaymentReportWizard(models.TransientModel):
    _name = "dsl.club.payment.report.wizard"
    _description = "Member Payment Report Wizard"

    from_date = fields.Date("From Date")
    to_date = fields.Date("To Date")

    membership_type_ids = fields.Many2many("dsl.club.member.type", string="Member Type")
    member_ids = fields.Many2many("dsl.club.member", string="Members")

    def action_generate_report(self):
        Payment = self.env["dsl.club.payment"]
        Report = self.env["dsl.club.payment.report"]
        Subscription = self.env["dsl.club.subscription"]
        Member = self.env["dsl.club.member"]

        # Clear old data
        Report.search([]).unlink()

        member_domain = []

        if self.member_ids:
            member_domain.append(("id", "in", self.member_ids.ids))
        elif self.membership_type_ids:
            member_domain.append(("membership_type_id", "in", self.membership_type_ids.ids))

        members = Member.search(member_domain)
        
        for member in members:
            # REGISTRATION
            registration_amount = member.membership_type_id.registration_fee or 0.0

            if self.from_date or self.to_date:
                member_date = member.create_date.date()

                if self.from_date and member_date < self.from_date:
                    registration_amount = 0.0

                if self.to_date and member_date > self.to_date:
                    registration_amount = 0.0

            # SUBSCRIPTIONS
            subscription_domain = [
                ("member_id", "=", member.id)
            ]

            if self.from_date:
                subscription_domain.append(("start_date", ">=", self.from_date))
            if self.to_date:
                subscription_domain.append(("start_date", "<=", self.to_date))

            subscriptions = Subscription.search(subscription_domain)

            subscription_amount = sum(sub.amount for sub in subscriptions)

            paid = sum(sub.amount for sub in subscriptions if sub.state in ("active", "expired"))

            due = subscription_amount - paid

            Report.create({
                "member_id": member.id,
                "member_name": member.member_name,
                "member_type": member.membership_type_id.name,
                "registration_amount": registration_amount,
                "subscription_amount": subscription_amount,
                "paid": paid,
                "due": due,
            })

        report_records = self.env["dsl.club.payment.report"].search([])

        return self.env.ref(
            "mark_one_club.action_payment_report_pdf"
        ).report_action(report_records)
