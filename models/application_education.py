from odoo import models, fields


class ApplicationEducation(models.Model):
    _name = "dsl.club.application.education"
    _description = "Application Education"

    application_id = fields.Many2one(
        "dsl.club.application",
        string="Application",
        ondelete="cascade",
        required=True,
    )

    # name = fields.Char(string="Exam Name")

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
        required=True,
    )

    board_id = fields.Many2one(
        "dsl.club.education.board",
        string="Board / Institution",
        required=True,
    )

    subject = fields.Char()
    result = fields.Char()
    year = fields.Char()
