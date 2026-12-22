from odoo import api, models

class LeaseReport(models.Model):
    _name = 'lease.report'
    _description = 'Lease Report'
    _auto = False

    @api.model
    def _get_report_values(self,docids, data=None):
        leases = self.env['lease'].browse(docids)

        return {
            'doc_ids': docids,
            'doc_model': 'lease',
            'docs': leases,
        }
