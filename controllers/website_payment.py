from odoo import http
from odoo.http import request


class WebsiteMembershipPayment(http.Controller):

    @http.route(
        "/membership/payment/<int:application_id>",
        type="http",
        auth="public",
        website=True,
    )
    def membership_payment(self, application_id, **kw):

        application = request.env["dsl.club.application"].sudo().browse(application_id)

        if not application.exists():
            return request.not_found()

        # Check existing payment
        payment = (
            request.env["dsl.club.payment"]
            .sudo()
            .search([("name", "=", application.id)], limit=1)
        )

        # Create payment if not exists
        if not payment:
            payment = (
                request.env["dsl.club.payment"]
                .sudo()
                .create(
                    {
                        "name": application.id,
                        "amount": application.membership_type_id.registration_fee,
                    }
                )
            )

        return request.render(
            "mark_one_club.website_payment_form",
            {
                "application": application,
                "payment": payment,
            },
        )

    @http.route(
        "/membership/payment/confirm/<int:payment_id>",
        type="http",
        auth="public",
        website=True,
    )
    def confirm_payment(self, payment_id, **kw):

        payment = request.env["dsl.club.payment"].sudo().browse(payment_id)

        if payment.exists():
            payment.action_pay()

        return request.redirect("/membership/profile")

    @http.route(
        "/membership/payment/submit",
        type="http",
        auth="public",
        website=True,
        methods=["POST"],
    )
    def membership_payment_submit(self, **post):

        payment = (
            request.env["dsl.club.payment"].sudo().browse(int(post.get("payment_id")))
        )

        if not payment.exists():
            return request.not_found()

        # Update payment
        payment.write(
            {
                "payment_method": post.get("payment_method"),
                "reference": post.get("reference"),
                "state": "paid",
            }
        )

        application = payment.name

        # Link payment to application
        application.write(
            {
                "payment_id": payment.id,
                "state": "paid",
            }
        )

        # SUCCESS MESSAGE
        return request.render(
            "mark_one_club.payment_success",
            {
                "payment": payment,
                "application": application,
            },
        )
