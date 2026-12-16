from odoo import http
from odoo.http import request
from werkzeug.urls import url_quote
from odoo.addons.portal.controllers.portal import CustomerPortal

class RealEstatePortal(CustomerPortal):

    def _prepare_portal_layout_values(self):
        values = super(RealEstatePortal, self)._prepare_portal_layout_values()
        payments = request.env['lease.payment'].sudo().search([
            ('user_id', '=', requesat.env.user.id)
        ], limit=1)
        payment_count = 0
        if payments:
            payment_count = request.env['lease.payment'].sudo().search_count([
                ('payment_id', '=', payments.id)
            ])
        values.update({
            'payments_count': payment_count,
            'payments': payments,
        })
        return values

    @http.route(['/my/payments', '/my/payments/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_payments(self, page=1, **kw):
        values = self._prepare_portal_layout_values()
        payments = values.get('payments')
        if not payments:
            values.update({
                'payments': request.env['real_estate.payment'].sudo().browse(),
            })  
            return request.render('real_estate.portal_my_payments', values)

        tenant = self._get_portal_tenant()
        Payment = request.env['lease.payment'].sudo()
        domain = [
    ('lease_id.tenant_id', '=', tenant.id)
]
        values.update({
       'tenant': tenant,
       'payments_count': Payment.search_count(domain),
})
        return request.render('real_estate.portal_my_payments', values)