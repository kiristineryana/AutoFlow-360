from odoo import models, fields, api


class AfInspection(models.Model):
    _name = 'af.inspection'
    _description = 'Vehicle Inspection Item'
    _order = 'category, sequence'

    service_order_id = fields.Many2one('af.service.order', string='Service Order', ondelete='cascade')
    category = fields.Selection([
        ('exterior', 'Exterior'),
        ('engine', 'Engine'),
        ('brakes', 'Brakes & Suspension'),
        ('electrical', 'Electrical'),
        ('interior', 'Interior'),
        ('tyres', 'Tyres'),
        ('fluids', 'Fluids'),
        ('other', 'Other'),
    ], string='Category', required=True, default='engine')
    sequence = fields.Integer(default=10)
    name = fields.Char('Inspection Point', required=True)
    result = fields.Selection([
        ('ok', 'OK'),
        ('attention', 'Needs Attention'),
        ('critical', 'Critical — Must Fix'),
        ('na', 'N/A'),
    ], string='Result', default='ok')
    notes = fields.Text('Notes')
    recommend_repair = fields.Boolean('Recommend Repair')
    photo = fields.Binary('Photo', attachment=True)
    technician_id = fields.Many2one('af.technician', string='Inspector')
