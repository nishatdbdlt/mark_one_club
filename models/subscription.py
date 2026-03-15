from odoo import models, fields, api
from datetime import timedelta, date


class ClubSubscription(models.Model):
    _name = "dsl.club.subscription"
    _description = "Member Subscription"
    _inherit = ["portal.mixin", "mail.thread", "mail.activity.mixin"]
    _rec_name = 'subscription_id'

    subscription_id = fields.Char(
        string="Subscription ID",
        readonly=True,
        default="New",
        tracking=True,
    )

    member_id = fields.Many2one(
        "dsl.club.member",
        required=True,
        tracking=True,
    )

    membership_type_id = fields.Many2one(
        "dsl.club.member.type",
        string="Membership Type",
        related="member_id.membership_type_id",
        store=True,
        readonly=True,
    )

    monthly_fee = fields.Float(
        string="Monthly Fee",
        related="membership_type_id.subscription_fee",
        store=True,
        readonly=True
    )

    start_date = fields.Date(
        required=True,
        default=fields.Date.today,
        tracking=True,
    )

    end_date = fields.Date(
        compute="_compute_end_date",
        store=True,
        tracking=True,
    )

    months = fields.Integer(
        string="Months Paid",
        default=1,
        required=True,
    )

    amount = fields.Float(
        string="Total Amount",
        compute="_compute_amount",
        store=True,
    )

    missed_months = fields.Integer(
        string="Missed Months",
        default=0,
        tracking=True,
    )

   
    state = fields.Selection(
        [
            ("inactive", "Inactive"),
            ("active", "Active"),
            ("expired", "Expired"),
            ("cancelled", "Cancelled"),
        ],
        default="inactive",
        tracking=True,
    )

    # payment_date = fields.Date(string="Payment Date", readonly=True)

    def action_submit(self):
        for rec in self:
            rec.state = "active"

            member = rec.member_id

            member.last_subscription_end_date = rec.end_date
            member.missed_subscription_count = 0

    def mark_expired(self):
        today = fields.Date.today()
        for rec in self:
            if rec.state == "active" and rec.end_date and rec.end_date < today:
                rec.state = "expired"
    
    def check_subscription_status(self):
        today = date.today()

        subscriptions = self.search([])

        for sub in subscriptions:
            if sub.end_date and today > sub.end_date:
                # calculate month difference
                diff = (today.year - sub.end_date.year) * 12 + (
                    today.month - sub.end_date.month
                )

                sub.missed_months = max(diff, 0)

                if sub.missed_months >= 1:
                    sub.state = "expired"

                if sub.missed_months >= 3:
                    sub.member_id.state = "cancelled"
            else:
                sub.missed_months = 0

    # @api.onchange("member_id")
    # def _onchange_member_id(self):
    #     if self.member_id:
    #         self.membership_type_id = self.member_id.membership_type_id

    @api.depends("membership_type_id", "membership_type_id.subscription_fee", "months")
    def _compute_amount(self):
        for rec in self:
            if rec.membership_type_id and rec.months:
                rec.amount = rec.membership_type_id.subscription_fee * rec.months
            else:
                rec.amount = 0.0

    @api.depends("start_date", "months")
    def _compute_end_date(self):
        for rec in self:
            if rec.start_date and rec.months:
                rec.end_date = rec.start_date + timedelta(days=30 * rec.months)
            else:
                rec.end_date = False

    @api.depends("end_date")
    def _compute_missed_months(self):
        today = date.today()

        for rec in self:
            if rec.end_date and today > rec.end_date:
                diff = (today.year - rec.end_date.year) * 12 + (today.month - rec.end_date.month)
                rec.missed_months = max(diff, 0)
            else:
                rec.missed_months = 0

    @api.model
    def create(self, vals):
        if vals.get("subscription_id", "New") == "New":
            vals["subscription_id"] = (
                self.env["ir.sequence"].next_by_code("dsl.club.subscription") or "New"
            )
        return super().create(vals)

    # def action_pay_subscription(self):
    #     for rec in self:
    #         # Generate Subscription ID
    #         if rec.subscription_id == "New":
    #             rec.subscription_id = self.env["ir.sequence"].next_by_code(
    #                 "dsl.club.subscription"
    #             )

    #         rec.state = "active"
    #         rec.payment_date = fields.Date.today()
