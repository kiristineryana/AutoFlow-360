from odoo import models, fields


class AfPartsShortageWizard(models.TransientModel):
    _name = 'af.parts.shortage.wizard'
    _description = 'Parts Shortage Action'

    service_order_id  = fields.Many2one('af.service.order', required=True)
    shortage_line_ids = fields.Many2many('af.parts.request', string='Shortage Parts')
    action_type       = fields.Selection([
        ('wait',        'Wait for Stock'),
        ('alternative', 'Use Alternative Part'),
        ('order',       'Order from Supplier'),
        ('inform',      'Inform Customer'),
    ], default='inform', required=True)
    notes = fields.Text('Notes / Instructions')

    def action_confirm(self):
        for part in self.shortage_line_ids:
            if self.action_type == 'order':
                part.state = 'ordered'
            elif self.action_type == 'alternative' and part.alternative_part:
                part.notes = f"Using alternative: {part.alternative_part}"
        self.service_order_id.message_post(
            body=f"Parts shortage handled: {self.action_type}. {self.notes or ''}",
        )
        return {'type': 'ir.actions.act_window_close'}
