from odoo import models, fields, api

class PaymentMethods(models.Model):
    _name = 'payment.methods'
    _description = 'Payment Methods'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    name = fields.Char(string='Payment Method', required=True, index=True)

