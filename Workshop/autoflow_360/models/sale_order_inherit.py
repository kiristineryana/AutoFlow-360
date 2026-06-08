from odoo import models, fields


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    service_order_id = fields.Many2one('af.service.order', 'Service Order', copy=False)

    def action_view_service_order(self):
        return {
            'type':      'ir.actions.act_window',
            'res_model': 'af.service.order',
            'res_id':    self.service_order_id.id,
            'view_mode': 'form',
        }
