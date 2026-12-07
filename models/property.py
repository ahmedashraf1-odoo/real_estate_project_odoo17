from odoo import models, fields, api

class Property(models.Model):
    _name = 'property'
    _description = 'Real Estate Property'
    _inherit=['mail.thread','mail.activity.mixin']

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)

    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True,readonly=True)

    square_feet = fields.Float(string='Square Feet')
    agent_id=fields.Many2one('res.users',string='Agent', index=True)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ],string='Property Type',required=True)

    def mark_as_available(self):
        """Mark property as available"""
        for rec in self:
            rec.write({'available': True, 'description':rec.name})


    def mark_as_not_available(self):
        """Mark property as not available"""
        for rec in self:
            rec.write({'available': False ,'description': rec.name})


    def display_available_property(self):
        available_property= self.search([('available','=',True)])
        print("Available Property",available_property.mapped('name'))
        for rec in self :
            rec.write({'description':available_property.mapped('name')})

    'override copy'
    def copy(self,default=None):
        default= {}
        default.update({'price':'0'})
        return super().copy(default)


