from odoo import fields,api, models
from odoo.exceptions import UserError, ValidationError, AccessError

class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'
    payment_method_id = fields.Many2one(
        'real_estate.payment.method',
        string='Payment Method',
        ondelete='restrict',
    )

    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade',   domain=[('state' , '=', 'active')])
    
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)


    @api.constrains('payment_method_id')
    def _check_prefered_payment_method(self):
     for record in self:
        if record.payment_method_id != record.lease_id.tenant_id.prefered_payment_method:
            raise ValidationError("Not the same prefered payment method")

