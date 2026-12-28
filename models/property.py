from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import AccessError, ValidationError


class Property(models.Model):
    _name = 'property'
    _description = 'Real Estate Property'
    _inherit=['mail.thread','mail.activity.mixin']

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)
    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    bathrooms = fields.Integer(string='Bathrooms', required=True)
    created_date = fields.Date(string='Created Date', default=fields.Date.today, readonly=True)
    available_from = fields.Date(string='Available From')
    deposit_required = fields.Float(string='Security Deposit')

    available = fields.Boolean(string='Available', default=True, index=True,readonly=True)

    square_feet = fields.Float(string='Square Feet')
    agent_id=fields.Many2one('res.users',string='Agent', index=True)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ],string='Property Type',required=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    "Relationship between Property and Lease"
    lease_ids=fields.One2many('lease','property_id',string='Leases')
    external_id=fields.Char(string='External ID')
    created_from_api=fields.Boolean(string='Created By API ',readonly=True)
    # region _compute_monthly_revenue
    monthly_revenue = fields.Float(string='Monthly Revenue',compute='_compute_monthly_revenue')

    @api.depends('lease_ids.state','lease_ids.monthly_rent')
    def _compute_monthly_revenue(self ):
        for rec in self:
            active_leases=rec.lease_ids.filtered(lambda lease: lease.state != 'expired' and lease.state != 'cancelled')
            rec.monthly_revenue = sum(active_leases.mapped('monthly_rent'))

    # endregion

    # region Constraints
    @api.constrains('bedrooms', 'bathrooms')
    def _check_rooms(self):
        for rec in self:
            if rec.bedrooms <= 0 or rec.bathrooms <= 0:
                raise ValidationError("Number of bedrooms and bathrooms must be positive ")




    @api.constrains('price')
    def _check_price(self):
        for rec in self:
            if rec.price <= 0:
                raise ValidationError("Price must be positive")






    @api.constrains('available_from')
    def _check_available_from(self):
        today = fields.Date.today()
        for rec in self:
            if rec.available_from and rec.available_from < today:
                raise ValidationError("Available From date cannot be less than today ")

    # endregion

    # region mark_as_available
    def mark_as_available(self):
        """Mark property as available"""
        # if not self.env.user.has_group('real_estate_project.group_property_manager'):
        #     raise AccessError("Only Property Managers can mark properties as available.")
        for rec in self:
            rec.write({'available': True, 'description':rec.name})

    # endregion

    # region mark_as_not_available
    def mark_as_not_available(self):
        """Mark property as not available"""
        for rec in self:
            rec.write({'available': False ,'description': rec.name})

    # endregion

    # region display_available_property
    def display_available_property(self):
        available_property= self.search([('available','=',True)])
        print("Available Property",available_property.mapped('name'))
        for rec in self :
            rec.write({'description':available_property.mapped('name')})

    # endregion

    # region Override Copy
    def copy(self,default=None):
        default= {}
        default.update({'price':'0'})
        return super().copy(default)

    # endregion

    # region Lease Count
    lease_count = fields.Integer( string="Lease Count",compute="_compute_lease_count")
    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for rec in self:
            rec.lease_count = len(rec.lease_ids)

    # endregion

    # region Action View Leases By Smart Button
    # def action_view_leases(self):
    #     self.ensure_one()
    #
    #     return {
    #         'type': 'ir.actions.act_window',
    #         'name': 'Leases',
    #         'res_model': 'lease',
    #         'view_mode': 'tree,form',
    #         'domain': [('property_id', '=', self.id)],
    #         'context': {'default_property_id': self.id}
    #     }
    def action_view_leases(self):
            self.ensure_one()

            leases = self.env['lease'].search([
                ('property_id', '=', self.id)
            ])

            result = self.env['ir.actions.act_window']._for_xml_id(
                'real_estate_project.lease_action'
            )

            if len(leases) > 1:
                result['domain'] = [('id', 'in', leases.ids)]

            elif len(leases) == 1:
                result['views'] = [(self.env.ref('real_estate_project.lease_view_form').id, 'form')]
                result['res_id'] = leases.id

            else:
                result = {'type': 'ir.actions.act_window_close'}

            return result


    # endregion

    # Cron update monthly rent * 10%
    def _cron_update_monthly_rent(self):
        properties = self.search([('price', '>', 0)])
        for rec in properties:
            rec.price = rec.price * 1.1



    def action_available_properties(self):
       for rec in self:
           rec.available = True




    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate_project.action_report_property_summary').report_action(self)



    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/property/excel_export/{self.id}',
            'target': 'self',
        }
