from odoo import fields, models, api
from odoo.exceptions import ValidationError


class Lease(models.Model):
    _name = 'lease'
    _description = 'Lease'
    _inherit = ['mail.thread','mail.activity.mixin']

    name = fields.Char(
        tracking=1,
        string="Lease Reference",
        readonly=True,
        copy=False,

    )
    property_id = fields.Many2one(
        'property',
        tracking=1,
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    tenant_id = fields.Many2one(
        'tenant',
        string='Tenant',
        tracking=1,
        required=True,
        ondelete='cascade',
        index=True
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True,tracking=1)


    start_date = fields.Date(string='Start Date',Tracking=1)
    end_date = fields.Date(string='End Date', required=True,tracking=1)
    monthly_rent = fields.Float(string='Monthly Rent')
    deposit_paid = fields.Float(string='Deposit Paid')
    notes=fields.Text(string=' Notes',tracking=1)

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for rec in self:
            if rec.start_date and rec.end_date and rec.start_date > rec.end_date:
                raise ValidationError("End Date must be greater than Start Date")

    def mark_as_draft(self):
        for rec in self:
            rec.write({'state':'draft'})

    def mark_as_active(self):
        for rec in self:
            rec.write({'state':'active'})

    def mark_as_at_risk(self):
        for rec in self:
            rec.write({'state':'at_risk'})

    def get_tenant_name(self):
        for rec in self:
            rec.write({'notes': rec.tenant_id.name})



    """Override create to generate lease reference"""
    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('lease.sequence')
        vals['start_date'] = fields.Date.today()

        vals['monthly_rent'] = self.env['property'].browse(vals.get('property_id')).price

        # if vals.get('monthly_rent', 0.0) <= 0:
        #     raise ValidationError("Monthly Rent must be greater than zero")

        vals['deposit_paid'] = vals.get('monthly_rent', 0.0) * 0.1
        vals['notes'] = (
            f"The Tenant Name : {self.env['tenant'].browse(vals.get('tenant_id')).name} And "
            f" The Property Name : {self.env['property'].browse(vals.get('property_id')).name}"
        )
        return super(Lease, self).create(vals)