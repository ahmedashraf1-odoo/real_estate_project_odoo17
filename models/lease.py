from odoo import fields, models

class Lease(models.Model):
    _name = 'lease'
    _description = 'Lease'
    _inherit = ['mail.thread','mail.activity.mixin']

    name = fields.Char(
        string="Lease Reference",
        readonly=True,
        copy=False,
        default=lambda self: self.env['ir.sequence'].next_by_code('lease.sequence')
    )
    property_id = fields.Many2one(
        'property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    tenant_id = fields.Many2one(
        'tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True
    )
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')
