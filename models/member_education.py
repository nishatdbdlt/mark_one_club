from odoo import models, fields


class MemberEducation(models.Model):
    _name = "dsl.club.member.education"
    _description = "Member Education"

    # name = fields.Char(string="Degree / Exam Name")

    type = fields.Selection(
        [
            ("ssc", "SSC"),
            ("hsc", "HSC"),
            ("diploma", "Diploma"),
            ("bsc", "BSc"),
            ("masters", "Masters"),
            ("others", "Others"),
        ],
        string="Degree / Exam Name",
        required=True
    )

    board_id = fields.Many2one(
        "dsl.club.education.board",
        string="Board / Institution"
    )

    subject = fields.Char()
    result = fields.Char()
    year = fields.Char()

    member_id = fields.Many2one(
        "dsl.club.member",
        ondelete="cascade"
    )

    application_id = fields.Many2one(
        "dsl.club.application",
        ondelete="set null"
    )
