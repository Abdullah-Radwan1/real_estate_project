import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from datetime import datetime 
class RealEstateAPI(http.Controller):

   # FIX: fixed 3-space indentation mismatch on @http.route
   @http.route('/api/properties/<int:property_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
   def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        if datetime.now().strftime('%A') == 'Wednesday':
                 return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Data fetching is disabled on Wednesday'}),
                    headers={'Content-Type': 'application/json'},
                    status=403
                )
        try:
            prop = request.env['real_estate.property'].browse(property_id)
            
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


   @http.route('/api/properties/mark-as-available/<int:property_id>', type='http', auth='user', methods=['POST'], csrf=False)
             # @validate_token
   def get_property(self, property_id):
                """
                GET http://localhost:8017/api/properties/23
                """
                try:
                    prop = request.env['real_estate.property'].browse(property_id)
                    prop.mark_as_available()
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

   # FIX: switched type='json' to type='http' so JSON body parsing works without Odoo's JSON-RPC wrapper error
   @http.route('/api/properties/create', type='http', auth='user', methods=['POST'], csrf=False)
   def create_property(self, **kwargs):
        try:
            # FIX: read raw request body instead of assuming kwargs has JSON payload
            raw_body = request.httprequest.get_data(as_text=True)
            params = json.loads(raw_body) if raw_body else kwargs
            params = params.get('params', params) if isinstance(params, dict) else {}
            if not params.get('name') or params.get('price') is None or params.get('bedrooms') is None:
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Name, price, and bedrooms are required'}),
                    headers={'Content-Type': 'application/json'}
                )
            if params.get('price') <= 500:
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Price must be greater than 500'}),
                    headers={'Content-Type': 'application/json'}
                )
            if params.get('bedrooms') <= 5:
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Bedrooms must be greater than 5'}),
                    headers={'Content-Type': 'application/json'}
                )
            property_obj = request.env['real_estate.property'].create({
                'name': params.get('name'),
                'price': params.get('price'),
                'bedrooms': params.get('bedrooms'),
                'property_type': params.get('property_type', 'house'),
                'external_id': params.get('external_id'),
                'created_by_api':True
            })
            # FIX: return JSON response explicitly for type='http'
            return request.make_response(
                json.dumps({
                    'status': 'success',
                    'message': 'Property created successfully',
                    'data': {
                        'property_id': property_obj.id,
                        'name': property_obj.name,
                        'external_id': property_obj.external_id
                    }
                }),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            # FIX: rollback aborted transaction and return JSON response for type='http'
            request.env.cr.rollback()
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
# ###################

   @http.route('/api/tenant/<int:tenant_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
   # FIX: renamed duplicate get_property method to get_tenant
   def get_tenant(self, tenant_id):
        """
        GET http://localhost:8017/api/tenant/23
        """
        try:
            tenant = request.env['real_estate.tenant'].browse(tenant_id)
            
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
                    # FIX: guard .isoformat() against empty/False date
                    'date_joined': tenant.date_joined.isoformat() if tenant.date_joined else None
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


   # FIX: switched type='json' to type='http' so JSON body parsing works without Odoo's JSON-RPC wrapper error
   @http.route('/api/tenant/create', type='http', auth='user', methods=['POST'], csrf=False)
   def create_tenant(self, **kwargs):
        try:
            # FIX: read raw request body instead of assuming kwargs has JSON payload
            raw_body = request.httprequest.get_data(as_text=True)
            params = json.loads(raw_body) if raw_body else kwargs
            params = params.get('params', params) if isinstance(params, dict) else {}
            if not params.get('name') or params.get('name') is None or params.get('email') is None:
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Name, price, and bedrooms are required'}),
                    headers={'Content-Type': 'application/json'}
                )
            tenant_obj = request.env['real_estate.tenant'].create({
                'name': params.get('name'),
                'email': params.get('email'),
                'external_id': params.get('external_id'),
                                                        'created_by_api':True


            })
            # FIX: return JSON response explicitly for type='http'
            return request.make_response(
                json.dumps({
                    'status': 'success',
                    'message': 'Tenant created successfully',
                    'data': {
                        'tenant_id': tenant_obj.id,
                        'name': tenant_obj.name,
                        'external_id': tenant_obj.external_id,

                    }
                }),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            # FIX: rollback aborted transaction and return JSON response for type='http'
            request.env.cr.rollback()
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
# ###################

# FIX: removed duplicate class RealEstateAPI(http.Controller) so routes aren't overwritten

   @http.route('/api/lease/<int:lease_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
   def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/lease/23
        """
        try:
            lease = request.env['real_estate.lease'].browse(lease_id)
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
                        # FIX: guard .isoformat() against empty/False dates
                        'start_date': lease.start_date.isoformat() if lease.start_date else None,
                        'end_date': lease.end_date.isoformat() if lease.end_date else None,
                        'state': lease.state,
                        'payments' : [{
                             'name' : payment.amount
                        }for payment in lease.payment_ids],
                        'maintenance_requests' : [{
                            # FIX: rename loop var from request to maint to avoid shadowing Odoo's request
                            'name' : maint.name
                        }for maint in lease.maintenance_ids],
                        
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
   @http.route('/api/lease/mark-as-risk/<int:lease_id>', type='http', auth='user', methods=['POST'], csrf=False)
             # @validate_token
   def get_property(self, lease_id):
                """
                GET http://localhost:8017/api/lease/23
                """
                try:
                    lease = request.env['real_estate.lease'].browse(lease_id)
                    lease.make_at_risk()
                    if not lease.exists():
                        return request.make_response(
                            json.dumps({'status': 'error', 'message': 'lease not found'}),
                            headers={'Content-Type': 'application/json'}
                        )
                    data = {
                        'status': 'success',
                        'data': {
                         "message":"marked at risk"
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


   @http.route('/api/contacts', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
   def get_contacts(self):
        """
        GET http://localhost:8017/api/contacts
        """
        try:
            contacts = request.env['res.partner'].search([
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

   @http.route('/api/payment_create/<int:lease_id>', type='http', auth='user', methods=['POST'], csrf=False)
   def create_payment(self, lease_id, **kwargs):
           try:
               raw_body = request.httprequest.get_data(as_text=True)
               params = json.loads(raw_body) if raw_body else kwargs
               params = params.get('params', params) if isinstance(params, dict) else {}
               if params.get('amount') is None:
                   return request.make_response(
                       json.dumps({'status': 'error', 'message': 'Amount is required'}),
                       headers={'Content-Type': 'application/json'}
                   )

               lease = request.env['real_estate.lease'].browse(lease_id)
               if not lease.exists():
                   return request.make_response(
                       json.dumps({'status': 'error', 'message': 'Lease not found'}),
                       headers={'Content-Type': 'application/json'}
                   )

               payment = request.env['lease.payment'].create({
                   'amount': params.get('amount'),
                   'due_date': params.get('due_date'),
                   'lease_id': lease.id,
               })
               # FIX: return JSON response explicitly for type='http'
               return request.make_response(
                   json.dumps({
                       'status': 'success',
                       'message': 'payment created successfully',
                   }),
                   headers={'Content-Type': 'application/json'}
               )
           except Exception as e:
               # FIX: rollback aborted transaction and return JSON response for type='http'
               request.env.cr.rollback()
               return request.make_response(
                   json.dumps({'status': 'error', 'message': str(e)}),
                   headers={'Content-Type': 'application/json'}
               )

   @http.route('/api/properties/list', type='http', auth='user', methods=['GET'], csrf=False)
   def list_properties(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('min_price'):
                domain.append(('price', '>=', params['min_price']))
            if params.get('max_price'):
                domain.append(('price', '<=', params['max_price']))
            if params.get('property_type'):
                domain.append(('property_type', '=', params['property_type']))
            
            properties = request.env['real_estate.property'].search(
                domain, 
            )
            data = []
            for prop in properties:
                data.append({
                    'id': prop.id,
                    'name': prop.name,
                    'price': prop.price,
                    'bedrooms': prop.bedrooms,
                    'property_type': prop.property_type,
                    'available': prop.available,
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

   @http.route('/api/tenant/list', type='json', auth='user', methods=['GET'], csrf=False)
   def list_properties(self, **kwargs):
                try:
                    params = kwargs
                    domain = []
                   
                    if params.get('phone'):
                        domain.append(('phone', 'ilike', params['phone']))
                    
                    tenants = request.env['real_estate.tenant'].search(
                        domain, 
                    )
                    data = []
                    for tenant in tenants:
                        data.append({
                            'name': tenant.name,
                            'phone': tenant.phone,

                
                        })
                    
                    return {
                        'status': 'success',
                        'count': len(data),
                        'data': data
                    }
                    
                except Exception as e:
                    return {
                        'status': 'error',
                        'message': str(e)
                    }




   @http.route('/api/login', type='json', auth='user', methods=['POST'], csrf=False)
   def login(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs) if kwargs else {}
            db = params.get('db') or request.db
            login = params.get('login')
            password = params.get('password')

            if not db or not login or password is None:
                return {
                    'status': 'error',
                    'message': 'db, login and password are required'
                }

            request.session.authenticate(db, login, password)
            if request.session.uid is None:
                return {
                    'status': 'error',
                    'message': 'Authentication failed'
                }
            print("request.session.uid:", request.session.uid)
            request.session.db = db
            registry = odoo.modules.registry.Registry(db)
            with registry.cursor() as cr:
                return {
                    'status': 'success',
                    'session_id': request.session.sid
                }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }









