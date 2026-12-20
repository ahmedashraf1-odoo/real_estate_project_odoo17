from datetime import date, timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError


class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Maintenance Request Name',  tracking=True)
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one( 'lease', domain="[('state','=','active')]", string='Lease', required=True,tracking=True)
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)

    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)

    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date(string='Scheduled Date')
    completion_date = fields.Date(string='Completion Date')
    actual_cost = fields.Float()
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost')
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')


    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = rec.actual_cost+rec.actual_cost*0.3

    # @api.onchange('scheduled_date')
    # def _onchange_scheduled_date(self):
    #     today = date.today()
    #     if self.scheduled_date and self.scheduled_date < today:
    #        raise UserError("Scheduled date cannot be in the past")

    @api.model_create_multi
    def create(self, vals_list):
        today = date.today()
        for vals in vals_list:
            vals['name'] = self.env['ir.sequence'].next_by_code('maintenance.request.sequence')

            if vals.get('scheduled_date'):
                vals['scheduled_date'] = fields.Date.to_date(vals['scheduled_date'])
                if vals['scheduled_date'] < today:
                    raise UserError("Scheduled date cannot be in the past")
            # لو اتعيّن يوزر وقت الإنشاء، الحالة تبقى assigned
            if vals.get('assigned_to') and vals.get('state', 'draft') in ('draft', 'submitted'):
                vals['state'] = 'assigned'
        return super().create(vals_list)

    def write(self, vals):
        today = date.today()
        if vals.get('scheduled_date'):
            vals['scheduled_date'] = fields.Date.to_date(vals['scheduled_date'])
            if vals['scheduled_date'] < today:
                raise UserError("Scheduled date cannot be in the past")

        res = super().write(vals)

        if 'assigned_to' in vals and 'state' not in vals:
            # اتعيّن يوزر: draft/submitted -> assigned
            to_assign = self.filtered(lambda r: r.assigned_to and r.state in ('draft', 'submitted'))
            if to_assign:
                to_assign.write({'state': 'assigned'})
            # اتشال اليوزر: assigned -> submitted
            to_unassign = self.filtered(lambda r: not r.assigned_to and r.state == 'assigned')
            if to_unassign:
                to_unassign.write({'state': 'submitted'})
        return res



    def _cron_check_scheduled_date(self):
        today = fields.Date.today()

        maintenance_requests = self.search([])

        for rec in maintenance_requests:

            if not rec.scheduled_date:
                rec.write({'scheduled_date': today + timedelta(days=1)})
            elif (
                    rec.scheduled_date < today and rec.state in ['draft', 'submitted', 'assigned', 'in_progress']
            ):
                rec.write({'state': 'done'})

        # today = fields.Date.today()
        #
        # maintenance_requests = self.search([('scheduled_date', '<', today), ('state', 'in', ['draft', 'submitted', 'assigned', 'in_progress'])])
        #
        # for rec in maintenance_requests:
        #
        #     if not rec.scheduled_date:
        #         rec.write({'scheduled_date': today + timedelta(days=1)})
        #     else:
        #         rec.write({'state': 'done'})


    def _cron_send_maintenance_requests(self):
        template = self.env.ref('real_estate_project.email_template_maintenance_requests')
        today = fields.Date.context_today(self).strftime('%d/%m/%Y')
        labels = dict(self._fields['issue_type'].selection)
        requests = self.search([
            ('assigned_to.email', '!=', False),
            ('state', 'in', ['assigned', 'in_progress']),
        ])

        for user in requests.assigned_to.filtered('email'):
            user_requests = requests.filtered(lambda r: r.assigned_to == user)
            lines = [{
                'tenant': r.tenant_id.name or '',
                'phone': r.tenant_phone or r.tenant_id.phone or '',
                'issue': labels.get(r.issue_type, ''),
            } for r in user_requests]

            template.with_context(requests=lines, today=today).send_mail(user.id,)

            for req in user_requests:
                req.message_post(
                    body="Email sent to %s" % user.name,
                    message_type='comment',
                    subtype_xmlid='mail.mt_note',
                )




























