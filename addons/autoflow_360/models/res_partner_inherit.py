from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    vehicle_ids       = fields.One2many('af.vehicle', 'partner_id', 'Vehicles')
    vehicle_count     = fields.Integer(compute='_compute_vehicle_count')
    service_order_ids = fields.One2many('af.service.order', 'partner_id', 'Service Orders')
    service_count     = fields.Integer(compute='_compute_service_count')

    def _compute_vehicle_count(self):
        for r in self:
            r.vehicle_count = len(r.vehicle_ids)

    def _compute_service_count(self):
        for r in self:
            r.service_count = len(r.service_order_ids)

    def action_view_vehicles(self):
        return {
            'type':      'ir.actions.act_window',
            'name':      'Vehicles',
            'res_model': 'af.vehicle',
            'view_mode': 'kanban,list,form',
            'domain':    [('partner_id', '=', self.id)],
            'context':   {'default_partner_id': self.id},
        }

    def action_view_service_orders(self):
        return {
            'type':      'ir.actions.act_window',
            'name':      'Service Orders',
            'res_model': 'af.service.order',
            'view_mode': 'list,form',
            'domain':    [('partner_id', '=', self.id)],
        }
