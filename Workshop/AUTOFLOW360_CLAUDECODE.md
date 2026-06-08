# AutoFlow 360 — Claude Code Build Instructions

## YOUR MISSION
Build a **complete, production-ready Odoo 17 custom module** called `autoflow_360`.  
It is a smart automotive workshop management system.  
Place the entire module inside:  
```
Desktop/odoo/server/Workshop/autoflow_360/
```

---

## MODULE OVERVIEW

**Technical name:** `autoflow_360`  
**Menu label:** AutoFlow 360  
**Icon:** Use a car/wrench SVG icon in static/description/icon.png (generate a simple one)  
**Odoo version:** 17.0  
**Dependencies:** `base`, `mail`, `product`, `account`, `sale`, `purchase`, `stock`, `project`, `helpdesk` (if available, else skip), `web`

---

## COMPLETE FILE STRUCTURE TO CREATE

```
autoflow_360/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── af_vehicle.py
│   ├── af_service_order.py
│   ├── af_inspection.py
│   ├── af_technician.py
│   ├── af_parts_request.py
│   └── af_feedback.py
├── views/
│   ├── af_vehicle_views.xml
│   ├── af_service_order_views.xml
│   ├── af_inspection_views.xml
│   ├── af_technician_views.xml
│   ├── af_parts_request_views.xml
│   ├── af_feedback_views.xml
│   ├── af_dashboard_views.xml
│   └── af_menus.xml
├── wizards/
│   ├── __init__.py
│   ├── af_customer_approval_wizard.py
│   └── af_customer_approval_wizard_views.xml
├── data/
│   ├── af_sequence_data.xml
│   └── af_stage_data.xml
├── security/
│   ├── ir.model.access.csv
│   └── af_security.xml
├── static/
│   └── description/
│       ├── icon.png
│       └── index.html
└── report/
    ├── af_service_order_report.xml
    └── af_service_order_report_template.xml
```

---

## 1. `__manifest__.py`

```python
{
    'name': 'AutoFlow 360',
    'version': '17.0.1.0.0',
    'summary': 'Smart Automotive Workshop Management System',
    'description': """
AutoFlow 360 — Smart Automotive Service Command Center
=======================================================
Complete workshop lifecycle management:
- Vehicle Health Cards
- Digital Inspection
- Customer Approval Portal
- Spare Parts Management
- Technician Assignment
- Service Intelligence Score
- Delay Prediction Alerts
- Invoicing & Feedback
    """,
    'author': 'AutoFlow 360',
    'category': 'Services/Field Service',
    'depends': ['base', 'mail', 'product', 'account', 'sale', 'stock', 'web'],
    'data': [
        'security/af_security.xml',
        'security/ir.model.access.csv',
        'data/af_sequence_data.xml',
        'data/af_stage_data.xml',
        'views/af_vehicle_views.xml',
        'views/af_technician_views.xml',
        'views/af_inspection_views.xml',
        'views/af_parts_request_views.xml',
        'views/af_service_order_views.xml',
        'views/af_feedback_views.xml',
        'views/af_dashboard_views.xml',
        'views/af_menus.xml',
        'wizards/af_customer_approval_wizard_views.xml',
        'report/af_service_order_report.xml',
        'report/af_service_order_report_template.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'autoflow_360/static/src/css/autoflow.css',
            'autoflow_360/static/src/js/autoflow_dashboard.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
```

---

## 2. MODELS

### `models/__init__.py`
```python
from . import af_vehicle
from . import af_service_order
from . import af_inspection
from . import af_technician
from . import af_parts_request
from . import af_feedback
```

---

### `models/af_vehicle.py` — Vehicle Health Card

```python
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
    make = fields.Char('Make', required=True, tracking=True)  # e.g. Toyota
    model = fields.Char('Model', required=True, tracking=True)  # e.g. Camry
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

    # Notes
    notes = fields.Html('Notes')
    image = fields.Binary('Vehicle Photo', attachment=True)
    active = fields.Boolean(default=True)

    @api.depends('license_plate', 'make', 'model')
    def _compute_name(self):
        for rec in self:
            parts = [rec.make, rec.model, rec.license_plate]
            rec.name = ' - '.join(filter(None, parts)) or 'New Vehicle'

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
```

---

### `models/af_technician.py` — Technician Profile

