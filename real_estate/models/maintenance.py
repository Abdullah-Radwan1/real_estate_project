from odoo import fields,api,models
from odoo.exceptions import UserError,AccessError
from datetime import timedelta

class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    
    name = fields.Char(string='Maintenance Reference', required=True, readonly=True, default='New')
    lease_id = fields.Many2one(
        'real_estate.lease',
        string='Lease',
        required=True,
        ondelete='restrict',
        tracking=True,
        domain=[('state' , '=', 'active')]
    )
    property_id = fields.Many2one(
        related='lease_id.property_id',
        string='Property',
        store=True,
    )
    tenant_id = fields.Many2one(
        related='lease_id.tenant_id',
        string='Tenant',
        store=True,
    )
    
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
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')
    
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost')




    @api.depends('actual_cost')
    def _compute_total_cost(self):
     for request in self:
        request.total_cost = request.actual_cost + request.actual_cost * 0.3


    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals.get('name') == 'New':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('real_estate.maintenance')
                    or 'New'
                )
        return super().create(vals_list)
    def _cron_maintenance_status(self):
 
     today = fields.Date.today()
     tomorrow = today + timedelta(days=1)

     maintenance_requests = self.search([])

     for request in maintenance_requests:

        if not request.scheduled_date:
            request.scheduled_date = tomorrow

        elif request.scheduled_date < today:
            request.state = 'assigned'

        elif request.scheduled_date == today:
            request.state = 'completed'

            
    def send_maintenance_requests(self):
        template = self.env.ref(
            'real_estate.email_maintenance_template',
        )
        if not template:
            raise UserError('Maintenance assignment email template is missing.')

        for request in self:
            if not request.assigned_to:
                request.message_post(
                    body='Could not send maintenance request: Assigned maintenance user is not found',
                    subtype_xmlid="mail.mt_note",
                )
                continue

            if not request.assigned_to.email:
                request.message_post(
                    body=f"Could not send maintenance request: User {request.assigned_to.name} has no email address.",
                    subtype_xmlid="mail.mt_note",
                )
                continue

            template.with_context(
                maintenance_requests=request.ids,
            ).send_mail(request.id, force_send=True)
            request.message_post(
                body=f"Email sent to {request.assigned_to.name}",
                subtype_xmlid="mail.mt_note",
            )
           
     
