from odoo import fields, models

class PaymentMethod(models.Model):
    _name = 'real_estate.payment.method'
    _description = 'Real Estate Payment Method'

    name = fields.Char(string='Payment Method', required=True)