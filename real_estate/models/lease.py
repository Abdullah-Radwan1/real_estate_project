from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError, AccessError

class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    _inherit = ['mail.thread', 'mail.activity.mixin'] 
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    deposit_paid = fields.Float(string='Deposit Paid')
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        tracking=True,
        index=True
    )
    total_payments = fields.Float(
        compute='_compute_total_payments',
        string='Total Paid',
    )
    duration_months = fields.Integer(string='Duration (Months)', compute='_compute_duration', store=True)
    is_active = fields.Boolean(string='Currently Active', compute='_compute_is_active')
    
    payment_ids = fields.One2many(
        'lease.payment',
        'lease_id',
        string='Payments',
        readonly=True,
    )

    created_by = fields.Many2one(
    'res.users',
    string='Created By',
    required=True,
    default=lambda self: self.env.user,
    readonly=True, 
)
    notes = fields.Text(string="Notes")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)
    start_date = fields.Date(
      string="Start Date",readonly=True,tracking=True)
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    total_maintenance = fields.Float(
    compute='_compute_total_maintenance',
    string='Total Maintenance',
)
    today = fields.Date.today,
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    maintenance_ids = fields.One2many(
        'maintenance.request',
        'lease_id',
        string='Maintenances',
        readonly=True,
    )
    next_payment_date = fields.Date(string='Last Reminder Sent')
    last_reminder_date = fields.Date(string='Last Reminder Sent', readonly=True)



    @api.depends('maintenance_ids.actual_cost')
    def _compute_total_maintenance(self):
     for lease in self:
        lease.total_maintenance = sum(
            lease.maintenance_ids.mapped('total_cost')
        )
    @api.depends('payment_ids.amount')
    def _compute_total_payments(self):
        for lease in self:
            paid_payments = lease.payment_ids.filtered(
                lambda payment: payment.payment_date
            )
            lease.total_payments = sum(paid_payments.mapped('amount'))
    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0
    @api.depends('start_date', 'end_date', 'state')
    def _compute_is_active(self):
        """Check if lease is currently active"""
        today = fields.Date.today()
        for record in self:
            if record.state == 'active' and record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
            else:
                record.is_active = False
    @api.onchange('monthly_rent')
    def _onchange_monthly_rent(self):
        """Set deposit as one month rent."""
        if self.monthly_rent and not self.deposit_paid:
            self.deposit_paid = self.monthly_rent

    def make_active(self):
        for record in self:
            record.state = 'active'
    def make_at_risk(self):
         for record in self:
             record.state = 'at_risk'
    def make_draft(self):
         for record in self:
             record.state = 'draft'
    def get_tenant_name(self):
          for record in self:
            record.write({
                           "notes":record.tenant_id.name   
                           
                       })
                
    
    @api.model
    def create(self, vals):
        """Generate lease reference and populate lease information."""


        # Get the selected property
        property_record = self.env['real_estate.property'].browse(
            vals.get('property_id')
        )

        # Get the selected tenant
        tenant_record = self.env['real_estate.tenant'].browse(
            vals.get('tenant_id')
        )

        # Get property price and tenant name
        price = property_record.price
        tenant_name = tenant_record.name

        # Set lease values
        vals['monthly_rent'] = price
        vals['name'] = (
            self.env['ir.sequence'].next_by_code('real_estate.lease')
            or 'New'
        )
        vals['start_date'] = fields.Date.today()
        if self.env.user.has_group('real_estate.group_tenant_manager'):
            vals['deposit_paid'] = price * 0.2
        elif self.env.user.has_group('real_estate.group_tenant'): 
            vals['deposit_paid'] = price * 0.1

        # vals['deposit_paid'] = price * 0.1

        # Populate Notes
        vals['notes'] = (
            f"Tenant: {tenant_name}\n"
            f"Property: {property_record.name}\n"
            f"Monthly Rent: {price}"
        )

        return super().create(vals)

    def action_view_payment(self):
     self.ensure_one()

     return {
        'type': 'ir.actions.act_window',
        'name': 'Payment',
        'res_model': 'lease.payment',
        'view_mode': 'list,form',
        'domain': [('lease_id', '=', self.id)],
        'context': {
            'default_lease_id': self.id
        }
    }


    def send_reminder_email(self):
        template_xml_id = 'real_estate.email_template_payment_upcoming'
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
            lease.last_reminder_date = fields.Date.today()

    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search([
            ('end_date', '<', today),
        ])
        for lease in expired_leases:
            lease.write({'state': 'expired'})

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        """Ensure end date is after start date"""
        for record in self:
            if record.start_date and record.end_date:
                if record.end_date <= record.start_date:
                    raise ValidationError("End date must be after start date")


    def action_print_lease_summary(self):
         self.ensure_one()
         return self.env.ref('real_estate.action_report_lease_summary').report_action(self)