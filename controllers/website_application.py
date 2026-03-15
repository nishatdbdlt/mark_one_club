from odoo import http
from odoo.http import request
import base64

uploaded_file = request.httprequest.files.get("image")
image_base64 = False
if uploaded_file:
    image_base64 = base64.b64encode(uploaded_file.read())

class WebsiteMembershipApplication(http.Controller):

    @http.route("/membership/apply", type="http", auth="user", website=True)
    def membership_apply(self, **kw):
        membership_types = request.env["dsl.club.member.type"].sudo().search([
        ])
        education_boards = request.env["dsl.club.education.board"].sudo().search([
        ])

        return request.render(
            "mark_one_club.membership_apply_form",
            {
                "membership_types": membership_types,
                "education_boards": education_boards,
            },
        )

    @http.route(
        "/membership/apply/submit",
        type="http",
        auth="user",
        website=True,
        methods=["POST"],
    )
    def membership_apply_submit(self, **post):

        user = request.env.user if request.env.user._is_public() is False else None
        partner = user.partner_id if user else None

        uploaded_file = request.httprequest.files.get("image")
        image_base64 = uploaded_file and base64.b64encode(uploaded_file.read())

        application = request.env["dsl.club.application"].sudo().create({
            "partner_id": partner.id if partner else False,
            "applicant_name": post.get("applicant_name"),
            "email": post.get("email"),
            "mobile": post.get("mobile"),
            "image": image_base64,
            "date_of_birth": post.get("date_of_birth"),
            "gender": post.get("gender"),
            "blood_group": post.get("blood_group"),
            "membership_type_id": int(post.get("membership_type_id")),
            "state": "submitted",
            "application_source": "online",
        })

        # Create education line
        request.env["dsl.club.application.education"].sudo().create({
            "application_id": application.id,
            "type": post.get("edu_type_1"),
            "board_id": int(post.get("edu_board_1")),
            "subject": post.get("edu_subject_1"),
            "result": post.get("edu_result_1"),
            "year": post.get("edu_year_1"),
        })

        return request.render(
            "mark_one_club.application_success",
            {"application": application},
        )
