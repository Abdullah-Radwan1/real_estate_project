from odoo import models, fields, api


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
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        tracking=True,
        index=True
    )
    created_by = fields.Many2one(
    'res.users',
    string='Created By',
    required=True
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
    deposit_paid = fields.Float(string='Deposit Paid')
    today = fields.Date.today,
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

