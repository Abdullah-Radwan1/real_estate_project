from odoo import api, models
from datetime import datetime, timedelta

class TenantReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_tenant_summary'
    _description = 'Tenant Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Override to add custom data to report context
        """
        tenants = self.env['real_estate.tenant'].browse(docids)
        related_leases = tenants.mapped('lease_ids').exists()    
        
        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.tenant',
            'docs': tenants,
            'leases':related_leases,
            'report_date': datetime.now(),
        }