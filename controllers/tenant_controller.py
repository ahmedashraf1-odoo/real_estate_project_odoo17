from odoo import http
from odoo.http import request


class TenantController(http.Controller):

    # ==========================================
    # Tenant Search Results
    # ==========================================

    # @http.route('/tenants/search', type='http', auth='public', website=True)
    # def search_tenants(self, **kw):
    #
    #     Tenant = request.env['tenant'].sudo().with_context(active_test=False)
    #
    #     tenants = Tenant.search([], limit=20)
    #
    #     return request.render(
    #         'real_estate_project.tenant_search_results',
    #         {
    #             'results': [
    #                 {'tenant': tenant}
    #                 for tenant in tenants
    #             ]
    #         }
    #     )

    # ==========================================
    # Tenant Listing
    # ==========================================

    @http.route('/tenants', type='http', auth='public', website=True)
    def tenant_listing(self, **kw):

        # Get Tenant Model
        Tenant = request.env['tenant'].sudo().with_context(active_test=False)

        # Search Filters
        domain = []

        name = kw.get('name', '').strip()
        city = kw.get('city', '').strip()
        property_type = kw.get('property_type', '').strip()

        if name:
            domain.append(('name', 'ilike', name))

        if city:
            domain.append(('city', 'ilike', city))

        if property_type:
            domain.append(('property_type', '=', property_type))

        # Get Tenants
        tenants = Tenant.search(
            domain,
            order='create_date desc',
            limit=50
        )

        # Get Property Type Selection
        selection = Tenant._fields['property_type'].selection

        property_types = [
            {'id': key, 'name': value}
            for key, value in selection
        ]

        # Render Listing Page
        return request.render(
            'real_estate_project.tenant_listing_page',
            {
                'tenants': tenants,
                'property_types': property_types,
                'type_labels': dict(selection),
                'search_filters': kw,
            }
        )

    # ==========================================
    # Tenant Details
    # ==========================================

    @http.route([
        '/tenant/<int:tenant_id>',
        '/tenant/<int:tenant_id>/<slug>'
    ], type='http', auth='public', website=True)
    def tenant_detail(self, tenant_id, slug=None, **kw):

        # Get Tenant Model
        Tenant = request.env['tenant'].sudo().with_context(active_test=False)

        # Get Tenant Record
        tenant = Tenant.browse(tenant_id).exists()

        # Check if Tenant Exists
        if not tenant:
            return request.redirect('/tenants')

        # Render Details Page
        return request.render(
            'real_estate_project.tenant_detail_page',
            {
                'tenant': tenant,
                'type_labels': dict(
                    Tenant._fields['property_type'].selection
                ),
            }
        )










