from odoo import models, fields, api


class AfTechnician(models.Model):
    _name = 'af.technician'
    _description = 'Workshop Technician'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    name = fields.Char('Full Name', required=True)
    employee_code = fields.Char('Employee Code')
    employee_id = fields.Many2one('hr.employee', string='HR Employee')
    user_id = fields.Many2one('res.users', string='Related User')
    partner_id = fields.Many2one('res.partner', string='Contact')
    phone = fields.Char('Phone')
    email = fields.Char('Email')
    image = fields.Binary('Photo', attachment=True)

    specialization = fields.Selection([
        ('general', 'General Mechanic'),
        ('electrical', 'Electrical / Diagnostics'),
        ('bodywork', 'Bodywork & Paint'),
        ('ac', 'AC & Climate'),
        ('brakes', 'Brakes & Suspension'),
        ('engine', 'Engine Specialist'),
        ('tyres', 'Tyres & Alignment'),
        ('express', 'Express Service'),
    ], string='Specialization', required=True, default='general')

    skill_tags = fields.Many2many('af.technician.skill', string='Skills')

    state = fields.Selection([
        ('available', 'Available'),
        ('busy', 'Busy'),
        ('on_leave', 'On Leave'),
        ('inactive', 'Inactive'),
    ], default='available', string='Status', tracking=True)

    active_jobs = fields.Integer('Active Jobs', compute='_compute_active_jobs')
    completed_jobs = fields.Integer('Completed Jobs', compute='_compute_completed_jobs')
    avg_completion_hours = fields.Float('Avg Completion (hrs)', compute='_compute_avg_hours')
    quality_score = fields.Float('Quality Score %', compute='_compute_quality_score')
    productivity_score = fields.Float('Productivity %', compute='_compute_productivity')

    service_order_ids = fields.One2many('af.service.order', 'technician_id', string='Assigned Jobs')
    notes = fields.Text('Notes')
    active = fields.Boolean(default=True)

    @api.depends('service_order_ids', 'service_order_ids.stage_id')
    def _compute_active_jobs(self):
        for rec in self:
            rec.active_jobs = len(rec.service_order_ids.filtered(
                lambda s: not s.stage_id.is_done and not s.stage_id.is_cancelled
            ))

    @api.depends('service_order_ids', 'service_order_ids.stage_id')
    def _compute_completed_jobs(self):
        for rec in self:
            rec.completed_jobs = len(rec.service_order_ids.filtered(
                lambda s: s.stage_id.is_done
            ))

    @api.depends('service_order_ids')
    def _compute_avg_hours(self):
        for rec in self:
            done = rec.service_order_ids.filtered(
                lambda s: s.stage_id.is_done and s.actual_hours
            )
            rec.avg_completion_hours = sum(done.mapped('actual_hours')) / len(done) if done else 0.0

    @api.depends('service_order_ids')
    def _compute_quality_score(self):
        for rec in self:
            rated = rec.service_order_ids.filtered(lambda s: s.feedback_ids)
            if rated:
                total = sum(f.rating_int for s in rated for f in s.feedback_ids)
                count = sum(len(s.feedback_ids) for s in rated)
                rec.quality_score = (total / (count * 5)) * 100 if count else 0.0
            else:
                rec.quality_score = 0.0

    @api.depends('active_jobs', 'completed_jobs')
    def _compute_productivity(self):
        for rec in self:
            total = rec.active_jobs + rec.completed_jobs
            rec.productivity_score = (rec.completed_jobs / total * 100) if total else 0.0


class AfTechnicianSkill(models.Model):
    _name = 'af.technician.skill'
    _description = 'Technician Skill Tag'

    name = fields.Char('Skill', required=True)
    color = fields.Integer('Color')
