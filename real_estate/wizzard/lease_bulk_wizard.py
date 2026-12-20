from odoo import fields, models
from odoo.exceptions import UserError


class LeaseBulkStatusWizard(models.TransientModel):
    _name = 'lease.bulk.status.wizard'
    _description = 'Bulk Change Lease Status Wizard'

    lease_ids = fields.Many2many(
        comodel_name='real_estate.lease',
        string='Leases',
        readonly=True,
    )

    new_state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('active', 'Active'),
            ('at_risk', 'At Risk'),
            ('expired', 'Expired'),
            ('cancelled', 'Cancelled'),
        ],
        string='New Status',
        required=True,
    )

    def action_change_state(self):
        self.ensure_one()

        if not self.lease_ids:
            raise UserError("Please select at least one lease.")

        self.lease_ids.write({
            'state': self.new_state,
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Status Updated',
                'message': (
                    f'Successfully updated {len(self.lease_ids)} leases.'
                ),
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }