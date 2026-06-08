from odoo import models, fields, api


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    vehicle_id          = fields.Many2one('af.vehicle', 'Vehicle')
    vehicle_make        = fields.Char('Vehicle Make')
    vehicle_model_name  = fields.Char('Vehicle Model')
    vehicle_plate       = fields.Char('License Plate')
    mileage             = fields.Integer('Mileage (km)')
    complaint_text      = fields.Text('Customer Complaint')

    service_order_id    = fields.Many2one('af.service.order', 'Service Order', copy=False)
    service_order_count = fields.Integer(compute='_compute_service_count')

    @api.depends('service_order_id')
    def _compute_service_count(self):
        for r in self:
            r.service_order_count = 1 if r.service_order_id else 0

    def action_convert_to_service_order(self):
        self.ensure_one()
        return {
            'type':      'ir.actions.act_window',
            'name':      'Create Service Order',
            'res_model': 'af.create.service.from.crm',
            'view_mode': 'form',
            'target':    'new',
            'context':   {'default_crm_lead_id': self.id},
        }

    def action_view_service_order(self):
        return {
            'type':      'ir.actions.act_window',
            'res_model': 'af.service.order',
            'res_id':    self.service_order_id.id,
            'view_mode': 'form',
        }
