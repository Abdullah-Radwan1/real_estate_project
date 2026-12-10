from odoo import models, fields, api
from odoo.exceptions import UserError,AccessError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'
    occupied = fields.Boolean(string='Occupied', default=False, index=True)
    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string='Square Feet')
    agent_id = fields.Many2one('res.users', string='Agent')
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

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

