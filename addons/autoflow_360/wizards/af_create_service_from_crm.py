from odoo import models, fields, api


class AfCreateServiceFromCrm(models.TransientModel):
    _name = 'af.create.service.from.crm'
    _description = 'Create Service Order from CRM Lead'

    crm_lead_id       = fields.Many2one('crm.lead',    required=True)
    partner_id        = fields.Many2one('res.partner', required=True)
    vehicle_id        = fields.Many2one('af.vehicle',  required=True)
    complaint         = fields.Text('Complaint', required=True)
    priority          = fields.Selection([('0', 'Normal'), ('1', 'Urgent'), ('2', 'Critical')], default='0')
    promised_delivery = fields.Datetime('Promised Delivery')

    @api.onchange('crm_lead_id')
    def _onchange_crm(self):
        if self.crm_lead_id:
            self.partner_id = self.crm_lead_id.partner_id
            self.vehicle_id = self.crm_lead_id.vehicle_id
            self.complaint  = self.crm_lead_id.complaint_text or self.crm_lead_id.description

    def action_create(self):
        so = self.env['af.service.order'].create({
            'partner_id':        self.partner_id.id,
            'vehicle_id':        self.vehicle_id.id,
            'complaint':         self.complaint,
            'priority':          self.priority,
            'promised_delivery': self.promised_delivery,
            'crm_lead_id':       self.crm_lead_id.id,
        })
        won_stage = self.env['crm.stage'].search([('name', 'ilike', 'won')], limit=1)
        vals = {'service_order_id': so.id}
        if won_stage:
            vals['stage_id'] = won_stage.id
        self.crm_lead_id.write(vals)
        return {
            'type':      'ir.actions.act_window',
            'res_model': 'af.service.order',
            'res_id':    so.id,
            'view_mode': 'form',
        }
