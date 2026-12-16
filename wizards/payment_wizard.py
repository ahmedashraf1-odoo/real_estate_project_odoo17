from odoo import models, fields, api

class PaymentWizard(models.TransientModel):
    _name = 'payment.wizard'
    _description = 'Payment Wizard'

    lease_id = fields.Many2one('lease', string='Lease', required=True)
    payment_date = fields.Date(string='Payment Date', required=True, default=fields.Date.context_today)
    amount = fields.Float(string='Amount', required=True)
    due_date = fields.Date(string='Due Date', required=True)
    payment_method_id = fields.Many2one(
        'payment.methods',
        string='Payment Method',
        required=True
    )
    def action_create_payment(self):
        self.ensure_one()

        payment = self.env['lease.payment'].create({
            'lease_id': self.lease_id.id,
            'payment_date': self.payment_date,
            'due_date': self.due_date,
            'amount': self.amount,
            'payment_method_id': self.payment_method_id.id,
        })

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'lease.payment',
            'res_id': payment.id,
            'views': [(False, 'form')],
            'target': 'current',
        }

