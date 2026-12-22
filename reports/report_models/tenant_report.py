from odoo import api, models


class TenantReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_tenant_summary'
    _description = 'Tenant Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):

        tenants = self.env['tenant'].browse(docids)

        return {
            'doc_ids': docids,
            'doc_model': 'tenant',
            'docs': tenants,
        }