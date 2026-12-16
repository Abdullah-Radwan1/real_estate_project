from odoo import fields,api, models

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

