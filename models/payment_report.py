from odoo import models, fields, api


class ClubPaymentReport(models.Model):
    _name = "dsl.club.payment.report"
    _description = "Member Payment Report"
    _order = "member_id"

    member_id = fields.Many2one("dsl.club.member", string="Member ID")
    member_name = fields.Char(string="Name")
    member_type = fields.Char(string="Member Type")

    registration_amount = fields.Float(string="Total Registration Amount")
    subscription_amount = fields.Float(string="Total Subscription Amount")
    paid = fields.Float(string="Total Subscription Paid")
    due = fields.Float(string="Total Subscription Due")