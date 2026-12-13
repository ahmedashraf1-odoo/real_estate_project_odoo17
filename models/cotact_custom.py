from odoo import fields,models

class Contact(models.Model):

    _inherit = 'res.partner'


    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial')
    ], string="Property Type", default='villa')

    phone = fields.Char(string="Phone",required=True)
    is_tenant = fields.Boolean()
    def toggle_active(self):
        res = super(Contact, self).toggle_active()
        for rec in self:
            rec.write({'comment': 'Archive'})
        return res