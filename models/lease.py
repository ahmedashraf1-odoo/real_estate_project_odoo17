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
    "Relationship between Lease and Property"
    property_id = fields.Many2one(
        'property',
        tracking=1,
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    "Relationship between Lease and Tenant"
    tenant_id = fields.Many2one(
        'tenant',
        string='Tenant',
        tracking=1,
        required=True,
        ondelete='cascade',
        index=True
    )
    payment_ids = fields.One2many('lease.payment', 'lease_id', string='Payments', readonly=True)
    maintenance_request_ids = fields.One2many(
        'maintenance.request',
        'lease_id')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True,tracking=1)


    start_date = fields.Date(string='Start Date',tracking=1)
    end_date = fields.Date(string='End Date', required=True,tracking=1)
    monthly_rent = fields.Float(string='Monthly Rent')
    deposit_paid = fields.Float(string='Deposit Paid')
    created_by=fields.Many2one('res.users', string='Created By')
    next_payment_date = fields.Date(string='next_payment_date')
    last_reminder_sent = fields.Date(string='Last Reminder Sent', readonly=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    notes=fields.Text(string=' Notes',tracking=1)


    # region _compute_Duration(Months)
    duration=fields.Integer(string='Duration(Months)',compute='_compute_duration',store=True)

    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        for rec in self:
            if rec.start_date and rec.end_date:
                rec.duration = (rec.end_date - rec.start_date).days//30
            else:
                rec.duration = 0

    # endregion

    # region _compute_total_payment
    total_payment = fields.Float(string='Total Payment', compute='_compute_total_payment', store=True)
    @api.depends('payment_ids.amount','payment_ids')
    def _compute_total_payment(self):
        for rec in self:
            rec.total_payment = sum(rec.payment_ids.mapped('amount'))

    # endregion

    # region _compute_total_maintenance_amount
    total_maintenance_amount = fields.Float(string='Total Maintenance Amount', compute='_compute_total_maintenance_amount', store=True)
    @api.depends('maintenance_request_ids.total_cost','maintenance_request_ids')
    def _compute_total_maintenance_amount(self):
        for rec in self:
            rec.total_maintenance_amount = sum(rec.maintenance_request_ids.mapped('total_cost'))
    # endregion

    # region _compute_active
    is_active=fields.Boolean(string='Is Active',tracking=1,compute='_compute_active')

    @api.depends('start_date', 'end_date','state')
    def _compute_active(self):
        today = fields.Date.today()
        for rec in self:
            if rec.state=='active'and rec.start_date and rec.end_date:
                rec.is_active = rec.start_date <= rec.end_date and rec.start_date <= today
            else:
                rec.is_active = False

    # endregion

    # region _onchange_monthly_rent
    @api.onchange('monthly_rent')
    def _onchange_monthly_rent(self):
            if self.monthly_rent and not self.deposit_paid:
                self.deposit_paid = self.monthly_rent

    # endregion

    # region @api.constrains)
    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for rec in self:
            if rec.start_date and rec.end_date and rec.start_date > rec.end_date:
                raise ValidationError("End Date must be greater than Start Date")




    # endregion

    # region mark_as_draft
    def mark_as_draft(self):
        for rec in self:
            rec.write({'state':'draft'})

    # endregion

    # region mark_as_active
    def mark_as_active(self):
        for rec in self:
            rec.write({'state':'active'})

    # endregion

    # region mark_as_at_risk
    def mark_as_at_risk(self):
        for rec in self:
            rec.write({'state':'at_risk'})

    # endregion

    # region get_tenant_name
    def get_tenant_name(self):
        for rec in self:
            rec.write({'notes': rec.tenant_id.name})
    # endregion

    # region Override Create
    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('lease.sequence')
        vals['start_date'] = fields.Date.today()

        vals['monthly_rent'] = self.env['property'].browse(vals.get('property_id')).price

        # if vals.get('monthly_rent', 0.0) <= 0:
        #     raise ValidationError("Monthly Rent must be greater than zero")
        if self.env.user.has_group('real_estate_project.group_tenant_manager'):
            vals['deposit_paid'] = vals.get('monthly_rent', 0.0) * 0.2
        elif self.env.user.has_group('real_estate_project.group_tenant'):
            vals['deposit_paid'] = vals.get('monthly_rent', 0.0) * 0.1

        vals['notes'] = (
            f"The Tenant Name : {self.env['tenant'].browse(vals.get('tenant_id')).name} And "
            f" The Property Name : {self.env['property'].browse(vals.get('property_id')).name}"
        )
        return super(Lease, self).create(vals)

    # endregion


    def send_reminder_email(self):
        template_xml_id = 'real_estate_project.email_template_payment_upcoming'
        if not template_xml_id:
            return

        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue
            template.send_mail(lease.id, force_send=True)
            lease.last_reminder_sent = fields.Date.today()



    # Cron Auto Expire Leases
    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search([('end_date', '<', today),])
        for lease in expired_leases:
            lease.write({'state': 'expired'})



    def action_print_lease_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate_project.action_report_lease_summary').report_action(self)