```python
from odoo import models, fields, api

class AfTechnician(models.Model):
    _name = 'af.technician'
    _description = 'Workshop Technician'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    name = fields.Char('Full Name', required=True)
    employee_id = fields.Char('Employee ID')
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
                total = sum(f.rating for s in rated for f in s.feedback_ids)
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
```

---

### `models/af_service_order.py` — Core Service Order

```python
from odoo import models, fields, api, _
from odoo.exceptions import UserError
import datetime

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

    # Which stages allow which actions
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

    # Job Lines (services to perform)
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

    @api.depends(
        'approval_state', 'parts_state', 'technician_id',
        'promised_delivery', 'priority', 'stage_id'
    )
    def _compute_intelligence_score(self):
        """
        Score = Approval (25) + Parts (25) + Technician (20) + Time (20) + Priority (10)
        """
        for rec in self:
            score = 0

            # Approval (25 pts)
            approval_map = {'approved': 25, 'partial': 15, 'sent': 10, 'pending': 5, 'rejected': 0}
            score += approval_map.get(rec.approval_state, 5)

            # Parts (25 pts)
            parts_map = {'ready': 25, 'partial': 15, 'requested': 10, 'not_requested': 10, 'shortage': 0}
            score += parts_map.get(rec.parts_state, 10)

            # Technician (20 pts)
            score += 20 if rec.technician_id else 0

            # Time remaining (20 pts)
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

            # Priority (10 pts)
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
        # Open wizard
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
```

---

### `models/af_inspection.py` — Digital Inspection Checklist

```python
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
```

---

### `models/af_parts_request.py` — Parts Readiness Engine

```python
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
```

---

### `models/af_feedback.py` — Customer Feedback

```python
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
```

---

## 3. WIZARDS

### `wizards/__init__.py`
```python
from . import af_customer_approval_wizard
```

### `wizards/af_customer_approval_wizard.py`
```python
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
```

---

## 4. DATA FILES

### `data/af_sequence_data.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="seq_service_order" model="ir.sequence">
        <field name="name">Service Order</field>
        <field name="code">af.service.order</field>
        <field name="prefix">AF/%(year)s/</field>
        <field name="padding">5</field>
        <field name="company_id" eval="False"/>
    </record>
</odoo>
```

### `data/af_stage_data.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="stage_booked" model="af.service.stage">
        <field name="name">Booked</field>
        <field name="sequence">1</field>
        <field name="color">0</field>
    </record>
    <record id="stage_received" model="af.service.stage">
        <field name="name">Vehicle Received</field>
        <field name="sequence">2</field>
        <field name="color">1</field>
    </record>
    <record id="stage_inspection" model="af.service.stage">
        <field name="name">Inspection</field>
        <field name="sequence">3</field>
        <field name="color">2</field>
    </record>
    <record id="stage_approval" model="af.service.stage">
        <field name="name">Awaiting Approval</field>
        <field name="sequence">4</field>
        <field name="require_approval">True</field>
        <field name="color">3</field>
    </record>
    <record id="stage_parts" model="af.service.stage">
        <field name="name">Parts Reserved</field>
        <field name="sequence">5</field>
        <field name="require_parts">True</field>
        <field name="color">4</field>
    </record>
    <record id="stage_wip" model="af.service.stage">
        <field name="name">Work in Progress</field>
        <field name="sequence">6</field>
        <field name="color">5</field>
    </record>
    <record id="stage_qc" model="af.service.stage">
        <field name="name">Quality Check</field>
        <field name="sequence">7</field>
        <field name="color">6</field>
    </record>
    <record id="stage_ready" model="af.service.stage">
        <field name="name">Ready for Delivery</field>
        <field name="sequence">8</field>
        <field name="color">7</field>
    </record>
    <record id="stage_invoiced" model="af.service.stage">
        <field name="name">Invoiced</field>
        <field name="sequence">9</field>
        <field name="color">8</field>
        <field name="is_done">True</field>
    </record>
    <record id="stage_feedback" model="af.service.stage">
        <field name="name">Feedback Collected</field>
        <field name="sequence">10</field>
        <field name="color">10</field>
        <field name="is_done">True</field>
        <field name="fold">True</field>
    </record>
    <record id="stage_cancelled" model="af.service.stage">
        <field name="name">Cancelled</field>
        <field name="sequence">99</field>
        <field name="is_cancelled">True</field>
        <field name="fold">True</field>
    </record>
