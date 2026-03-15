from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class MemberPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        """Override to add custom counters to portal home"""
        values = super()._prepare_home_portal_values(counters)
        partner = request.env.user.partner_id

        # Get member record
        member = request.env["dsl.club.member"].sudo().search(
            [("partner_id", "=", partner.id)], limit=1
        )

        # Add counts for applications
        if 'application_count' in counters:
            values['application_count'] = request.env["dsl.club.application"].sudo().search_count(
                [("partner_id", "=", partner.id)]
            )

        # Add counts for payments
        if 'payment_count' in counters:
            values['payment_count'] = request.env["dsl.club.payment"].sudo().search_count(
                [("name.partner_id", "=", partner.id)]
            )

        # Add counts for subscriptions
        if 'subscription_count' in counters:
            values['subscription_count'] = request.env["dsl.club.subscription"].sudo().search_count(
                [("member_id", "=", member.id)]
            ) if member else 0

        return values

    @http.route(['/my/home'], type='http', auth="user", website=True)
    def home(self, **kw):
        """Override home to add member data and counts"""
        partner = request.env.user.partner_id

        # Get member record
        member = request.env["dsl.club.member"].sudo().search(
            [("partner_id", "=", partner.id)], limit=1
        )

        # Calculate counts
        application_count = request.env["dsl.club.application"].sudo().search_count(
            [("partner_id", "=", partner.id)]
        )

        payment_count = request.env["dsl.club.payment"].sudo().search_count(
            [("name.partner_id", "=", partner.id)]
        )

        subscription_count = request.env["dsl.club.subscription"].sudo().search_count(
            [("member_id", "=", member.id)]
        ) if member else 0

        # Prepare values with counts
        values = self._prepare_portal_layout_values()
        values.update({
            'member': member,
            'application_count': application_count,
            'payment_count': payment_count,
            'subscription_count': subscription_count,
        })

        return request.render("portal.portal_my_home", values)

    # Route for Applications List
    @http.route(['/my/applications', '/my/applications/page/<int:page>'],
                type='http', auth="user", website=True)
    def portal_my_applications(self, page=1, sortby=None, **kw):
        partner = request.env.user.partner_id

        applications = request.env["dsl.club.application"].sudo().search(
            [("partner_id", "=", partner.id)],
            # order='application_date desc'
        )

        values = {
            'applications': applications,
            'page_name': 'application',
            'default_url': '/my/applications',
        }

        return request.render("mark_one_club.portal_my_applications", values)

    # Route for Payments List
    @http.route(['/my/payments', '/my/payments/page/<int:page>'],
                type='http', auth="user", website=True)
    def portal_my_payments(self, page=1, sortby=None, **kw):
        partner = request.env.user.partner_id

        payments = request.env["dsl.club.payment"].sudo().search(
            [("name.partner_id", "=", partner.id)],
            order='payment_date desc'
        )

        values = {
            'payments': payments,
            'page_name': 'payment',
            'default_url': '/my/payments',
        }

        return request.render("mark_one_club.portal_my_payments", values)

    # Route for Subscriptions List
    @http.route(['/my/subscriptions', '/my/subscriptions/page/<int:page>'],
                type='http', auth="user", website=True)
    def portal_my_subscriptions(self, page=1, sortby=None, **kw):
        partner = request.env.user.partner_id

        member = request.env["dsl.club.member"].sudo().search(
            [("partner_id", "=", partner.id)], limit=1
        )

        subscriptions = request.env["dsl.club.subscription"].sudo().search(
            [("member_id", "=", member.id)],
            order='start_date desc'
        ) if member else request.env["dsl.club.subscription"].sudo()

        values = {
            'subscriptions': subscriptions,
            'member': member,
            'page_name': 'subscription',
            'default_url': '/my/subscriptions',
        }

        return request.render("mark_one_club.portal_my_subscriptions", values)

    # Route for Application Detail View
    @http.route(['/my/applications/<int:application_id>'], type='http', auth="user", website=True)
    def portal_application_detail(self, application_id, **kw):
        partner = request.env.user.partner_id

        application = request.env["dsl.club.application"].sudo().search(
            [("id", "=", application_id), ("partner_id", "=", partner.id)], limit=1
        )

        if not application:
            return request.redirect('/my/applications')

        values = {
            'application': application,
            'page_name': 'application',
        }

        return request.render("mark_one_club.portal_application_detail", values)

    # Route for Payment Detail View
    @http.route(['/my/payments/<int:payment_id>'], type='http', auth="user", website=True)
    def portal_payment_detail(self, payment_id, **kw):
        partner = request.env.user.partner_id

        payment = request.env["dsl.club.payment"].sudo().search(
            [("id", "=", payment_id), ("name.partner_id", "=", partner.id)], limit=1
        )

        if not payment:
            return request.redirect('/my/payments')

        values = {
            'payment': payment,
            'page_name': 'payment',
        }

        return request.render("mark_one_club.portal_payment_detail", values)

    # Route for Subscription Detail View
    @http.route(['/my/subscriptions/<int:subscription_id>'], type='http', auth="user", website=True)
    def portal_subscription_detail(self, subscription_id, **kw):
        partner = request.env.user.partner_id

        member = request.env["dsl.club.member"].sudo().search(
            [("partner_id", "=", partner.id)], limit=1
        )

        subscription = request.env["dsl.club.subscription"].sudo().search(
            [("id", "=", subscription_id), ("member_id", "=", member.id)], limit=1
        ) if member else request.env["dsl.club.subscription"].sudo()

        if not subscription:
            return request.redirect('/my/subscriptions')

        values = {
            'subscription': subscription,
            'member': member,
            'page_name': 'subscription',
        }

        return request.render("mark_one_club.portal_subscription_detail", values)