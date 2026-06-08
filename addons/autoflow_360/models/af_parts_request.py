from odoo import models, fields, api


class AfPartsRequest(models.Model):
    _name = 'af.parts.request'
    _description = 'Parts Request'
    _inherit = ['mail.thread']

    service_order_id = fields.Many2one('af.service.order', string='Service Order', ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Part', required=True)
    name = fields.Char(related='product_id.name', string='Part Name')
    part_number = fields.Char('Part Number')
    quantity_requested = fields.Float('Qty Requested', default=1.0)
    quantity_available = fields.Float('Qty Available', compute='_compute_availability')
    uom_id = fields.Many2one(related='product_id.uom_id', string='Unit')

    state = fields.Selection([
        ('requested', 'Requested'),
        ('available', 'Available'),
        ('partial', 'Partially Available'),
        ('shortage', 'Shortage'),
        ('ordered', 'Ordered from Supplier'),
    ], default='requested', string='Status', tracking=True)

    alternative_part = fields.Char('Alternative Part')
    notes = fields.Text('Notes')
    estimated_arrival = fields.Date('Estimated Arrival')

    @api.depends('product_id', 'quantity_requested')
    def _compute_availability(self):
        for rec in self:
            if rec.product_id:
                rec.quantity_available = rec.product_id.qty_available
            else:
                rec.quantity_available = 0.0

    @api.onchange('product_id', 'quantity_requested')
    def _onchange_check_stock(self):
        if self.product_id:
            self.quantity_available = self.product_id.qty_available
            if self.quantity_available >= self.quantity_requested:
                self.state = 'available'
            elif self.quantity_available > 0:
                self.state = 'partial'
            else:
                self.state = 'shortage'

    def action_check_stock(self):
        for rec in self:
            rec._onchange_check_stock()
