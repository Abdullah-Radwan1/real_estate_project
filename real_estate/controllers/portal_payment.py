from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import (
    CustomerPortal,
    pager as portal_pager,
)


class RealEstatePortal(CustomerPortal):
    _items_per_page = 20

    def _get_portal_tenant(self):
        return request.env['real_estate.tenant'].sudo().search([
            ('user_id', '=', request.env.user.id),
        ], limit=1)

    def _prepare_portal_layout_values(self):
        values = super()._prepare_portal_layout_values()
        tenant = self._get_portal_tenant()
        payment_model = request.env['lease.payment'].sudo()
        domain = (
            [('lease_id.tenant_id', '=', tenant.id)]
            if tenant
            else [('id', '=', 0)]
        )

        values.update({
            'tenant': tenant,
            'payments_count': payment_model.search_count(domain),
        })
        return values

    @http.route(
        ['/my/payments', '/my/payments/page/<int:page>'],
        type='http',
        auth='user',
        website=True,
    )
    def portal_my_payments(self, page=1, **kwargs):
        values = self._prepare_portal_layout_values()
        tenant = values['tenant']
        domain = (
            [('lease_id.tenant_id', '=', tenant.id)]
            if tenant
            else [('id', '=', 0)]
        )

        payment_model = request.env['lease.payment'].sudo()
        total = payment_model.search_count(domain)
        pager = portal_pager(
            url='/my/payments',
            total=total,
            page=page,
            step=self._items_per_page,
        )
        payments = payment_model.search(
            domain,
            order='due_date desc, id desc',
            limit=self._items_per_page,
            offset=pager['offset'],
        )

        values.update({
            'payments': payments,
            'pager': pager,
            'page_name': 'payments',
        })
        return request.render('real_estate.portal_my_payments', values)