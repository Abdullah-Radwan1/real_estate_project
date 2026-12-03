
from odoo import models, fields

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),

    ], string='Property Type', required=True)
      
    phone=fields.Char(required=True)
    
    def toggle_active(self):
        res = super(CrmLead, self).toggle_active()
        for rec in self:
            rec.write({'description': 'restored lesgooooo'})
        return res  

    