from odoo import models, fields, api, _
from odoo.exceptions import UserError


class AfServiceStage(models.Model):
    _name = 'af.service.stage'
    _description = 'Service Order Stage'
    _order = 'sequence, id'

    name = fields.Char('Stage Name', required=True)
    sequence = fields.Integer(default=10)
    description = fields.Text('Description')
    is_done = fields.Boolean('Completed Stage')
    is_cancelled = fields.Boolean('Cancelled Stage')
    fold = fields.Boolean('Folded in Kanban')
    color = fields.Integer('Color Index')
    require_approval = fields.Boolean('Requires Customer Approval')
    require_parts = fields.Boolean('Requires Parts Confirmation')


class AfServiceOrder(models.Model):
    _name = 'af.service.order'
    _description = 'Service Order'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'id desc'

    # Reference
    name = fields.Char('Order Reference', default='New', readonly=True, copy=False)

    # Customer & Vehicle
    partner_id = fields.Many2one('res.partner', string='Customer', required=True, tracking=True)
    vehicle_id = fields.Many2one('af.vehicle', string='Vehicle', required=True, tracking=True,
                                 domain="[('partner_id', '=', partner_id)]")
    vehicle_make = fields.Char(related='vehicle_id.make', string='Make')
    vehicle_model = fields.Char(related='vehicle_id.model', string='Model')
    vehicle_plate = fields.Char(related='vehicle_id.license_plate', string='Plate')
    mileage_in = fields.Integer('Mileage In (km)', tracking=True)

    # Stage / Status
    stage_id = fields.Many2one('af.service.stage', string='Stage',
                               default=lambda self: self._default_stage(),
                               tracking=True, group_expand='_read_group_stage_ids',
                               copy=False)
    kanban_state = fields.Selection([
        ('normal', 'In Progress'),
        ('done', 'Ready'),
        ('blocked', 'Blocked'),
    ], string='Kanban State', default='normal', tracking=True)

    # Dates
    date_received = fields.Datetime('Date Received', default=fields.Datetime.now, tracking=True)
    promised_delivery = fields.Datetime('Promised Delivery', tracking=True)
    date_completed = fields.Date('Date Completed', tracking=True)

    # Priority
    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Urgent'),
        ('2', 'Critical'),
    ], default='0', string='Priority', tracking=True)

    # Drop-off type
    drop_type = fields.Selection([
        ('waiting', 'Customer Waiting'),
        ('dropoff', 'Drop-off'),
        ('fleet', 'Fleet Vehicle'),
    ], string='Drop Type', default='dropoff')

    # Complaint / Description
    complaint = fields.Text('Customer Complaint', required=True)
    advisor_notes = fields.Html('Advisor Notes')

    # Assignment
    technician_id = fields.Many2one('af.technician', string='Assigned Technician', tracking=True)

    # Inspection
    inspection_ids = fields.One2many('af.inspection', 'service_order_id', string='Inspection Items')
    inspection_done = fields.Boolean('Inspection Completed', tracking=True)

    # Customer Approval
    approval_state = fields.Selection([
        ('pending', 'Pending'),
        ('sent', 'Sent to Customer'),
        ('approved', 'Approved'),
        ('partial', 'Partially Approved'),
        ('rejected', 'Rejected'),
    ], default='pending', string='Approval Status', tracking=True)
    approval_date = fields.Datetime('Approved On')
    approval_notes = fields.Text('Approval Notes')

    # Parts
    parts_request_ids = fields.One2many('af.parts.request', 'service_order_id', string='Parts Requests')
    parts_state = fields.Selection([
        ('not_requested', 'Not Requested'),
        ('requested', 'Requested'),
        ('partial', 'Partially Available'),
        ('ready', 'All Ready'),
        ('shortage', 'Shortage'),
    ], default='not_requested', string='Parts Status', compute='_compute_parts_state', store=True)

    # Job Lines
    job_line_ids = fields.One2many('af.job.line', 'service_order_id', string='Job Lines')

    # Financial
    estimated_cost = fields.Float('Estimated Cost', compute='_compute_estimated_cost', store=True)
    actual_hours = fields.Float('Actual Hours')

    # Feedback
    feedback_ids = fields.One2many('af.feedback', 'service_order_id', string='Feedback')
    has_feedback = fields.Boolean(compute='_compute_has_feedback')

    # Service Intelligence Score
    intelligence_score = fields.Integer(
        'Service Intelligence Score', compute='_compute_intelligence_score', store=True
    )
    score_color = fields.Char('Score Color', compute='_compute_score_color')
    score_label = fields.Char('Score Label', compute='_compute_score_label')
    delay_risk = fields.Boolean('Delay Risk', compute='_compute_delay_risk', store=True)

    # Sale Order link
    sale_order_id = fields.Many2one('sale.order', string='Sale Order', copy=False)
    invoice_ids = fields.Many2many('account.move', string='Invoices', copy=False)
    invoice_count = fields.Integer(compute='_compute_invoice_count')

    # Extended integration fields
    advisor_id = fields.Many2one('res.users', string='Service Advisor', tracking=True)
    crm_lead_id = fields.Many2one('crm.lead', string='CRM Lead', copy=False)
    project_id = fields.Many2one('project.project', string='Project', copy=False)
    task_id = fields.Many2one('project.task', string='Task', copy=False)
    stock_picking_ids = fields.Many2many('stock.picking', string='Parts Pickings', copy=False)
    avg_rating = fields.Float('Average Rating', compute='_compute_avg_rating', store=True)
    approval_token = fields.Char('Approval Token', copy=False, readonly=True)

    active = fields.Boolean(default=True)

    def _default_stage(self):
        return self.env['af.service.stage'].search([], order='sequence', limit=1)

    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        return self.env['af.service.stage'].search([], order='sequence')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('af.service.order') or 'New'
        return super().create(vals_list)

    @api.depends('parts_request_ids', 'parts_request_ids.state')
    def _compute_parts_state(self):
        for rec in self:
            parts = rec.parts_request_ids
            if not parts:
                rec.parts_state = 'not_requested'
            elif all(p.state == 'available' for p in parts):
                rec.parts_state = 'ready'
            elif any(p.state == 'shortage' for p in parts):
                rec.parts_state = 'shortage'
            elif any(p.state == 'available' for p in parts):
                rec.parts_state = 'partial'
            else:
                rec.parts_state = 'requested'

    @api.depends('job_line_ids', 'job_line_ids.price_subtotal')
    def _compute_estimated_cost(self):
        for rec in self:
            rec.estimated_cost = sum(rec.job_line_ids.mapped('price_subtotal'))

    @api.depends('feedback_ids')
    def _compute_has_feedback(self):
        for rec in self:
            rec.has_feedback = bool(rec.feedback_ids)

    @api.depends('invoice_ids')
    def _compute_invoice_count(self):
        for rec in self:
            rec.invoice_count = len(rec.invoice_ids)

    @api.depends('feedback_ids', 'feedback_ids.rating_int')
    def _compute_avg_rating(self):
        for rec in self:
            ratings = rec.feedback_ids.mapped('rating_int')
            rec.avg_rating = sum(ratings) / len(ratings) if ratings else 0.0

    @api.depends(
        'approval_state', 'parts_state', 'technician_id',
        'promised_delivery', 'priority', 'stage_id'
    )
    def _compute_intelligence_score(self):
        for rec in self:
            score = 0

            approval_map = {'approved': 25, 'partial': 15, 'sent': 10, 'pending': 5, 'rejected': 0}
            score += approval_map.get(rec.approval_state, 5)

            parts_map = {'ready': 25, 'partial': 15, 'requested': 10, 'not_requested': 10, 'shortage': 0}
            score += parts_map.get(rec.parts_state, 10)

            score += 20 if rec.technician_id else 0

            if rec.promised_delivery and not rec.stage_id.is_done:
                now = fields.Datetime.now()
                delta = (rec.promised_delivery - now).total_seconds() / 3600
                if delta > 4:
                    score += 20
                elif delta > 2:
                    score += 12
                elif delta > 0:
                    score += 5
                else:
                    score += 0
            elif rec.stage_id.is_done:
                score += 20
            else:
                score += 10

            priority_map = {'0': 10, '1': 5, '2': 0}
            score += priority_map.get(rec.priority, 10)

            rec.intelligence_score = min(score, 100)

    @api.depends('intelligence_score')
    def _compute_score_color(self):
        for rec in self:
            if rec.intelligence_score >= 90:
                rec.score_color = '#1A8C5B'
            elif rec.intelligence_score >= 60:
                rec.score_color = '#D4830A'
            else:
                rec.score_color = '#C0392B'

    @api.depends('intelligence_score')
    def _compute_score_label(self):
        for rec in self:
            if rec.intelligence_score >= 90:
                rec.score_label = 'On Track'
            elif rec.intelligence_score >= 60:
                rec.score_label = 'Needs Attention'
            else:
                rec.score_label = 'High Delay Risk'

    @api.depends('intelligence_score', 'promised_delivery', 'stage_id')
    def _compute_delay_risk(self):
        for rec in self:
            rec.delay_risk = (
                rec.intelligence_score < 60 and not rec.stage_id.is_done
            )

    # ── Actions ──────────────────────────────────────────

    def action_send_for_approval(self):
        self.ensure_one()
        if not self.job_line_ids:
            raise UserError(_('Please add at least one job line before sending for approval.'))
        self.write({'approval_state': 'sent'})
        self.message_post(
            body=_('Service estimate sent to customer for approval.'),
            subtype_xmlid='mail.mt_note'
        )
        return {
            'name': _('Send Approval to Customer'),
            'type': 'ir.actions.act_window',
            'res_model': 'af.customer.approval.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_service_order_id': self.id},
        }

    def action_approve(self):
        self.write({'approval_state': 'approved', 'approval_date': fields.Datetime.now()})
        self.message_post(body=_('Customer approved the service estimate.'))
        self._move_to_next_stage()

    def action_reject(self):
        self.write({'approval_state': 'rejected'})
        self.message_post(body=_('Customer rejected the service estimate.'))

    def action_start_inspection(self):
        self.inspection_done = False
        stage = self.env['af.service.stage'].search([('name', 'ilike', 'inspect')], limit=1)
        if stage:
            self.stage_id = stage

    def action_complete_inspection(self):
        self.write({'inspection_done': True})
        self.message_post(body=_('Vehicle inspection completed.'))

    def action_mark_done(self):
        stage = self.env['af.service.stage'].search([('is_done', '=', True)], limit=1)
        if stage:
            self.write({
                'stage_id': stage.id,
                'date_completed': fields.Date.today(),
                'kanban_state': 'done',
            })
        self.message_post(body=_('Service order completed. Vehicle ready for delivery.'))

    def action_create_invoice(self):
        self.ensure_one()
        lines = []
        for line in self.job_line_ids.filtered(lambda l: l.approved):
            lines.append((0, 0, {
                'name': line.name,
                'quantity': line.quantity,
                'price_unit': line.price_unit,
                'product_id': line.product_id.id if line.product_id else False,
            }))
        if not lines:
            raise UserError(_('No approved job lines to invoice.'))
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner_id.id,
            'invoice_line_ids': lines,
            'invoice_origin': self.name,
        })
        self.invoice_ids = [(4, invoice.id)]
        return {
            'name': _('Invoice'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'view_mode': 'form',
        }

    def action_view_invoices(self):
        return {
            'name': _('Invoices'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'list,form',
            'domain': [('id', 'in', self.invoice_ids.ids)],
        }

    def action_request_feedback(self):
        self.ensure_one()
        return {
            'name': _('Request Feedback'),
            'type': 'ir.actions.act_window',
            'res_model': 'af.feedback',
            'view_mode': 'form',
            'context': {
                'default_service_order_id': self.id,
                'default_partner_id': self.partner_id.id,
            },
            'target': 'new',
        }

    def action_view_score_details(self):
        return {
            'name': _('Intelligence Score'),
            'type': 'ir.actions.act_window',
            'res_model': 'af.service.order',
            'res_id': self.id,
            'view_mode': 'form',
        }

    def action_create_sale_order(self):
        self.ensure_one()
        if self.sale_order_id:
            return self.action_view_sale_order()
        lines = [(0, 0, {
            'product_id': line.product_id.id if line.product_id else False,
            'name': line.name,
            'product_uom_qty': line.quantity,
            'price_unit': line.price_unit,
        }) for line in self.job_line_ids.filtered(lambda l: l.approved)]
        sale = self.env['sale.order'].create({
            'partner_id': self.partner_id.id,
            'order_line': lines,
            'origin': self.name,
        })
        sale.service_order_id = self.id
        self.sale_order_id = sale.id
        return self.action_view_sale_order()

    def action_view_sale_order(self):
        self.ensure_one()
        return {
            'name': _('Sale Order'),
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order',
            'res_id': self.sale_order_id.id,
            'view_mode': 'form',
        }

    def action_send_approval(self):
        self.ensure_one()
        import uuid
        if not self.approval_token:
            self.approval_token = str(uuid.uuid4())
        self.write({'approval_state': 'sent'})
        return {
            'name': _('Send Approval'),
            'type': 'ir.actions.act_window',
            'res_model': 'af.send.approval.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_service_order_id': self.id},
        }

    def action_reserve_parts(self):
        self.ensure_one()
        shortage = self.parts_request_ids.filtered(lambda p: p.state == 'shortage')
        if shortage:
            return {
                'name': _('Parts Shortage'),
                'type': 'ir.actions.act_window',
                'res_model': 'af.parts.shortage.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_service_order_id': self.id},
            }
        self.message_post(body=_('Parts reserved successfully.'), subtype_xmlid='mail.mt_note')

    def action_create_task(self):
        self.ensure_one()
        if self.task_id:
            return self.action_view_task()
        if not self.project_id:
            project = self.env['project.project'].search([('name', '=', 'Workshop')], limit=1)
            if not project:
                project = self.env['project.project'].create({'name': 'Workshop'})
            self.project_id = project.id
        task = self.env['project.task'].create({
            'name': self.name,
            'project_id': self.project_id.id,
            'description': self.complaint,
            'user_ids': [(4, self.technician_id.user_id.id)] if self.technician_id.user_id else [],
        })
        self.task_id = task.id
        return self.action_view_task()

    def action_view_task(self):
        self.ensure_one()
        return {
            'name': _('Task'),
            'type': 'ir.actions.act_window',
            'res_model': 'project.task',
            'res_id': self.task_id.id,
            'view_mode': 'form',
        }

    def action_view_parts_pickings(self):
        return {
            'name': _('Parts Pickings'),
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'view_mode': 'list,form',
            'domain': [('id', 'in', self.stock_picking_ids.ids)],
        }

    def _move_to_next_stage(self):
        current_seq = self.stage_id.sequence
        next_stage = self.env['af.service.stage'].search(
            [('sequence', '>', current_seq), ('is_cancelled', '=', False)],
            order='sequence', limit=1
        )
        if next_stage:
            self.stage_id = next_stage


class AfJobLine(models.Model):
    _name = 'af.job.line'
    _description = 'Service Job Line'

    service_order_id = fields.Many2one('af.service.order', string='Service Order', ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Service / Product')
    name = fields.Char('Description', required=True)
    quantity = fields.Float('Qty', default=1.0)
    price_unit = fields.Float('Unit Price')
    price_subtotal = fields.Float('Subtotal', compute='_compute_subtotal', store=True)
    approved = fields.Boolean('Customer Approved', default=False)
    job_type = fields.Selection([
        ('labour', 'Labour'),
        ('parts', 'Parts / Materials'),
        ('inspection', 'Inspection'),
        ('other', 'Other'),
    ], default='labour', string='Type')
    technician_id = fields.Many2one('af.technician', string='Technician')
    estimated_hours = fields.Float('Est. Hours')

    @api.depends('quantity', 'price_unit')
    def _compute_subtotal(self):
        for rec in self:
            rec.price_subtotal = rec.quantity * rec.price_unit

    @api.onchange('product_id')
    def _onchange_product(self):
        if self.product_id:
            self.name = self.product_id.name
            self.price_unit = self.product_id.lst_price
