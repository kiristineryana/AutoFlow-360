from odoo import models, fields, api
from odoo.exceptions import ValidationError


class AfVehicle(models.Model):
    _name = 'af.vehicle'
    _description = 'Vehicle Health Card'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    # Identity
    name = fields.Char('Vehicle Name', compute='_compute_name', store=True)
    license_plate = fields.Char('License Plate', required=True, tracking=True)
    vin = fields.Char('VIN Number', tracking=True)
    make = fields.Char('Make', required=True, tracking=True)
    model = fields.Char('Model', required=True, tracking=True)
    year = fields.Integer('Year', tracking=True)
    color = fields.Char('Color')
    fuel_type = fields.Selection([
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('hybrid', 'Hybrid'),
        ('electric', 'Electric'),
        ('lpg', 'LPG'),
    ], string='Fuel Type', default='petrol')
    mileage = fields.Integer('Current Mileage (km)', tracking=True)

    # Owner
    partner_id = fields.Many2one('res.partner', string='Owner', required=True, tracking=True)
    partner_phone = fields.Char(related='partner_id.phone', string='Phone')
    partner_email = fields.Char(related='partner_id.email', string='Email')

    # Status
    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('sold', 'Sold'),
    ], default='active', string='Status', tracking=True)

    # Service history
    service_order_ids = fields.One2many('af.service.order', 'vehicle_id', string='Service Orders')
    service_count = fields.Integer('Total Services', compute='_compute_service_count')
    last_service_date = fields.Date('Last Service Date', compute='_compute_last_service')
    next_service_date = fields.Date('Next Service Due', tracking=True)

    # Warranty
    warranty_expiry = fields.Date('Warranty Expiry')
    is_under_warranty = fields.Boolean('Under Warranty', compute='_compute_warranty')

    # CRM & Helpdesk links
    crm_lead_ids = fields.One2many('crm.lead', 'vehicle_id', string='CRM Leads')
    crm_lead_count = fields.Integer('Leads', compute='_compute_crm_lead_count')

    # Notes
    notes = fields.Html('Notes')
    image = fields.Binary('Vehicle Photo', attachment=True)
    active = fields.Boolean(default=True)

    @api.depends('license_plate', 'make', 'model')
    def _compute_name(self):
        for rec in self:
            parts = [rec.make, rec.model, rec.license_plate]
            rec.name = ' - '.join(filter(None, parts)) or 'New Vehicle'

    @api.depends('crm_lead_ids')
    def _compute_crm_lead_count(self):
        for rec in self:
            rec.crm_lead_count = len(rec.crm_lead_ids)

    @api.depends('service_order_ids')
    def _compute_service_count(self):
        for rec in self:
            rec.service_count = len(rec.service_order_ids)

    @api.depends('service_order_ids.date_completed')
    def _compute_last_service(self):
        for rec in self:
            completed = rec.service_order_ids.filtered(
                lambda s: s.stage_id.is_done and s.date_completed
            ).sorted('date_completed', reverse=True)
            rec.last_service_date = completed[0].date_completed if completed else False

    @api.depends('warranty_expiry')
    def _compute_warranty(self):
        today = fields.Date.today()
        for rec in self:
            rec.is_under_warranty = bool(rec.warranty_expiry and rec.warranty_expiry >= today)

    def action_view_service_orders(self):
        return {
            'name': f'Service Orders - {self.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'af.service.order',
            'view_mode': 'list,form,kanban',
            'domain': [('vehicle_id', '=', self.id)],
            'context': {'default_vehicle_id': self.id},
        }

    def action_new_service_order(self):
        return {
            'name': 'New Service Order',
            'type': 'ir.actions.act_window',
            'res_model': 'af.service.order',
            'view_mode': 'form',
            'context': {
                'default_vehicle_id': self.id,
                'default_partner_id': self.partner_id.id,
            },
        }
