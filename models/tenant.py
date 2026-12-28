from odoo import fields,models,api
from odoo.exceptions import ValidationError, AccessError

class Tenant(models.Model):
    _name = 'tenant'
    _description = 'Tenant'
    _inherit=['mail.thread','mail.activity.mixin']


    name=fields.Char(string=' Tenant Name',index=True,tracking=1)
    email=fields.Char(string=' Tenant Email',index=True,tracking=1)
    phone=fields.Char(string=' Phone Number')
    mobile=fields.Char(string=' Mobile Number')
    city=fields.Char(string=' City')
    date_joined=fields.Date(string=' Date Joined',tracking=1)
    date_of_birth=fields.Date(string=' Date Of Birth')
    age=fields.Integer(string=' Age',compute='_compute_age')
    notes=fields.Text(string=' Notes')
    preferred_payment_method = fields.Many2one('payment.methods', string=' Preferred Payment Method')
    created_from_api=fields.Boolean(string='Created By API ',readonly=True)

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type')
    active = fields.Boolean(string=' Active', default=True)
    user_id = fields.Many2one('res.users', string='Related User', index=True)
    'Relationship between Tenant and Lease'
    lease_ids=fields.One2many('lease','tenant_id',string='Leases')

    external_id=fields.Char(string='External ID')

    _sql_constraints = ([('unique_name', 'UNIQUE(name)', 'Tenant name must be unique.'),('unique_email', 'UNIQUE(email)', 'Tenant email must be unique')])

    # region _compute_age
    @api.depends('date_of_birth')
    def _compute_age(self):
        for rec in self:
            if rec.date_of_birth:
                today = fields.Date.today()
                age = today.year - rec.date_of_birth.year - ((today.month, today.day) < (rec.date_of_birth.month, rec.date_of_birth.day))
                rec.age = age
            else:
                rec.age = 0





    @api.constrains('age')
    def _check_age(self):
        for rec in self:
            if rec.age < 20:
                raise ValidationError("Age cannot be less than 20")



    @api.constrains('phone', 'mobile')
    def _check_phone_mobile(self):
        for rec in self:
            if rec.phone and rec.mobile and rec.phone == rec.mobile:
                raise ValidationError("Phone number and mobile number cannot be the same.")

    # endregion
    # region _compute_paid_amount
    paid_amount=fields.Float(string=' Paid Amount',compute='_compute_paid_amount')

    @api.depends('lease_ids.state','lease_ids.monthly_rent')
    def _compute_paid_amount(self):
        for rec in self:
                active_leases = rec.lease_ids.filtered(lambda lease: lease.state == 'active')
                rec.paid_amount=sum(active_leases.mapped('monthly_rent'))

    # endregion

    # region Onchange (Property_Type)
    @api.onchange('property_type')
    def _onchange_property_type(self):
        for rec in self:
            if rec.property_type:
                rec.notes=f"Property Type Is : {rec.property_type}"
            else:
                rec.notes=" Can Not Find Property Type"
    # endregion

    # region Get Tenant
    def get_tenant_name(self):
        if not self.env.user.has_group('real_estate_project.group_tenant_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for rec in self:
            if rec.active:
                rec.write({'notes': "Is Active"})
            else:
                rec.write({'notes': rec.name})
    # endregion

    # region Override Create
   # @api.model
    #def create(self,vals):
        #if vals.get('date_of_birth'):
        #    vals['age'] = fields.Date.today().year - fields.Date.to_date(vals['date_of_birth']).year

       # vals['date_joined']=fields.Date.today()

       # return super(Tenant, self).create(vals)

    # endregion

    # region Override Write
    # def write(self,vals):
    #     if vals.get('date_of_birth'):
    #         vals['age'] = fields.Date.today().year - fields.Date.to_date(vals['date_of_birth']).year
    #     # if not vals.get('email'):
    #     #     raise  ValidationError('Email Is Required')
    #     return super(Tenant, self).write(vals)
    # endregion

    # region Override Copy
    def copy(self,default=None):
        default = dict(default or {})
        if self.property_type=='villa':
            raise  ValidationError('You cannot copy Villa')
        else:
            default['notes']=self.property_type
        return super().copy(default)

    # endregion

    # region Lease Count
    lease_count = fields.Integer( string="Lease Count",compute="_compute_lease_count")
    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for rec in self:
            rec.lease_count = len(rec.lease_ids)

    # endregion

    # region Action View Leases
    def action_view_leases(self):
        """بتخليني اتاكد ان الميثود شغالة على ريكورد واحد بس"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Leases',
            'res_model': 'lease',
            'view_mode': 'tree,form',
            'domain': [('tenant_id', '=', self.id)],
            'context': {'default_tenant_id': self.id}
        }
    # endregion

    def action_print_tenant_summary(self):
        return self.env.ref(
            'real_estate_project.action_report_tenant_summary'
        ).report_action(self)



    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/tenant/excel_export/{self.id}',
            'target': 'self',
        }