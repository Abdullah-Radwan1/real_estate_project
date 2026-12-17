
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class RealEstatePortal(CustomerPortal):

    def _get_portal_tenant(self):
        return request.env['real_estate.tenant'].sudo().search([
            ('user_id', '=', request.env.user.id)
        ], limit=1)

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)

        if 'maintenances_count' in counters:
            tenant = self._get_portal_tenant()

            values['maintenances_count'] = (
                request.env['real_estate.maintenance.request'].sudo().search_count([
                    ('tenant_id', '=', tenant.id)
                ]) if tenant else 0
            )

        return values

    @http.route('/my/maintenances', type='http', auth='user', website=True)
    def portal_my_maintenances(self, **kwargs):
        values = self._prepare_portal_layout_values()
        tenant = self._get_portal_tenant()

        maintenances = request.env['real_estate.maintenance.request'].sudo().search([
            ('tenant_id', '=', tenant.id)
        ]) if tenant else request.env['real_estate.maintenance.request'].sudo().browse()

        values.update({
            'tenant': tenant,
            'maintenances': maintenances,
            'page_name': 'maintenances',
        })

        return request.render(
            'real_estate.portal_my_maintenances',
            values
        )
