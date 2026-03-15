from odoo import models, fields, api
from datetime import timedelta


class Member(models.Model):
    _name = "dsl.club.member"
    _description = "Club Member"
    _inherit = ["portal.mixin", "mail.thread", "mail.activity.mixin"]

    # CORE IDENTITY
    name = fields.Char(
        string="Membership ID", 
        required=True, 
        readonly=True, 
        tracking=True
    )

    member_name = fields.Char(
        string="Member Name", 
        required=True, 
        tracking=True
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Member (Portal User)",
        required=True,
        ondelete="cascade",
    )

    mobile = fields.Char(string="Mobile Number", tracking=True)
    email = fields.Char(string="Email Address")
    image = fields.Image(
        string="Member Photo",
        max_width=1920,
        max_height=1920
    )

    gender = fields.Selection([("male", "Male"), ("female", "Female")], string="Gender")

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

    date_of_birth = fields.Date(string="Date of Birth")
    note = fields.Text(string="Note")

    education_ids = fields.One2many(
        "dsl.club.member.education",
        "member_id",
        string="Education History"
    )

    # STATUS
    state = fields.Selection(
        [("active", "Active"), ("inactive", "Inactive"), ("cancelled", "Cancelled")],
        default="active",
        tracking=True,
        readonly=True,
    )

    state = fields.Selection(
        [("active", "Active"), ("inactive", "Inactive"), ("cancelled", "Cancelled")],
        default="active",
        tracking=True,
        readonly=True,
    )

    def action_set_active(self):
        self.ensure_one()
        self.write({'state': 'active'})

    def action_set_inactive(self):
        self.ensure_one()
        self.write({'state': 'inactive'})

    def action_cancel(self):
        self.ensure_one()
        self.write({'state': 'cancelled'})

    # MEMBERSHIP INFO
    membership_type_id = fields.Many2one(
        "dsl.club.member.type", 
        string="Membership Type", 
        required=True, 
        tracking=True
    )

    application_id = fields.Many2one(
        "dsl.club.application",
        string="Application ID"
    )

    start_date = fields.Date(
        string="Start Date", default=fields.Date.today, required=True
    )

    end_date = fields.Date(string="End Date", compute="_compute_end_date", store=True)

    @api.depends("start_date", "membership_type_id")
    def _compute_end_date(self):
        for rec in self:
            if rec.start_date and rec.membership_type_id:
                rec.end_date = rec.start_date + timedelta(days=30)
            else:
                rec.end_date = False

    # PAYMENTS (READ ONLY)
    move_ids = fields.Many2many("account.move", string="Payments", readonly=True)

    total_paid = fields.Float(compute="_compute_payment")

    def _compute_payment(self):
        for rec in self:
            paid = sum(
                move.amount_total
                for move in rec.move_ids
                if move.state == "posted"
            )

            rec.total_paid = paid
            rec.total_payable = paid
            rec.total_due = 0.0

    # SUBSCRIPTION
    subscription_ids = fields.One2many(
        "dsl.club.subscription",
        "member_id",
        string="Subscriptions",
        readonly=True,
    )

    last_subscription_end_date = fields.Date(
        string="Last Subscription End Date"
    )

    missed_subscription_count = fields.Integer(
        string="Missed Subscription Count",
        default=0
    )

    # @api.depends("subscription_ids.end_date")
    # def _compute_subscription_status(self):
    #     today = fields.Date.today()

    #     for member in self:
    #         latest = max(
    #             member.subscription_ids.mapped("end_date"),
    #             default=False
    #         )

    #         member.subscription_end_date = latest

    #         if latest and latest < today:
    #             diff = (today - latest).days
    #             member.missed_months = diff // 30
    #         else:
    #             member.missed_months = 0

    #         if member.missed_months >= 3:
    #             member.state = "cancelled"
