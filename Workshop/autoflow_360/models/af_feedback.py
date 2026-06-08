from odoo import models, fields, api


class AfFeedback(models.Model):
    _name = 'af.feedback'
    _description = 'Customer Feedback'
    _inherit = ['mail.thread']

    service_order_id = fields.Many2one('af.service.order', string='Service Order', required=True)
    partner_id = fields.Many2one('res.partner', string='Customer')
    date = fields.Date('Date', default=fields.Date.today)

    rating = fields.Selection([
        ('1', '1 - Very Poor'),
        ('2', '2 - Poor'),
        ('3', '3 - Average'),
        ('4', '4 - Good'),
        ('5', '5 - Excellent'),
    ], string='Overall Rating', required=True)
    rating_int = fields.Integer(compute='_compute_rating_int', store=True)

    service_quality = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Service Quality')
    communication = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Communication')
    value_for_money = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Value for Money')
    timeliness = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Timeliness')

    would_recommend = fields.Boolean('Would Recommend', default=True)
    comments = fields.Text('Comments')

    @api.depends('rating')
    def _compute_rating_int(self):
        for rec in self:
            rec.rating_int = int(rec.rating) if rec.rating else 0
