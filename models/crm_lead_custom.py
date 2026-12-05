from odoo import api, fields, models

class CustomLead(models.Model):
    _inherit = 'crm.lead'


    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa','Villa'),
        ('commercial','Commercial')
    ],string="Property Type",default='villa')

    phone=fields.Char(string="Phone",required=True)

    def toggle_active(self):
        res = super(CustomLead,self).toggle_active()
        for rec in self:
            rec.write({'description': 'restored'})
        print("name",self.name)
        return res
