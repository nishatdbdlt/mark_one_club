from odoo import fields, models

class ClubMemberType(models.Model):
    _name = "dsl.club.member.type"
    _description = "DSL Club Membership Type"
    _order = 'name'

    name = fields.Char(string="Membership Type", required=True)
    registration_fee = fields.Float(string="Registration Fee", required=True)
    subscription_fee = fields.Float(string="Subscription Fee", required=True)
    duration_days = fields.Integer(string='Duration (Days)', required=True)
    active = fields.Boolean(string="Active", default=True)