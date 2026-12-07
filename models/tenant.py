from odoo import fields,models
from odoo.exceptions import ValidationError

class Tenant(models.Model):
    _name = 'tenant'
    _description = 'Tenant'
    _inherit=['mail.thread','mail.activity.mixin']


    name=fields.Char(string=' Tenant Name',index=True)
    email=fields.Char(string=' Tenant Email',index=True)
    phone=fields.Char(string=' Phone Number')
    mobile=fields.Char(string=' Mobile Number')
    city=fields.Char(string=' City')
    date_joined=fields.Date(string=' Date Joined')
    date_of_birth=fields.Date(string=' Date Of Birth')
    age=fields.Integer(string=' Age')
    notes=fields.Text(string=' Notes')
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)
    active = fields.Boolean(string=' Active', default=True)
    def get_tenant_name(self):
        for rec in self:
            if rec.active:
                rec.write({'notes': "Is Active"})
            else:
                rec.write({'notes': rec.name})


    "Override create "
    def create(self,vals):
        if vals.get('date_of_birth'):
            vals['age'] = fields.Date.today().year - fields.Date.to_date(vals['date_of_birth']).year

        vals['date_joined']=fields.Date.today()

        return super(Tenant, self).create(vals)

    "override write "
    def write(self,vals):
        if vals.get('date_of_birth'):
            vals['age'] = fields.Date.today().year - fields.Date.to_date(vals['date_of_birth']).year
        return super(Tenant, self).write(vals)

    "Override copy "
    def copy(self,default=None):
        default = dict(default or {})
        if self.property_type=='villa':
            raise  ValidationError('You cannot copy Villa')
        else:
            default['notes']="Not Villa"
        return super().copy(default)