</odoo>
```

---

## 5. SECURITY

### `security/af_security.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="module_af_category" model="ir.module.category">
        <field name="name">AutoFlow 360</field>
        <field name="sequence">100</field>
    </record>

    <record id="group_af_user" model="res.groups">
        <field name="name">Workshop User</field>
        <field name="category_id" ref="module_af_category"/>
    </record>

    <record id="group_af_advisor" model="res.groups">
        <field name="name">Service Advisor</field>
        <field name="category_id" ref="module_af_category"/>
        <field name="implied_ids" eval="[(4, ref('group_af_user'))]"/>
    </record>

    <record id="group_af_manager" model="res.groups">
        <field name="name">Workshop Manager</field>
        <field name="category_id" ref="module_af_category"/>
        <field name="implied_ids" eval="[(4, ref('group_af_advisor'))]"/>
    </record>
</odoo>
```

### `security/ir.model.access.csv`
```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_af_vehicle_user,af.vehicle user,model_af_vehicle,group_af_user,1,0,0,0
access_af_vehicle_advisor,af.vehicle advisor,model_af_vehicle,group_af_advisor,1,1,1,0
access_af_vehicle_manager,af.vehicle manager,model_af_vehicle,group_af_manager,1,1,1,1
access_af_service_order_user,af.service.order user,model_af_service_order,group_af_user,1,0,0,0
access_af_service_order_advisor,af.service.order advisor,model_af_service_order,group_af_advisor,1,1,1,0
access_af_service_order_manager,af.service.order manager,model_af_service_order,group_af_manager,1,1,1,1
access_af_service_stage_manager,af.service.stage manager,model_af_service_stage,group_af_manager,1,1,1,1
access_af_service_stage_user,af.service.stage user,model_af_service_stage,group_af_user,1,0,0,0
access_af_job_line_advisor,af.job.line advisor,model_af_job_line,group_af_advisor,1,1,1,1
access_af_job_line_user,af.job.line user,model_af_job_line,group_af_user,1,0,0,0
access_af_inspection_advisor,af.inspection advisor,model_af_inspection,group_af_advisor,1,1,1,1
access_af_inspection_user,af.inspection user,model_af_inspection,group_af_user,1,0,0,0
access_af_technician_advisor,af.technician advisor,model_af_technician,group_af_advisor,1,1,1,0
access_af_technician_manager,af.technician manager,model_af_technician,group_af_manager,1,1,1,1
access_af_technician_user,af.technician user,model_af_technician,group_af_user,1,0,0,0
access_af_technician_skill_manager,af.technician.skill manager,model_af_technician_skill,group_af_manager,1,1,1,1
access_af_technician_skill_user,af.technician.skill user,model_af_technician_skill,group_af_user,1,0,0,0
access_af_parts_request_advisor,af.parts.request advisor,model_af_parts_request,group_af_advisor,1,1,1,1
access_af_parts_request_user,af.parts.request user,model_af_parts_request,group_af_user,1,0,0,0
access_af_feedback_advisor,af.feedback advisor,model_af_feedback,group_af_advisor,1,1,1,0
access_af_feedback_user,af.feedback user,model_af_feedback,group_af_user,1,0,0,0
access_af_approval_wizard,af.approval wizard,model_af_customer_approval_wizard,group_af_advisor,1,1,1,1
```

---

## 6. VIEWS

### `views/af_vehicle_views.xml`
Build these views for `af.vehicle`:

**Form view** must include:
- Top stat bar widgets: service_count (button to open orders), is_under_warranty (boolean badge), last_service_date
- Header buttons: `action_new_service_order` (primary button "New Service Order"), `action_view_service_orders`
- Image widget on left using `widget="image"` with placeholder
- Fields: license_plate, make, model, year, color, fuel_type, vin, mileage in a 2-column layout
- Partner block: partner_id, phone, email
- Dates block: last_service_date (readonly), next_service_date, warranty_expiry, is_under_warranty
- Tab: Service History → One2many of service_order_ids in list view (name, stage_id, date_received, technician_id, estimated_cost, priority)
- Tab: Notes → notes Html field
- Chatter at bottom

**List view:** license_plate, make, model, year, partner_id, last_service_date, next_service_date, service_count, state

**Kanban view:** show license plate big, make/model, owner, service count badge, warranty badge, colored state ribbon

**Search view:** search by license_plate, partner_id, make, model; filter by state, warranty expired, due for service

---

### `views/af_service_order_views.xml`
Build these views for `af.service.order`:

**Form view** must have:

HEADER:
- statusbar: stage_id with all stages
- Header buttons (left to right):
  - "Start Inspection" → `action_start_inspection` (invisible if inspection_done)
  - "Complete Inspection" → `action_complete_inspection` (visible if not inspection_done and stage is inspection)
  - "Send for Approval" → `action_send_for_approval` (primary, amber color)
  - "Approve" → `action_approve` (green, visible if approval_state = sent)
  - "Reject" → `action_reject` (red, visible if approval_state = sent)
  - "Mark as Done" → `action_mark_done` (green)
  - "Create Invoice" → `action_create_invoice` (visible if stage is done)
  - "Request Feedback" → `action_request_feedback`
  - Smart button: invoice_count invoices → `action_view_invoices`
  - Smart button: intelligence_score (colored badge) — label "Intelligence Score"

TOP INFO BAR (colored banner):
- Show intelligence_score with colored circle (green/amber/red based on score_label)
- Show score_label text
- Show delay_risk warning banner if True: "⚠ Delay Risk Detected"
- Show approval_state badge
- Show parts_state badge
- Show kanban_state widget

BODY (2 columns):
LEFT COLUMN:
- name (reference, readonly)
- partner_id
- vehicle_id (domain on partner)
- vehicle_plate, vehicle_make (readonly related fields)
- complaint (required text area)
- mileage_in
- drop_type, priority (stars widget)
- date_received, promised_delivery
- technician_id (with availability status)
- advisor_notes (Html)

RIGHT COLUMN (stats cards):
- estimated_cost (monetary)
- actual_hours
- approval_state (selection with colored badge)
- parts_state (selection with colored badge)
- inspection_done (boolean)
- date_completed

TABS:
1. **Job Lines** tab:
   - job_line_ids as editable list: product_id, name, job_type, quantity, price_unit, price_subtotal, approved (checkbox), technician_id, estimated_hours
   - Footer total: sum of price_subtotal
   - Button "Add Labour", "Add Part"

2. **Inspection** tab:
   - inspection_ids as editable list grouped by category
   - Columns: category, name, result (with colored dot), recommend_repair, notes, photo (thumbnail)
   - Button "Add Standard Checklist Items" (server action that creates default inspection items)

3. **Parts** tab:
   - parts_request_ids as editable list: product_id, part_number, quantity_requested, quantity_available, uom_id, state (badge), alternative_part, estimated_arrival
   - Button "Check All Stock Levels"
   - Parts summary: total requested, total available, shortage items count

4. **Approval** tab:
   - approval_state, approval_date, approval_notes
   - job_line_ids readonly list with approved checkboxes
   - "Send for Approval" button
   - "Approve All" button (green)

5. **Feedback** tab:
   - feedback_ids list: date, rating (stars), comments, would_recommend

Chatter at bottom.

**Kanban view** for service orders:
- Card shows: name (reference), vehicle plate, customer name
- Priority stars at top
- Stage progress bar (mini)
- Intelligence Score circle (colored: green/amber/red) with number
- "Delay Risk" red banner if delay_risk=True
- Technician avatar or "Unassigned" badge
- Parts state color dot
- Approval state badge
- Estimated cost
- Promised delivery (red if overdue)

**List view:** name, partner_id, vehicle_id, stage_id, priority, technician_id, approval_state, parts_state, intelligence_score (colored), promised_delivery, estimated_cost, delay_risk

**Search view:** search name, partner, vehicle, technician; filter by stage, delay_risk, approval_state, parts_state, my orders; group by stage, technician, priority

**Activity view:** Enable

---

### `views/af_technician_views.xml`
Build views for `af.technician`:

**Form view:**
- Image widget left (large photo)
- name, employee_id, specialization, state (Status badge)
- phone, email
- Skill tags (many2many_tags widget)
- KPI row: active_jobs, completed_jobs, avg_completion_hours, quality_score (progress bar %), productivity_score (progress bar %)
- Tab: Active Jobs → service_order_ids list (name, vehicle_id, stage_id, priority, promised_delivery)
- Notes

**List view:** name, specialization, state (badge), active_jobs, completed_jobs, quality_score (progressbar), productivity_score (progressbar)

**Kanban:** Photo circle, name, specialization, state badge, active_jobs count, quality score bar

---

### `views/af_inspection_views.xml`
Build standalone list+form for `af.inspection` (also used inline).

**Form:**
- category, name, result (colored selection), notes, recommend_repair, photo, technician_id

---

### `views/af_parts_request_views.xml`
Build standalone list+form for `af.parts.request`.

**Form:**
- product_id, part_number, quantity_requested, quantity_available (readonly, green if sufficient), uom_id
- state (colored badge — green=available, red=shortage, orange=partial)
- alternative_part, estimated_arrival, notes
- Button: "Check Stock Now"

---

### `views/af_feedback_views.xml`
Build views for `af.feedback`.

**Form:**
- service_order_id, partner_id, date
- rating (stars widget using priority or selection)
- service_quality, communication, value_for_money, timeliness (each as star selections in a 2x2 grid)
- would_recommend (toggle)
- comments (textarea)

**List view with star ratings**

---

### `views/af_dashboard_views.xml`
Create a dashboard view using `<form>` with `<widget name="dashboard">` approach OR use a static HTML dashboard via `web.client_action`.

The dashboard must show these sections:

**SECTION 1 — Workshop Today (stat boxes)**
- Vehicles in workshop today
- In Progress jobs
- Awaiting Approval
- Parts Shortage alerts
- Completed today
- Delayed jobs (delay_risk = True count)

**SECTION 2 — Service Intelligence**
- Pie/donut: On Track vs Needs Attention vs High Risk orders

**SECTION 3 — Technician Status**
- List of technicians with state badge, active_jobs, quality_score bar

**SECTION 4 — Parts Alerts**
- List of service orders where parts_state = shortage

**SECTION 5 — Recent Activity**
- Latest 10 service orders with stage, score, technician

---

### `views/af_menus.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>

    <!-- Root Menu -->
    <menuitem id="menu_af_root"
              name="AutoFlow 360"
              sequence="50"
              web_icon="autoflow_360,static/description/icon.png"/>

    <!-- Dashboard -->
    <menuitem id="menu_af_dashboard"
              name="Dashboard"
              parent="menu_af_root"
              action="action_af_dashboard"
              sequence="1"/>

    <!-- Service Orders -->
    <menuitem id="menu_af_service"
              name="Service Orders"
              parent="menu_af_root"
              sequence="2"/>

    <menuitem id="menu_af_service_kanban"
              name="Kanban Board"
              parent="menu_af_service"
              action="action_af_service_order_kanban"
              sequence="1"/>

    <menuitem id="menu_af_service_list"
              name="All Orders"
              parent="menu_af_service"
              action="action_af_service_order"
              sequence="2"/>

    <menuitem id="menu_af_service_delay"
              name="Delay Alerts"
              parent="menu_af_service"
              action="action_af_service_order_delayed"
              sequence="3"/>

    <!-- Vehicles -->
    <menuitem id="menu_af_vehicles"
              name="Vehicles"
              parent="menu_af_root"
              sequence="3"/>

    <menuitem id="menu_af_vehicle_list"
              name="Vehicle Health Cards"
              parent="menu_af_vehicles"
              action="action_af_vehicle"
              sequence="1"/>

    <!-- Workshop -->
    <menuitem id="menu_af_workshop"
              name="Workshop"
              parent="menu_af_root"
              sequence="4"/>

    <menuitem id="menu_af_technicians"
              name="Technicians"
              parent="menu_af_workshop"
              action="action_af_technician"
              sequence="1"/>

    <menuitem id="menu_af_parts"
              name="Parts Requests"
              parent="menu_af_workshop"
              action="action_af_parts_request"
              sequence="2"/>

    <menuitem id="menu_af_inspection"
              name="Inspections"
              parent="menu_af_workshop"
              action="action_af_inspection"
              sequence="3"/>

    <!-- Customer -->
    <menuitem id="menu_af_customer"
              name="Customer"
              parent="menu_af_root"
              sequence="5"/>

    <menuitem id="menu_af_feedback"
              name="Feedback"
              parent="menu_af_customer"
              action="action_af_feedback"
              sequence="1"/>

    <!-- Configuration -->
    <menuitem id="menu_af_config"
              name="Configuration"
              parent="menu_af_root"
              sequence="99"
              groups="group_af_manager"/>

    <menuitem id="menu_af_stages"
              name="Service Stages"
              parent="menu_af_config"
              action="action_af_service_stage"
              sequence="1"/>

    <menuitem id="menu_af_skills"
              name="Technician Skills"
              parent="menu_af_config"
              action="action_af_technician_skill"
              sequence="2"/>

