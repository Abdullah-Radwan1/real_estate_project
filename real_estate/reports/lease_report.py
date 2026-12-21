from odoo import api, models
from datetime import datetime, timedelta

class LeaseReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_lease_summary'
    _description = 'Lease Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Override to add custom data to report context
        """
        leases = self.env['real_estate.lease'].browse(docids).exists()
            
        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.lease',
            'docs': leases,
            'leases': leases,
            'report_date': datetime.now(),
            'total_payments': sum(leases.mapped('total_payments')),
            'total_maintenance': sum(leases.mapped('total_maintenance')),
        }