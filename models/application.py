from odoo import models, fields, api
from odoo.exceptions import UserError


class ClubApplication(models.Model):
    _name = "dsl.club.application"
    _inherit = ["portal.mixin", "mail.thread", "mail.activity.mixin"]
    _description = "Membership Application"

    name = fields.Char(
        string="Application ID", required=True, readonly=True, default="New"
    )

    applicant_name = fields.Char(required=True, tracking=True)

    partner_id = fields.Many2one(
        "res.partner",
        string="Applicant",
        required=True,
        tracking=True,
    )

    image = fields.Image(
        string="Applicant Photo",
        # max_width=1920,
        # max_height=1920
    )
    mobile = fields.Char(tracking=True)
    email = fields.Char()
    date_of_birth = fields.Date(string="Date of Birth")
    gender = fields.Selection(
        [("male", "Male"), ("female", "Female")], string="Gender")
    blood_group = fields.Selection(
        [
            ("a+", "A+"),
            ("a-", "A-"),
            ("b+", "B+"),
            ("b-", "B-"),
            ("ab+", "AB+"),
            ("ab-", "AB-"),
            ("o+", "O+"),
            ("o-", "O-"),
        ],
        string="Blood Group",
    )

    # education_board_id = fields.Many2one(
    #     "dsl.club.education.board", string="Education Board"
    # )

    education_ids = fields.One2many(
        "dsl.club.application.education",
        "application_id",
        string="Education Information",
    )

    membership_type_id = fields.Many2one(
        "dsl.club.member.type", string="Membership Type", required=True
    )

    application_source = fields.Selection(
        [('online', 'Online'), ('offline', 'Offline')],
        default='offline',
        required=True,
        tracking=True
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("verified", "Verified"),
            ("paid", "Payment Received"),
            ("membership_assigned", "Membership Assigned"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        default="draft",
        tracking=True,
    )
    note = fields.Text(string="Note")

    payment_id = fields.Many2one(
        "dsl.club.payment",
        string="Payment",
        readonly=True
    )

    membership_no = fields.Char(string="Membership ID", readonly=True)
    member_id = fields.Many2one(
        "dsl.club.member", string="Member ID", readonly=True)

    # active = fields.Boolean(default=True)

    @api.model
    def create(self, vals):
        if vals.get("name", "New") == "New":
            vals["name"] = (
                self.env["ir.sequence"].next_by_code(
                    "dsl.club.application") or "New"
            )
        return super().create(vals)

    def action_submit(self):
        self.state = "submitted"

    def action_verify(self):
        self.state = "verified"

    def action_payment_received(self):
        if not self.payment_id or self.payment_id.state != "paid":
            raise UserError("Payment must be completed first.")
        self.state = "paid"

    def action_assign_membership(self):
        self.membership_no = self.env["ir.sequence"].next_by_code(
            "dsl.club.member")
        self.state = "membership_assigned"

    def action_ceo_approve(self):
        self.ensure_one()

        # ENSURE membership_no
        if not self.membership_no:
            self.membership_no = self.env["ir.sequence"].next_by_code(
                "dsl.club.member"
            )

        member = self.env["dsl.club.member"].create({
            "name": self.membership_no,
            "member_name": self.applicant_name,
            "partner_id": self.partner_id.id,
            "image": self.image,
            "email": self.email,
            "mobile": self.mobile,
            "date_of_birth": self.date_of_birth,
            "gender": self.gender,
            "blood_group": self.blood_group,
            "membership_type_id": self.membership_type_id.id,
            "application_id": self.id,
        })

        for edu in self.education_ids:
            self.env["dsl.club.member.education"].create({
                "member_id": member.id,
                # "name": edu.name,
                "type": edu.type,
                "board_id": edu.board_id.id,
                "subject": edu.subject,
                "result": edu.result,
                "year": edu.year,
            })

        self.member_id = member.id
        self.state = "approved"

        template = self.env.ref(
                "mark_one_club.mail_template_member_greeting",
                raise_if_not_found=False,
            )
        if template:
            template.send_mail(self.id, force_send=True)
