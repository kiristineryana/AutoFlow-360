from odoo import models, fields, api


class AfSendApprovalWizard(models.TransientModel):
    _name = 'af.send.approval.wizard'
    _description = 'Send Approval to Customer'

    service_order_id = fields.Many2one('af.service.order', required=True)
    partner_id       = fields.Many2one(related='service_order_id.partner_id')
    email_to         = fields.Char('Email To')
    job_line_ids     = fields.Many2many('af.job.line', string='Job Lines')
    message          = fields.Html('Message')

    @api.onchange('service_order_id')
    def _onchange_so(self):
        if self.service_order_id:
            self.email_to     = self.service_order_id.partner_id.email or ''
            self.job_line_ids = self.service_order_id.job_line_ids
            self.message = (
                f"<p>Dear {self.service_order_id.partner_id.name},</p>"
                f"<p>Please review and approve your vehicle service estimate.</p>"
                f"<p>Vehicle: <strong>{self.service_order_id.vehicle_id.name}</strong></p>"
                f"<p>Estimated Cost: <strong>{self.service_order_id.estimated_cost}</strong></p>"
            )

    def action_send_and_approve_all(self):
        self.service_order_id.job_line_ids.write({'approved': True})
        self.service_order_id.action_approve()
        return {'type': 'ir.actions.act_window_close'}

    def action_send_email(self):
        self.service_order_id.write({'approval_state': 'sent'})
        self.service_order_id.message_post(
            body=f'Approval request sent to {self.email_to}',
            subtype_xmlid='mail.mt_note',
        )
        return {'type': 'ir.actions.act_window_close'}
