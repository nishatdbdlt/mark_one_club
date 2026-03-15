from odoo import models, fields, api


class ClubPayment(models.Model):
    _name = "dsl.club.payment"
    _description = "Member Payment"
    _inherit = ["portal.mixin", "mail.thread", "mail.activity.mixin"]
    _rec_name = "payment_id"

    payment_id = fields.Char(
        string="Payment ID",
        readonly=True,
        default="New",
        tracking=True,
    )

    amount = fields.Float(string="Paid Amount")

    name = fields.Many2one(
        "dsl.club.application",
        string="Application ID",
        required=True,
        tracking=True,
    )

    applicant_name = fields.Char(
        string="Applicant Name",
        related="name.applicant_name",
        store=True,
        readonly=True,
    )

    membership_type_id = fields.Many2one(
        "dsl.club.member.type",
        string="Membership Type",
        related="name.membership_type_id",
        store=True,
        readonly=True,
    )

    registration_fee = fields.Float(
        string="Registration Fee",
        related="name.membership_type_id.registration_fee",
        store=True,
        readonly=True,
    )

    payment_method = fields.Selection(
        [
            ("cash", "Cash"),
            ("bank", "Bank Transfer"),
            ("mobile", "Mobile Banking"),
        ],
        string="Payment Method",
        # required=True,
        tracking=True,
    )

    reference = fields.Char(
        string="Transaction Reference",
        help="Bank slip / Mobile Txn ID / Manual reference",
    )

    payment_date = fields.Date(
        default=fields.Date.today,
        required=True,
    )
    
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("paid", "Paid"),
        ],
        default="draft",
        tracking=True
    )

    def action_pay(self):
        for rec in self:
            rec.state = "paid"

            rec.name.payment_id = rec.id
            rec.name.state = "paid"

    @api.model
    def create(self, vals):
        if vals.get("payment_id", "New") == "New":
            vals["payment_id"] = (
                self.env["ir.sequence"].next_by_code("dsl.club.payment") or "New"
            )
        return super().create(vals)
    
    # @api.onchange("member_id")
    # def _onchange_member_id(self):
    #     if self.member_id:
    #         self.membership_type_id = self.member_id.membership_type_id