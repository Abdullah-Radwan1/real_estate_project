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
    partner_id = fields.Many2one(
        'res.partner',
        string='Portal User',
        ondelete='set null',
        index=True,
    )
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number', tracking=True)
    city = fields.Char(string='City')
    external_id = fields.Char(required=True)
    created_by_api = fields.Boolean(string='created by api', default=False, index=True)

    date_joined = fields.Date(
        string='Date Joined',
        default=fields.Date.today,
        readonly=True,
    )
    date_of_birth = fields.Date(string='Date of Birth')
    age = fields.Integer(string='Age')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    prefered_payment_method = fields.Many2one(
        'real_estate.payment.method',
        string='Payment Method',
        ondelete='restrict',
    )
    property_id = fields.Many2one('real_estate.property', string='Property')
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')  
    leases_count = fields.Integer(
            string='Tenants',
            compute='_compute_leases_count'
        )  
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
    user_id = fields.Many2one('res.users', string='Related User', index=True)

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
        for record in self:
         
         if 'date_of_birth' in vals:
            if vals['date_of_birth']:
                vals['age'] = self._calculate_age(vals['date_of_birth'])
            else:
                vals['age'] = 0
        return super().write(vals)


        
    # @api.constrains("age",'phone')
    # def check_age_and_phone(self):
    #  for record in self:
    #             if record.age == record.phone:
    #                  raise ValidationError("noo phone and age must not be the same")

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

    @api.onchange('property_type', 'active')
    def _onchange_property_type(self):
     for record in self:
        if record.active:
            record.notes = dict(record._fields['property_type'].selection).get(record.property_type)
        else:
            record.notes = False

    # homework


    @api.depends('lease_ids')
    @api.constrains('age')
    def _compute_leases_count(self):
            for record in self:
                record.leases_count = len(record.lease_ids)


    @api.constrains('age')
    def _check(self):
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
            'target':'new',
            'context': {
                'default_property_id': self.id
            }
        }
    _sql_constraints = [
        ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
    ]

    def action_print_tenant_summary(self):
            self.ensure_one()
            return self.env.ref('real_estate.action_report_tenant_summary').report_action(self)