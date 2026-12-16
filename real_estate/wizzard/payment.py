from odoo import api, fields, models


class LeasePaymentWizard(models.TransientModel):
    _name = 'lease.payment.wizard'
    _description = 'Lease Payment Wizard'

    lease_id = fields.Many2one(
        'real_estate.lease',
        string='Lease',
        required=True,
    )
    payment_method_id = fields.Many2one(
        'real_estate.payment.method',
        string='Payment Method',
        required=True,
    )
    amount = fields.Float(string='Amount', required=True)
    due_date = fields.Date(string='Due Date', default=fields.Date.context_today)
    payment_date = fields.Date(string='Payment Date', default=fields.Date.context_today)

    def action_confirm_payment(self):
     self.ensure_one()

     payment = self.env['lease.payment'].create({
        'lease_id': self.lease_id.id,
        'payment_method_id': self.payment_method_id.id,
        'amount': self.amount,
        'due_date': self.due_date,
        'payment_date': self.payment_date,
       })

     return {
        'type': 'ir.actions.act_window',
        'name': 'Payment',
        'res_model': 'lease.payment',
        'res_id': payment.id,
        'view_mode': 'form',
        'views': [(False, 'form')],
        'target': 'current',}
