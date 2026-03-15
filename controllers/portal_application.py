from addons.portal.controllers.portal import CustomerPortal
from odoo import http
from odoo.http import request


class ClubApplicationPortal(CustomerPortal):

    # ---- Portal Home Counter ----
    def _prepare_home_portal_values(self, counters):
        values = super(ClubApplicationPortal, self)._prepare_home_portal_values(counters)

        if 'application_count' in counters:
            domain = [('partner_id', '=', request.env.user.partner_id.id)]
            values["application_count"] = request.env["dsl.club.application"].search_count(domain)
            # print(">>> PORTAL HOME VALUES CALLED")

            # values = super()._prepare_home_portal_values(counters)

            # if 'application_count' in counters:
            #     values['application_count'] = request.env[
            #         'dsl.club.application'
            #     ].sudo().search_count([
            #         ('partner_id', '=', request.env.user.partner_id.id)
            #     ])

        return values



#         values = super(PortalApplication, self)._prepare_home_portal_values(counters)
#         values['application_count'] = request.env['dsl.club.application'].search_count([])
#         return values
