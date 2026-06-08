from odoo import models, fields, api, _


class AfCustomerApprovalWizard(models.TransientModel):
    _name = 'af.customer.approval.wizard'
    _description = 'Send Approval to Customer'

    service_order_id = fields.Many2one('af.service.order', string='Service Order', required=True)
    partner_id = fields.Many2one(related='service_order_id.partner_id')
    email_to = fields.Char('Send To Email', compute='_compute_email', store=True)
    message = fields.Html('Message', default="""
        <p>Dear Customer,</p>
        <p>Please review the attached service estimate and approve or reject the recommended jobs.</p>
        <p>Thank you for choosing our workshop.</p>
    """)
    job_line_ids = fields.Many2many(
        'af.job.line', string='Job Lines to Approve',
        compute='_compute_job_lines', store=True
    )

    @api.depends('service_order_id')
    def _compute_email(self):
        for rec in self:
            rec.email_to = rec.service_order_id.partner_id.email or ''

    @api.depends('service_order_id')
    def _compute_job_lines(self):
        for rec in self:
            rec.job_line_ids = rec.service_order_id.job_line_ids

    def action_send(self):
        self.service_order_id.write({'approval_state': 'sent'})
        self.service_order_id.message_post(
            body=_('Approval email sent to %s') % self.email_to,
            subtype_xmlid='mail.mt_note'
        )
        return {'type': 'ir.actions.act_window_close'}

    def action_approve_all(self):
        self.service_order_id.job_line_ids.write({'approved': True})
        self.service_order_id.action_approve()
        return {'type': 'ir.actions.act_window_close'}
