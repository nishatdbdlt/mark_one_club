from odoo import http
from odoo.http import request


class WebsiteSubscription(http.Controller):

    @http.route("/membership/subscription", type="http", auth="user", website=True)
    def subscription_apply(self):

        partner = request.env.user.partner_id

        member = (
            request.env["dsl.club.member"]
            .sudo()
            .search([("partner_id", "=", partner.id)], limit=1)
        )

        return request.render(
            "mark_one_club.website_subscription_apply",
            {"member": member},
        )

    @http.route(
        "/membership/subscription/submit",
        type="http",
        auth="user",
        website=True,
        methods=["POST"],
    )
    def subscription_submit(self, **post):

        member = (
            request.env["dsl.club.member"].sudo().browse(int(post.get("member_id")))
        )

        if not member:
            return request.not_found()

        subscription = (
            request.env["dsl.club.subscription"]
            .sudo()
            .create(
                {
                    "member_id": member.id,
                    "months": int(post.get("months")),
                    "state": "inactive",
                }
            )
        )

        return request.redirect("/membership/profile")
