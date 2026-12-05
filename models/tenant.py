from odoo import fields,models

class Tenant(models.Model):
    _name = 'tenant'
    _description = 'Tenant'
    _inherit=['mail.thread','mail.activity.mixin']


    name=fields.Char(string=' Tenant Name',required=True,index=True)
    email=fields.Char(string=' Tenant Email',required=True,index=True)
    phone=fields.Char(string=' Phone Number')
    mobile=fields.Char(string=' Mobile Number')
    city=fields.Char(string=' City')
    date_joined=fields.Date(string=' Date Joined',default=fields.Date.today(),readonly=True)
    date_of_birth=fields.Date(string=' Date Of Birth')
    notes=fields.Text(string=' Notes')
    active = fields.Boolean(string=' Active', default=True)