</odoo>
```

---

### `wizards/af_customer_approval_wizard_views.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_af_approval_wizard_form" model="ir.ui.view">
        <field name="name">af.customer.approval.wizard.form</field>
        <field name="model">af.customer.approval.wizard</field>
        <field name="arch" type="xml">
            <form string="Send Approval to Customer">
                <sheet>
                    <div class="oe_title">
                        <h1>Customer Approval Portal</h1>
                        <h3>Service Order: <field name="service_order_id" readonly="1"/></h3>
                    </div>
                    <group>
                        <group>
                            <field name="partner_id" readonly="1"/>
                            <field name="email_to"/>
                        </group>
                    </group>
                    <separator string="Job Lines for Approval"/>
                    <field name="job_line_ids" readonly="1">
                        <list>
                            <column_invisible>1</column_invisible>
                            <field name="name"/>
                            <field name="job_type"/>
                            <field name="quantity"/>
                            <field name="price_unit"/>
                            <field name="price_subtotal"/>
                        </list>
                    </field>
                    <separator string="Email Message"/>
                    <field name="message" widget="html"/>
                </sheet>
                <footer>
                    <button name="action_approve_all" type="object"
                            string="Approve All &amp; Continue" class="btn-success"/>
                    <button name="action_send" type="object"
                            string="Send Email to Customer" class="btn-primary"/>
                    <button special="cancel" string="Cancel"/>
                </footer>
            </form>
        </field>
    </record>

    <record id="action_af_approval_wizard" model="ir.actions.act_window">
        <field name="name">Customer Approval</field>
        <field name="res_model">af.customer.approval.wizard</field>
        <field name="view_mode">form</field>
        <field name="target">new</field>
    </record>
