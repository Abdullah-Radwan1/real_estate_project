import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps

class RealEstateAPI(http.Controller):

   @http.route('/api/properties/<int:property_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
   def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'description': prop.description,
                    'price': prop.price,
                    'state': prop.state if hasattr(prop, 'state') else ('available' if prop.available else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
# ###################
class RealEstateAPI(http.Controller):

   @http.route('/api/tenant/<int:tenant_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
   def get_property(self, tenant_id):
        """
        GET http://localhost:8017/api/tenant/23
        """
        try:
            tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id)
            
            if not tenant.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'tenant not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': tenant.id,
                    'name': tenant.name,
                    'email': tenant.email,
                    'date_joined':tenant.date_joined.isoformat()
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

# ###################

class RealEstateAPI(http.Controller):

   @http.route('/api/lease/<int:lease_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
   def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/lease/23
        """
        try:
            lease = request.env['real_estate.lease'].sudo().browse(lease_id)
            related_payments = lease.payment_ids
            related_maintenances = lease.maintenance_ids
            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                        'id': lease.id,
                        'Tenant Name': lease.tenant_id.name,
                        'property Name': lease.property_id.name,
                        'start_date': lease.start_date.isoformat(),
                        'end_date': lease.end_date.isoformat(),
                        'state': lease.state,
                        'payments' : [{
                             'name' : payment.amount
                        }for payment in lease.payment_ids],
                        'maintenance_requests' : [{
                            'name' : request.name
                        }for request in lease.maintenance_ids],
                        
                    }
                }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )


   @http.route('/api/contacts', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
   def get_contacts(self):
        """
        GET http://localhost:8017/api/contacts
        """
        try:
            contacts = request.env['res.partner'].sudo().search([
                ('is_tenant', '=', False),
            ])
            if not contacts.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'contact not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': [
                    {
                        'id': contact.id,
                        'name': contact.name,
                        
                    }
                    for contact in contacts
                ],
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

        