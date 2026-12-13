from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError, AccessError


class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', index=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number', tracking=True)
    city = fields.Char(string='City')
    date_joined = fields.Date(
        string='Date Joined',
        default=fields.Date.today,
        readonly=True,
    )
    date_of_birth = fields.Date(string='Date of Birth')
    age = fields.Integer(string='Age')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    property_id = fields.Many2one('real_estate.property', string='Property')
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')    
    property_type = fields.Selection(
        [
            ('apartment', 'Apartment'),
            ('house', 'House'),
            ('villa', 'Villa'),
            ('commercial', 'Commercial'),
        ],
        string='Property Type',
        default='villa',
    )
    paid_amount= fields.Float(string='Total Paid Amount',compute='_compute_paid_amount')

    def _calculate_age(self, date_of_birth):
        dob = fields.Date.to_date(date_of_birth)
        today = fields.Date.today()
        return (
            today.year - dob.year
            - ((today.month, today.day) < (dob.month, dob.day))
        )

    def get_tenant_name(self):
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})
        for record in self:
            if record.active:
                record.notes = 'is active'
            else:
                record.notes = record.name

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('date_of_birth'):
                vals['age'] = self._calculate_age(vals['date_of_birth'])
            elif 'age' not in vals:
                vals['age'] = 0
        return super().create(vals_list)



    def write(self, vals):
        if 'date_of_birth' in vals:
            if vals['date_of_birth']:
                vals['age'] = self._calculate_age(vals['date_of_birth'])
            else:
                vals['age'] = 0
        return super().write(vals)



    def copy(self, default=None):
        default = dict(default or {})
        for record in self:
            if record.property_type == 'villa':
                raise UserError("You can't copy a villa.")
        default['notes'] = self.property_type
        return super().copy(default)


    @api.depends( 
    'lease_ids.monthly_rent',
    'lease_ids.deposit_paid',
    'lease_ids.state',)
    def _compute_paid_amount(self):
       for record in self:
        active_leases =record.lease_ids.filtered(
            lambda lease: lease.state == "active" )
        record.paid_amount=  sum( lease.monthly_rent + lease.deposit_paid
            for lease in active_leases)

    @api.onchange('property_type')
    def _onchange_property_type(self):
       for record in self:
        record.notes = record.property_type