</odoo>
```

---

## 7. REPORT

### `report/af_service_order_report.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="action_report_af_service_order" model="ir.actions.report">
        <field name="name">Service Order Report</field>
        <field name="model">af.service.order</field>
        <field name="report_type">qweb-pdf</field>
        <field name="report_name">autoflow_360.report_service_order</field>
        <field name="report_file">autoflow_360.report_service_order</field>
        <field name="binding_model_id" ref="model_af_service_order"/>
        <field name="binding_type">report</field>
    </record>
</odoo>
```

### `report/af_service_order_report_template.xml`
Create a full PDF report template with:
- Workshop header (AutoFlow 360 logo, name, address)
- Service Order reference, date, customer, vehicle details
- Complaint / advisor notes
- Job lines table (description, qty, unit price, subtotal, approved status)
- Inspection summary table (category, item, result)
- Parts list table
- Total cost
- Approval status section
- Technician signature line
- Customer signature line
- Footer with page numbers

---

## 8. STATIC ASSETS

### `static/src/css/autoflow.css`
Write a CSS file that styles:

```css
/* Intelligence Score Badge */
.af_score_badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 48px;
    height: 48px;
    border-radius: 50%;
    color: white;
    font-weight: bold;
    font-size: 16px;
}
.af_score_green { background-color: #1A8C5B; }
.af_score_amber { background-color: #D4830A; }
.af_score_red   { background-color: #C0392B; }

/* Delay Risk Banner */
.af_delay_banner {
    background-color: #FADBD8;
    border-left: 4px solid #C0392B;
    padding: 8px 16px;
    margin: 8px 0;
    border-radius: 4px;
    color: #922B21;
    font-weight: 600;
}

/* Parts State Badges */
.af_badge_available   { background-color: #D5F5E3; color: #1E8449; border-radius: 12px; padding: 2px 10px; }
.af_badge_shortage    { background-color: #FADBD8; color: #922B21; border-radius: 12px; padding: 2px 10px; }
.af_badge_partial     { background-color: #FDEBD0; color: #784212; border-radius: 12px; padding: 2px 10px; }
.af_badge_requested   { background-color: #D6EAF8; color: #1A5276; border-radius: 12px; padding: 2px 10px; }

/* Kanban card intelligence score */
.af_kanban_score {
    position: absolute;
    top: 8px;
    right: 8px;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: bold;
    font-size: 13px;
}

/* Dashboard KPI cards */
.af_kpi_card {
    background: white;
    border-radius: 8px;
    border: 1px solid #e0e0e0;
    padding: 16px;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.af_kpi_number {
    font-size: 36px;
    font-weight: 700;
    color: #0D3B6E;
}
.af_kpi_label {
    font-size: 13px;
    color: #666;
    margin-top: 4px;
}

/* Status progress bar */
.af_progress {
    height: 8px;
    border-radius: 4px;
    background: #eee;
    overflow: hidden;
}
.af_progress_fill {
    height: 100%;
    border-radius: 4px;
    background: #1A8C5B;
    transition: width 0.3s;
}

/* Inspection result dots */
.af_result_ok       { color: #1A8C5B; }
.af_result_attention{ color: #D4830A; }
.af_result_critical { color: #C0392B; }
```

### `static/src/js/autoflow_dashboard.js`
Create a basic JS file that:
- Defines `autoflow_360.Dashboard` widget
- On mount, calls RPC to get counts of service orders by stage
- Renders summary stats
- Auto-refreshes every 60 seconds

---

## 9. HOW TO INSTALL IN YOUR ODOO

After creating all files, do the following in your terminal:

```bash
# Navigate to your Odoo server directory
cd Desktop/odoo/server

# Restart Odoo with module update
python odoo -c odoo.conf -u autoflow_360 --stop-after-init

# Or if using the odoo command:
./odoo-bin -c odoo.conf -u autoflow_360 --stop-after-init

# Then start Odoo normally:
python odoo -c odoo.conf
# or
./odoo-bin -c odoo.conf
```

Then in Odoo:
1. Go to **Settings → Apps**
2. Search for **AutoFlow 360**
3. Click **Install**

---

## 10. IMPORTANT IMPLEMENTATION NOTES FOR CLAUDE CODE

1. **Odoo 17 syntax**: Use `<list>` instead of `<tree>`, use `column_invisible` instead of `attrs`, use `invisible="condition"` directly (not `attrs="{'invisible': ...}"`)

2. **Every XML view must have a corresponding `ir.actions.act_window` record** defined inside the same XML file or in af_menus.xml

3. **No hardcoded colors in XML** — use Odoo's `decoration-*` attributes in list views:
   - `decoration-danger="delay_risk == True"`
   - `decoration-warning="intelligence_score &lt; 60"`
   - `decoration-success="stage_id.is_done == True"`

4. **Kanban cards** must use `<templates><t t-name="card">` syntax for Odoo 17

5. **All monetary fields** must use `widget="monetary"` in forms

6. **Many2many tags** use `widget="many2many_tags"`

7. **Priority field** use `widget="priority"`

8. **The intelligence_score smart button** in form header:
```xml
<button class="oe_stat_button" type="object" name="action_view_score_details" icon="fa-tachometer">
    <div class="o_field_widget o_stat_info">
        <span class="o_stat_value"><field name="intelligence_score"/>%</span>
        <span class="o_stat_text"><field name="score_label"/></span>
    </div>
</button>
```

9. **Delay risk banner** in form view:
```xml
<div class="alert alert-danger af_delay_banner" role="alert"
     invisible="delay_risk == False">
    <i class="fa fa-exclamation-triangle"/> 
    Delay Risk Detected — This job is at risk of missing its promised delivery time.
</div>
```

10. **After writing all files**, run:
```bash
python -c "import ast; ast.parse(open('models/af_service_order.py').read()); print('OK')"
```
to validate Python syntax before installing.

---

## FINAL CHECKLIST

Before telling the user it is done, verify:
- [ ] `__manifest__.py` lists ALL XML files in correct order (security first, data second, views last)
- [ ] All model files are imported in `models/__init__.py`
- [ ] All wizard files are imported in `wizards/__init__.py`
- [ ] `ir.model.access.csv` has one line per model per group
- [ ] Every `<field>` in views references a field that exists on the model
- [ ] Every `action_*` method in views exists on the model
- [ ] Sequence XML id matches the code string in the model (`af.service.order`)
- [ ] Stage data XML has `is_done` set on at least one stage
- [ ] No Python syntax errors (run validation above)
- [ ] Static folder exists even if CSS/JS are minimal

---

*Build the complete module. Do not skip any file. Do not use placeholder comments like "# TODO". Write real, working code for every section.*
