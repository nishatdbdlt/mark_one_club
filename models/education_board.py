from odoo import models, fields, api


class EducationBoard(models.Model):
    _name = 'dsl.club.education.board'
    _description = 'Education Board'
    _rec_name = 'name'

    name = fields.Char(required=True)
    code = fields.Char(
        string="Code",
        readonly=True,
        copy=False,
        default=lambda self: self.env['ir.sequence'].next_by_code(
            'dsl.club.education.board'
        )
    )
    note = fields.Text()
    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company
    )
    active = fields.Boolean(default=True)
