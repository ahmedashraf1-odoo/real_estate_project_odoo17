import io
import xlsxwriter
from odoo import http, fields
from odoo.http import request, content_disposition



class ExcelController(http.Controller):
    @http.route('/real_estate/property/excel_export/<int:property_id>', type='http', auth='user')
    def property_excel_export(self, property_id, **kwargs):
        """
        Export single property details to Excel
        """
        property_obj = request.env['property'].browse(property_id)

        if not property_obj.exists():
            return request.not_found()

        # Create Excel file in memory
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        # Add worksheet
        worksheet = workbook.add_worksheet('Property Details')

        # Define formats
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })

        title_format = workbook.add_format({
            'bold': True,
            'font_size': 14,
            'align': 'left'
        })

        label_format = workbook.add_format({
            'bold': True,
            'bg_color': '#F2F2F2',
            'border': 1
        })

        data_format = workbook.add_format({
            'border': 1
        })

        currency_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'border': 1
        })

        date_format = workbook.add_format({
            'num_format': 'yyyy-mm-dd',
            'border': 1
        })

        # Set column widths
        worksheet.set_column('A:A', 25)
        worksheet.set_column('B:B', 30)
        worksheet.set_column('C:E', 15)

        # Title
        row = 0
        worksheet.merge_range(row, 0, row, 1, f'Property Report: {property_obj.name}', title_format)
        row += 2

        # Basic Information Section
        worksheet.merge_range(row, 0, row, 1, 'BASIC INFORMATION', header_format)
        row += 1

        property_data = [
            ('Property Name', property_obj.name),
            ('Property Type',
             dict(property_obj._fields['property_type'].selection).get(property_obj.property_type, '')),
            ('Status', 'Available' if property_obj.available else 'Occupied'),
            ('Agent', property_obj.agent_id.name or ''),
            ('Area (sq ft)', property_obj.square_feet),
            ('Bedrooms', property_obj.bedrooms),
            ('Bathrooms', property_obj.bathrooms),
            ('Created Date', property_obj.created_date),
        ]

        for label, value in property_data:
            worksheet.write(row, 0, label, label_format)
            # if isinstance(value, (int, float)) and not isinstance(value, bool):
            worksheet.write(row, 1, value, data_format)
            # else:
            #     worksheet.write(row, 1, str(value) if value else '', data_format)
            row += 1

        row += 1

        # Pricing Section
        # worksheet.write(row, 0, 'PRICING & REVENUE', header_format)
        worksheet.merge_range(row, 0, row, 1, 'PRICING & REVENUE', header_format)
        row += 1

        worksheet.write(row, 0, 'Monthly Rent', label_format)
        worksheet.write(row, 1, property_obj.price, currency_format)
        row += 1

        worksheet.write(row, 0, 'Security Deposit', label_format)
        worksheet.write(row, 1, property_obj.deposit_required, currency_format)
        row += 1

        worksheet.write(row, 0, 'Monthly Revenue', label_format)
        worksheet.write(row, 1, property_obj.monthly_revenue, currency_format)
        row += 1

        row += 2

        # Leases Table
        if property_obj.lease_ids:
            # worksheet.write(row, 0, 'LEASE HISTORY', header_format)
            worksheet.merge_range(row, 0, row, 1, 'LEASE HISTORY', header_format)
            row += 1

            # Table headers
            headers = ['Tenant', 'Rent', 'Start Date', 'End Date', 'Status']
            for col, header in enumerate(headers):
                worksheet.write(row, col, header, header_format)
            row += 1

            # Table data
            for lease in property_obj.lease_ids.sorted(key=lambda r: r.start_date, reverse=True):
                worksheet.write(row, 0, lease.tenant_id.name, data_format)
                worksheet.write(row, 1, lease.monthly_rent, currency_format)
                worksheet.write(row, 2, lease.start_date, date_format)
                worksheet.write(row, 3, lease.end_date, date_format)
                worksheet.write(row, 4, dict(lease._fields['state'].selection).get(lease.state, ''), data_format)
                row += 1

        # Close workbook
        workbook.close()

        # Prepare response
        output.seek(0)
        filename = f'Property_{property_obj.name.replace(" ", "_")}.xlsx'

        return request.make_response(
            output.read(),
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', content_disposition(filename))
            ]
        )


    #**************************************Leases_Excel************************************
    @http.route(
        '/real_estate/tenant/excel_export/<int:tenant_id>',
        type='http',
        auth='user',
        methods=['GET'],
        csrf=False
    )
    def tenant_excel_export(self, tenant_id, **kwargs):

        tenant_obj = request.env['tenant'].browse(tenant_id)

        if not tenant_obj.exists():
            return request.not_found()

        # Create Excel file in memory
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        worksheet = workbook.add_worksheet('Tenant Details')

        # Formats
        title_format = workbook.add_format({
            'bold': True,
            'font_size': 16,
            'align': 'center',
            'valign': 'vcenter'
        })

        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })

        label_format = workbook.add_format({
            'bold': True,
            'bg_color': '#F2F2F2',
            'border': 1
        })

        data_format = workbook.add_format({
            'border': 1
        })

        currency_format = workbook.add_format({
            'num_format': '#,##0.00',
            'border': 1
        })

        date_format = workbook.add_format({
            'num_format': 'yyyy-mm-dd',
            'border': 1
        })

        # Column widths
        worksheet.set_column('A:A', 25)
        worksheet.set_column('B:B', 25)
        worksheet.set_column('C:C', 18)
        worksheet.set_column('D:D', 18)
        worksheet.set_column('E:E', 18)

        row = 0

        # Title
        worksheet.merge_range(
            row, 0, row, 4,
            f'Tenant Report: {tenant_obj.name or ""}',
            title_format
        )
        worksheet.set_row(row, 30)
        row += 2

        # Basic Information
        worksheet.merge_range(
            row, 0, row, 1,
            'BASIC INFORMATION',
            header_format
        )
        row += 1

        tenant_data = [
            ('Tenant Name', tenant_obj.name or ''),
            ('Email', tenant_obj.email or ''),
            ('Phone', tenant_obj.phone or ''),
        ]

        if 'date_joined' in tenant_obj._fields:
            tenant_data.append((
                'Date Joined',
                tenant_obj.date_joined or ''
            ))

        for label, value in tenant_data:
            worksheet.write(row, 0, label, label_format)

            if isinstance(value, (fields.Date, fields.Datetime)):
                value = str(value)

            worksheet.write(row, 1, str(value), data_format)
            row += 1

        row += 1

        # Lease Information
        leases = tenant_obj.lease_ids

        worksheet.merge_range(
            row, 0, row, 1,
            'LEASE SUMMARY',
            header_format
        )
        row += 1

        total_monthly_rent = sum(leases.mapped('monthly_rent'))

        summary_data = [
            ('Total Leases', len(leases)),
            ('Total Monthly Rent', total_monthly_rent),
        ]

        for label, value in summary_data:
            worksheet.write(row, 0, label, label_format)

            if isinstance(value, (int, float)) and not isinstance(value, bool):
                worksheet.write_number(row, 1, value, currency_format)
            else:
                worksheet.write(row, 1, value, data_format)

            row += 1

        row += 2

        # Lease History
        if leases:
            worksheet.merge_range(
                row, 0, row, 4,
                'LEASE HISTORY',
                header_format
            )
            row += 1

            headers = [
                'Tenant',
                'Monthly Rent',
                'Start Date',
                'End Date',
                'Status'
            ]

            for col, header in enumerate(headers):
                worksheet.write(row, col, header, header_format)

            row += 1

            sorted_leases = leases.sorted(
                key=lambda lease: lease.start_date or fields.Date.today(),
                reverse=True
            )

            for lease in sorted_leases:

                worksheet.write(
                    row, 0,
                    lease.tenant_id.name or '',
                    data_format
                )

                worksheet.write_number(
                    row, 1,
                    lease.monthly_rent or 0.0,
                    currency_format
                )

                # Start Date
                if lease.start_date:
                    worksheet.write_datetime(
                        row, 2,
                        fields.Date.to_date(lease.start_date),
                        date_format
                    )
                else:
                    worksheet.write(row, 2, '', data_format)

                # End Date
                if lease.end_date:
                    worksheet.write_datetime(
                        row, 3,
                        fields.Date.to_date(lease.end_date),
                        date_format
                    )
                else:
                    worksheet.write(row, 3, '', data_format)

                # Status
                state_label = dict(
                    lease._fields['state'].selection
                ).get(lease.state, '') if lease.state else ''

                worksheet.write(
                    row, 4,
                    state_label,
                    data_format
                )

                row += 1

        else:
            worksheet.merge_range(
                row, 0, row, 4,
                'No leases found for this tenant.',
                data_format
            )

        # Close workbook
        workbook.close()
        output.seek(0)

        filename = f'Tenant_{tenant_obj.name or tenant_id}.xlsx'
        filename = filename.replace(' ', '_')

        return request.make_response(
            output.read(),
            headers=[
                (
                    'Content-Type',
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                ),
                (
                    'Content-Disposition',
                    content_disposition(filename)
                )
            ]
        )

