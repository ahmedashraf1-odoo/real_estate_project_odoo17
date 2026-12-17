from odoo import api, fields, models
from odoo.exceptions import UserError


class CustomLead(models.Model):
    _inherit = 'crm.lead'


    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa','Villa'),
        ('commercial','Commercial')
    ],string="Property Type",default='villa')

    phone=fields.Char(string="Phone",required=True)

    is_tenant=fields.Boolean(string="Is Tenant" )

    def toggle_active(self):
        res = super(CustomLead,self).toggle_active()
        for rec in self:
            rec.write({'description': 'restored'})
        print("name",self.name)
        return res



    def create_tenant(self):
        tenant= self.env['tenant'].create({
            'name':self.name,
            'property_type':self.property_type,
            'email':self.email_from,
            'phone':self.phone,
        })
        self.is_tenant = True
        print('tenant : ',tenant.id)
        return tenant

    def write(self, vals):
        if vals.get('expected_revenue') and vals['expected_revenue'] >= 5000:
            vals['description'] = f"Expected Revenue: {vals['expected_revenue']}"
        else:
            raise UserError("Expected Revenue must be greater than 5000")
        print("self.expected_revenue:", self.expected_revenue)
        print("vals.expected_revenue:", vals.get('expected_revenue'))
        return super(CustomLead, self).write(vals)

