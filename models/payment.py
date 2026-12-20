from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'

    name = fields.Char(string='Payment Reference', readonly=True, copy=False, tracking=True)
    lease_id = fields.Many2one('lease',domain="[('state','=','active')]", string='Lease', required=True,tracking=True , ondelete='cascade')
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method_id = fields.Many2one('payment.methods', string='Payment Method',)




    @api.constrains('lease_id.tenant_id.preferred_payment_method', 'payment_method_id')
    def _check_payment_method(self):
        for rec in self:
            if rec.lease_id.tenant_id.preferred_payment_method and rec.payment_method_id:
                if rec.lease_id.tenant_id.preferred_payment_method != rec.payment_method_id:
                    raise ValidationError("Payment method does not match tenant preferred payment method")








    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('payment.sequence')

        return super(LeasePayment, self).create(vals)