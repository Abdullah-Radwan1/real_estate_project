from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError, AccessError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'
    occupied = fields.Boolean(string='Occupied', default=False, index=True)
    created_by_api = fields.Boolean(string='created by api', default=False, index=True)

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    image_1920 = fields.Image(string='Property Image', max_width=1920, max_height=1920)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    external_id = fields.Char(required=True)
    price = fields.Float(string='Monthly Rent', required=True)
    deposit_required = fields.Float(string='Security Deposit')  
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    bathrooms = fields.Integer(string='Bathrooms', default=1)
    available = fields.Boolean(string='Available', default=True, index=True) 
    available_from = fields.Date(string='Available From', index=True) 
    square_feet = fields.Float(string='Square Feet')
    agent_id = fields.Many2one('res.users', string='Agent')
    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases',readonly=True)  
    tenant_ids = fields.One2many(
    'real_estate.tenant',
    'property_id',
    string='Tenants'
)  
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

    _sql_constraints = [
        ('external_id_unique', 'UNIQUE(external_id)', 'External ID must be unique.')
    ]

    def is_available_for_period(self, start_date, end_date):
        self.ensure_one()
        overlapping_leases = self.lease_ids.filtered(
            lambda lease: lease.state == 'active'
            and lease.start_date
            and lease.end_date
            and lease.start_date <= end_date
            and lease.end_date >= start_date
        )
        return self.available and not overlapping_leases

    def mark_as_available(self):
        """Mark property as available"""
        for record in self:
            record.write({
                'available': True,
                'description': record.name,
            })

    def mark_as_occupied(self):
        """Mark property as occupied"""
        for record in self:
            record.write({
                'occupied': False,
                "description":record.name
                
            })


    def get_available_properties(self):
        available_properties =  self.search([('available', '=', True)])      
        print("Available Properties:", available_properties.mapped('name'))  
        for record in self:
            record.write({
                "description":available_properties.mapped('name')   
                
            })


    def copy(self,default=None):
        default = dict(default or {})
        for record in self:
            if (
                record.property_type == 'villa'
            ):
                raise UserError('You cannot duplicate a record for a Villa.')
        return super().copy(default)       

    leases_count = fields.Integer(
        string='Tenants',
        compute='_compute_leases_count'
    )
    @api.depends('lease_ids')
    def _compute_leases_count(self):
        for record in self:
            record.leases_count = len(record.lease_ids)
    def action_view_tenants(self):
     self.ensure_one()

     return {
        'type': 'ir.actions.act_window',
        'name': 'Leases',
        'res_model': 'real_estate.lease',
        'view_mode': 'list,form',
        'domain': [('property_id', '=', self.id)],
        'context': {
            'default_property_id': self.id
        }
    }

    def _cron_property(self):
     properties = self.search([])

     for prop in properties:
        prop.write({
            'price': prop.price * 1.1
        })
# 
    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        """Ensure end date is after start date"""
        for record in self:
            if record.start_date and record.end_date:
                if record.end_date <= record.start_date:
                    raise ValidationError("End date must be after start date")

    @api.constrains('bedrooms')
    def _check_bedrooms(self):
        for record in self:
                if record.bedrooms <= 5:
                    raise ValidationError("bedrooms must be more than 5")
    @api.constrains('available_from')
    def _check_available_from(self):
        for record in self:
                if record.available_from and record.available_from < fields.Date.today():
                    raise ValidationError("End date must be after start date")
    @api.constrains('price')
    def _check_price(self):
        for record in self:
                if record.price <= 500:
                    raise ValidationError("price is low")


    def action_mark_as_true(self):
     self.write({
        'available': True,
     })


     return {
        'type': 'ir.actions.client',
        'tag': 'display_notification',
        'params': {
            'title': 'Assignments Complete',
            'message': f'Successfully marked them as available.',
            'type': 'success',
            'sticky': False,
        }
    }
    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)