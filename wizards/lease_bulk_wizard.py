from odoo import api , models, fields

class LeaseBulkWizard(models.TransientModel):
    _name = 'lease.bulk.wizard'
    _description = 'Bulk Lease Management'

    lease_ids = fields.Many2many('lease', string='Leases', required=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled')
    ], string='State', required=True, default='draft')

    def action_lease_assign(self):
        self.ensure_one()
        if not self.lease_ids:
            return{'type': 'ir.actions.act_window_close'}
        self.lease_ids.write({
            'state': self.state,
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Assignments Complete',
                'message': f'Successfully assigned {len(self.lease_ids)} leases.',
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }




