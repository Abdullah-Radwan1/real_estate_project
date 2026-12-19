
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class RealEstatePortal(CustomerPortal):

 def _get_portal_user(self):
       values = super()._prepare_portal_layout_values()

       current_user = request.env.user
       Maintenance = request.env['real_estate.maintenance.request'].sudo()

       domain = (
            [('assigned_to', '=', current_user.id)]
            if current_user
            else [('id', '=', 0)] )
       assigned_maintenances = Maintenance.search(domain)
       values.update({
                   'maintenances': assigned_maintenances,
               })
       return values



 @http.route('/my/maintenances', type='http', auth='user', website=True)
 def portal_my_maintenances(self, **kwargs):
    values = self._prepare_portal_layout_values()
    values.update(self._get_portal_user())
    values['page_name'] = 'maintenances'

    return request.render('real_estate.portal_my_maintenances', values)






# from odoo import http
# from odoo.http import request
# from odoo.addons.portal.controllers.portal import CustomerPortal


# class RealEstatePortal(CustomerPortal):

#  def _get_portal_tenant_data(self):
#     tenant = self._get_portal_tenant()

#     Maintenance = request.env['real_estate.maintenance.request'].sudo()

#     maintenances = Maintenance.search([
#         ('tenant_id', '=', tenant.id)
#     ]) if tenant else Maintenance.browse()

#     return {
#         'tenant': tenant,
#         'maintenances': maintenances,
#     }

#  def _prepare_home_portal_values(self, counters):
#     values = super()._prepare_home_portal_values(counters)

#     if 'maintenances_count' in counters:
#         data = self._get_portal_tenant_data()
#         values['maintenances_count'] = len(data['maintenances'])

#     return values


#  @http.route('/my/maintenances', type='http', auth='user', website=True)
#  def portal_my_maintenances(self, **kwargs):
#     values = self._prepare_portal_layout_values()
#     values.update(self._get_portal_tenant_data())
#     values['page_name'] = 'maintenances'

#     return request.render('real_estate.portal_my_maintenances', values)
