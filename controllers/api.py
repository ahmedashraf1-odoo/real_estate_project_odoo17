from tokenize import Token

import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from datetime import datetime

TOKEN='919751822087b8d9fb4e64106821928837db1ab7'

class RealEstateAPI(http.Controller):

    @http.route('/api/login', type='json', auth='public', methods=['POST'], csrf=False)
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
                "message": "Session expired. Please login again."
            }

    # *******************************************( Property )***********************************************************

    #*******************************************Get & Post (Property)**********************************************
    @http.route('/api/properties/<int:property_id>', type='http', auth='none', methods=['GET'], csrf=False)
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        "weekday() Start with Monday=0 "
        try:
            today = datetime.today().weekday()

            if today == 4:
                return request.make_response(
                    json.dumps({
                        'status': 'error',
                        'message': 'Today is a holiday (Friday)'
                    }),
                    headers={'Content-Type': 'application/json'}
                )
            prop = request.env['property'].sudo().browse(property_id)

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

    #*******post**********
    # @http.route('/api/properties/create', type='json', auth='none', methods=['POST'], csrf=False)
    # def create_property(self, **kwargs):
    #     authorization_token = request.httprequest.headers.get('Authorization', '')
    #     print(authorization_token)
    #     if authorization_token != f'Bearer {TOKEN}':
    #         return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
    #     try:
    #         params = kwargs.get('params', kwargs)
    #         if not params.get('name') or not params.get('price') or not params.get('external_id'):
    #             return {
    #                 'status': 'error',
    #                 'message': 'Name and price and external id are required'
    #             }
    #
    #         property_obj = request.env['property'].sudo().create({
    #             'name': params.get('name'),
    #             'price': params.get('price'),
    #             'bedrooms': params.get('bedrooms', 1),
    #             'bathrooms': params.get('bathrooms', 1),
    #             'property_type': params.get('property_type', 'house'),
    #             'external_id': params.get('external_id'),
    #             'created_from_api': True,
    #         })
    #         return {
    #             'status': 'success',
    #             'message': 'Property created successfully',
    #             'data': {
    #                 'property_id': property_obj.id,
    #                 'name': property_obj.name,
    #                 'external_id': property_obj.external_id
    #             }
    #         }
    #     except Exception as e:
    #         return {
    #             'status': 'error',
    #             'message': str(e)
    #         }

    @http.route('/api/properties/create', type='json', auth='none',
                methods=['POST'], csrf=False)
    def create_property(self, **kwargs):

        try:
            # 1. Get API Token from Authorization Header
            authorization_token = request.httprequest.headers.get('Authorization', '')

            if not authorization_token.startswith('Bearer '):
                return {
                    'status': 'error',
                    'message': 'Missing or invalid Authorization header'
                }

            token = authorization_token.replace('Bearer ', '', 1).strip()

            # 2. Validate Token and Identify User
            user_id = request.env['res.users.apikeys'].with_user(
                odoo.SUPERUSER_ID
            )._check_credentials(
                scope='rpc',
                key=token
            )

            if not user_id:
                return {
                    'status': 'error',
                    'message': 'Invalid API Token'
                }

            # 3. Update Environment with Token Owner
            request.update_env(user=user_id)

            # 4. Get Request Parameters
            params = kwargs.get('params', kwargs)

            if (
                    not params.get('name')
                    or params.get('price') is None
                    or not params.get('external_id')
            ):
                return {
                    'status': 'error',
                    'message': 'Name, price and external_id are required'
                }

            # 5. Create Property Using Authenticated User Permissions
            property_obj = request.env['property'].create({
                'name': params.get('name'),
                'price': params.get('price'),
                'bedrooms': params.get('bedrooms', 1),
                'bathrooms': params.get('bathrooms', 1),
                'property_type': params.get('property_type', 'house'),
                'external_id': params.get('external_id'),
                'created_from_api': True,
            })

            return {
                'status': 'success',
                'message': 'Property created successfully',
                'data': {
                    'property_id': property_obj.id,
                    'name': property_obj.name,
                    'external_id': property_obj.external_id,
                    'created_by': {
                        'user_id': request.env.user.id,
                        'user_name': request.env.user.name,
                        'login': request.env.user.login,
                    }
                }
            }


        except Exception as e:

                   return {

                       'status': 'error',
                        'message': str(e)

                   }

    #***************Post (Mark Property Available)*********************************
    @http.route('/api/properties/update/<int:property_id>', type='http', auth='none', methods=['POST'], csrf=False)
    # @validate_token
    def mark_property_available(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        "weekday() Start with Monday=0 "
        try:
            today = datetime.today().weekday()

            if today == 4:
                return request.make_response(
                    json.dumps({
                        'status': 'error',
                        'message': 'Today is a holiday (Friday)'
                    }),
                    headers={'Content-Type': 'application/json'}
                )

            prop = request.env['property'].sudo().browse(property_id)

            if not prop.exists():
                return request.make_response(
                    json.dumps({
                        'status': 'error',
                        'message': 'Property not found'
                    }),
                    headers={'Content-Type': 'application/json'}
                )

            prop.mark_as_available()

            data = {
                'status': 'success',
                'message': 'Property marked as available successfully',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'available': prop.available
                }
            }

            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )

        except Exception as e:
            return request.make_response(
                json.dumps({
                    'status': 'error',
                    'message': str(e)
                }),
                headers={'Content-Type': 'application/json'}
            )
    #***************Post (Search Property )*********************************
    @http.route('/api/properties/list', type='json', auth='none', methods=['POST'], csrf=False)
    # @validate_token
    def list_properties(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs
            domain = []
            if params.get('min_price'):
                domain.append(('price', '>=', params['min_price']))
            if params.get('max_price'):
                domain.append(('price', '<=', params['max_price']))
            if params.get('property_type'):
                domain.append(('property_type', '=', params['property_type']))

            properties = request.env['property'].sudo().search(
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







#*******************************************( Tenant )***********************************************************
    @http.route('/api/tenantes/<int:tenant_id>', type='http', auth='none', methods=['GET'], csrf=False)
    # @validate_token
    def get_tenant(self, tenant_id):
        """
        GET http://localhost:8017/api/tenantes/23
        """
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:

            tenant = request.env['tenant'].sudo().browse(tenant_id)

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
                    'phone': tenant.phone,
                    'date_joined': tenant.date_joined.isoformat() if tenant.date_joined else False,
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

    # *******post**********
    @http.route('/api/tenantes/create', type='json', auth='none', methods=['POST'], csrf=False)
    def create_tenant(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('email') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Name and Email and external id are required'
                }

            tenant_obj = request.env['tenant'].sudo().create({
                'name': params.get('name'),
                'email': params.get('email'),
                'phone': params.get('phone'),
                'external_id': params.get('external_id'),
                'created_from_api': True,

            })
            return {
                'status': 'success',
                'message': 'Tenant  created successfully',
                'data': {
                    'tenant_id': tenant_obj.id,
                    'phone': tenant_obj.phone,
                    'external_id': tenant_obj.external_id
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

        # ***************Post (Search Property )*********************************

    @http.route('/api/tenantes/list', type='json', auth='none', methods=['POST'], csrf=False)
    # @validate_token
    def list_tenantes(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs
            domain = []
            if params.get('phone'):
                domain.append(('phone', 'ilike', params.get('phone')))

            tenants = request.env['tenant'].sudo().search(domain,)
            data = []
            for tenant in tenants:
                data.append({
                    'id': tenant.id,
                    'name': tenant.name,
                    'phone': tenant.phone,
                    'city': tenant.city,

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

    #***********************************************************************************************

    @http.route('/api/leases/<int:lease_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/leases/23
        """
        try:
            lease = request.env['lease'].browse(lease_id)

            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': lease.id,
                    'tenant_name': lease.tenant_id.name,
                    'property_name': lease.property_id.name,
                    'start_date': lease.start_date.isoformat() if lease.start_date else False,
                    'end_date': lease.end_date.isoformat() if lease.end_date else False,
                    'payments': [
                        {
                            'id': payment.id,
                            'name': payment.name,
                        }
                        for payment in lease.payment_ids
                    ],

                    'maintenance_requests': [
                        {
                            'id': maintenance.id,
                            'name': maintenance.name,
                        }
                        for maintenance in lease.maintenance_request_ids
                    ],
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


    @http.route('/api/leases/update/<int:lease_id>', type='http', auth='none', methods=['POST'], csrf=False)
    # @validate_token
    def mark_lease_at_risk(self, lease_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:

            lease = request.env['lease'].sudo().browse(lease_id)

            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'message': 'lease marked as at Risk successfully',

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





    # *********************************************************************************************

    @http.route('/api/contacts', type='http', auth='none', methods=['GET'], csrf=False)
    def get_contacts(self):
        """
                GET http://localhost:8017/api/contacts/23
        """
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:

            partners = request.env['res.partner'].sudo().search([('is_tenant', '=', True)])

            tenants = []
            for partner in partners:
                tenants.append({'name': partner.name,})

            data = {
                'data': tenants,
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


    #*************************Create Payment By Lease_id*******************************

    @http.route('/api/payments/create', type='json', auth='none', methods=['POST'], csrf=False)
    def create_payment(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('lease_id') or not params.get('due_date') or not params.get('amount'):
                return {
                    'status': 'error',
                    'message': 'lease_id and due_date and amount are required'
                }

            lease = request.env['lease'].sudo().browse(int(params.get('lease_id')))

            if not lease.exists():
                return {
                    'status': 'error',
                    'message': 'Lease not found'
                }

            # Create Payment
            payment = request.env['lease.payment'].sudo().create({
                'lease_id': lease.id,
                'due_date': params.get('due_date'),
                'amount': params.get('amount'),
            })

            return {
                'status': 'success',
                'message': 'Payment created successfully',

            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    #*************************************** Token *****************************************************

    @http.route('/api/tenants/<int:tenant_id>/leases', type='http', auth='none', methods=['GET'], csrf=False)
    def list_tenant_leases(self, tenant_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)

        tenant = request.env['tenant'].sudo().browse(tenant_id).exists()
        if not tenant:
            return request.make_json_response({
                'status': 'error',
                'message': 'Tenant not found'},
                status=404)

        leases = request.env['lease'].sudo().search([('tenant_id', '=', tenant_id)])
        return request.make_json_response({
            'status': 'success',
            'data': [{
                'id': lease.id,
                'name': lease.name,
                'property': lease.property_id.name,
                'start_date': fields.Date.to_string(lease.start_date),
                'end_date': fields.Date.to_string(lease.end_date),
                'monthly_rent': lease.monthly_rent,
                'state': lease.state,
            } for lease in leases],
        })
    #*****************************Search Lease********* Token**********************
    @http.route('/api/leases/list', type='json', auth='none', methods=['POST'], csrf=False)
    # @validate_token
    def list_leases(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs
            domain = []
            if params.get('from_date'):
                domain.append(('start_date', '>=', params['from_date']))
            if params.get('to_date'):
                domain.append(('end_date', '<=', params['to_date']))

            leases = request.env['lease'].sudo().search(
                domain,
            )
            data = []
            for lease in leases:
                data.append({
                    'id': lease.id,
                    'name': lease.name,
                    'start_date': lease.start_date,
                    'end_date': lease.end_date,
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
