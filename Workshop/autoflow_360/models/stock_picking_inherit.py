from odoo import models, fields


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    service_order_ids = fields.Many2many('af.service.order', string='Service Orders')
