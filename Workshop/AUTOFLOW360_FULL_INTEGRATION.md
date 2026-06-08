# AutoFlow 360 — Complete Claude Code Build Instructions
# Full Native Odoo Module Integration

## MISSION STATEMENT
Build a **complete, production-ready Odoo 17 custom module** called `autoflow_360`.
This module does NOT rebuild what Odoo already has.
Instead, it **extends and connects** native Odoo modules:
- `website` — Online booking form
- `crm` — Customer & vehicle CRM pipeline
- `helpdesk` — Complaint tickets → service orders
- `sale` — Estimates, customer approval portal, signed quotations
- `stock` (Inventory) — Parts reservation, shortage alerts
- `account` — Auto-invoicing from approved sale orders
- `project` — Technician task board
- `mail` — All chatter, notifications, automated emails
- `sms` (optional) — SMS delay alerts to customers
- `portal` — Customer self-service approval view
- `web` — Dashboard, widgets, kanban decorations

**The module ONLY adds:**
1. `af.vehicle` — Vehicle Health Card model
2. `af.service.order` — Master service order linking all modules
3. `af.technician` — Technician profiles extending hr.employee
4. `af.inspection` — Digital inspection checklist
5. Automated Actions wiring everything together
6. Website controller for booking
7. Portal controller for customer approval
8. Dashboard aggregating all live data

---

## TARGET FILE STRUCTURE

```
autoflow_360/
├── __init__.py
├── __manifest__.py
│
├── models/
│   ├── __init__.py
│   ├── af_vehicle.py              # Vehicle Health Card
│   ├── af_service_order.py        # Master service order + Intelligence Score
│   ├── af_inspection.py           # Digital inspection checklist
│   ├── af_technician.py           # Technician extending hr.employee or res.users
│   ├── af_job_line.py             # Service job lines (linked to sale.order.line)
│   ├── af_parts_request.py        # Parts requests linked to stock
│   ├── af_feedback.py             # Customer satisfaction
│   ├── crm_lead_inherit.py        # Extend crm.lead with vehicle fields
│   ├── helpdesk_ticket_inherit.py # Extend helpdesk.ticket → create service order
│   ├── sale_order_inherit.py      # Extend sale.order with approval portal link
│   ├── stock_picking_inherit.py   # Extend stock for parts reservation
│   └── res_partner_inherit.py     # Extend res.partner with vehicle history
│
├── views/
│   ├── af_vehicle_views.xml
│   ├── af_service_order_views.xml
│   ├── af_inspection_views.xml
│   ├── af_technician_views.xml
│   ├── af_parts_request_views.xml
│   ├── af_feedback_views.xml
│   ├── af_dashboard_views.xml
│   ├── crm_lead_inherit_views.xml
│   ├── helpdesk_ticket_inherit_views.xml
│   ├── sale_order_inherit_views.xml
│   ├── res_partner_inherit_views.xml
│   └── af_menus.xml
│
├── wizards/
│   ├── __init__.py
│   ├── af_create_service_from_crm.py
│   ├── af_create_service_from_helpdesk.py
│   ├── af_send_approval_wizard.py
│   ├── af_parts_shortage_wizard.py
│   └── *_views.xml (one per wizard)
│
├── controllers/
│   ├── __init__.py
│   ├── website_booking.py         # /autoflow/book route
│   └── portal_approval.py         # /my/service-orders route
│
├── data/
│   ├── af_sequence_data.xml
│   ├── af_stage_data.xml
│   ├── af_mail_template_data.xml  # All email templates
│   └── af_automated_actions.xml   # All automated actions
│
├── security/
│   ├── ir.model.access.csv
│   └── af_security.xml
│
├── website_templates/
│   ├── booking_page.xml           # /autoflow/book
│   ├── booking_confirm.xml        # /autoflow/book/confirm
│   ├── portal_service_list.xml    # /my/service-orders
│   └── portal_service_detail.xml  # /my/service-orders/<id>
│
├── report/
│   ├── af_service_order_report.xml
│   └── af_service_order_report_template.xml
│
└── static/
    ├── description/
    │   ├── icon.png
    │   └── index.html
    ├── src/
    │   ├── css/
    │   │   └── autoflow.css
    │   └── js/
    │       └── autoflow_dashboard.js
    └── img/
        └── autoflow_banner.png
```

---

## PART 1 — `__manifest__.py`

```python
{
    'name': 'AutoFlow 360',
    'version': '17.0.2.0.0',
    'summary': 'Smart Automotive Workshop — Full Odoo Integration',
    'description': """
AutoFlow 360 — Smart Automotive Service Command Center
=======================================================
Connects native Odoo modules into one automotive service journey:

WEBSITE     → Online service booking form (/autoflow/book)
CRM         → Customer lead with vehicle info → converted to service order
HELPDESK    → Complaint ticket → one-click convert to service order
SALE        → Service estimate with customer portal approval (signed)
INVENTORY   → Parts reservation & shortage alerts per service order
ACCOUNTING  → Auto-invoice from approved sale order on job completion
PROJECT     → Technician task board per service order
PORTAL      → Customer self-service: track vehicle, approve/reject jobs
MAIL        → Automated emails: booking confirm, approval request, delay alert
    """,
    'author': 'AutoFlow 360',
    'category': 'Services/Field Service',
    'depends': [
        'base',
        'mail',
        'web',
        'portal',
        'website',
        'crm',
        'sale',
        'sale_management',
        'stock',
        'account',
        'project',
        'helpdesk',
        'hr',
        'product',
        'sms',
    ],
    'data': [
        # Security first
        'security/af_security.xml',
        'security/ir.model.access.csv',
        # Data
        'data/af_sequence_data.xml',
        'data/af_stage_data.xml',
        'data/af_mail_template_data.xml',
        'data/af_automated_actions.xml',
        # Core views
        'views/af_vehicle_views.xml',
        'views/af_technician_views.xml',
        'views/af_inspection_views.xml',
        'views/af_parts_request_views.xml',
        'views/af_service_order_views.xml',
        'views/af_feedback_views.xml',
        'views/af_dashboard_views.xml',
        # Inherited module views
        'views/crm_lead_inherit_views.xml',
        'views/helpdesk_ticket_inherit_views.xml',
        'views/sale_order_inherit_views.xml',
        'views/res_partner_inherit_views.xml',
        # Wizards
        'wizards/af_create_service_from_crm_views.xml',
        'wizards/af_create_service_from_helpdesk_views.xml',
        'wizards/af_send_approval_wizard_views.xml',
        'wizards/af_parts_shortage_wizard_views.xml',
        # Website & Portal templates
        'website_templates/booking_page.xml',
        'website_templates/booking_confirm.xml',
        'website_templates/portal_service_list.xml',
        'website_templates/portal_service_detail.xml',
        # Reports
        'report/af_service_order_report.xml',
        'report/af_service_order_report_template.xml',
        # Menus last
        'views/af_menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'autoflow_360/static/src/css/autoflow.css',
            'autoflow_360/static/src/js/autoflow_dashboard.js',
        ],
        'web.assets_frontend': [
            'autoflow_360/static/src/css/autoflow.css',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
```

---

## PART 2 — MODELS

### `models/__init__.py`
```python
from . import af_vehicle
from . import af_service_order
from . import af_inspection
from . import af_technician
from . import af_job_line
from . import af_parts_request
from . import af_feedback
from . import crm_lead_inherit
from . import helpdesk_ticket_inherit
from . import sale_order_inherit
from . import stock_picking_inherit
from . import res_partner_inherit
```

---

### `models/af_vehicle.py`
Full vehicle health card model:

```python
from odoo import models, fields, api

class AfVehicle(models.Model):
    _name = 'af.vehicle'
    _description = 'Vehicle Health Card'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'display_name'

    display_name = fields.Char(compute='_compute_display_name', store=True)
    license_plate = fields.Char('License Plate', required=True, tracking=True)
    vin           = fields.Char('VIN Number', tracking=True)
    make          = fields.Char('Make', required=True)
    model         = fields.Char('Model', required=True)
    year          = fields.Integer('Year')
    color         = fields.Char('Color')
    fuel_type     = fields.Selection([
        ('petrol','Petrol'),('diesel','Diesel'),
        ('hybrid','Hybrid'),('electric','Electric'),('lpg','LPG'),
    ], default='petrol')
    mileage       = fields.Integer('Current Mileage (km)', tracking=True)
    image         = fields.Binary('Photo', attachment=True)

    partner_id    = fields.Many2one('res.partner', 'Owner', required=True, tracking=True)
    partner_phone = fields.Char(related='partner_id.phone')
    partner_email = fields.Char(related='partner_id.email')

    warranty_expiry   = fields.Date('Warranty Expiry')
    is_under_warranty = fields.Boolean(compute='_compute_warranty', store=True)
    next_service_date = fields.Date('Next Service Due', tracking=True)

    service_order_ids = fields.One2many('af.service.order', 'vehicle_id', 'Service Orders')
    service_count     = fields.Integer(compute='_compute_counts')
    crm_lead_ids      = fields.One2many('crm.lead', 'vehicle_id', 'CRM Leads')
    helpdesk_ids      = fields.One2many('helpdesk.ticket', 'vehicle_id', 'Helpdesk Tickets')

    state  = fields.Selection([('active','Active'),('inactive','Inactive')], default='active')
    notes  = fields.Html('Internal Notes')
    active = fields.Boolean(default=True)

    @api.depends('make','model','license_plate')
    def _compute_display_name(self):
        for r in self:
            r.display_name = f"{r.make or ''} {r.model or ''} [{r.license_plate or ''}]".strip()

    @api.depends('warranty_expiry')
    def _compute_warranty(self):
        today = fields.Date.today()
        for r in self:
            r.is_under_warranty = bool(r.warranty_expiry and r.warranty_expiry >= today)

    @api.depends('service_order_ids')
    def _compute_counts(self):
        for r in self:
            r.service_count = len(r.service_order_ids)

    # Smart buttons
    def action_view_service_orders(self):
        return {'type':'ir.actions.act_window','name':f'Orders – {self.display_name}',
                'res_model':'af.service.order','view_mode':'kanban,list,form',
                'domain':[('vehicle_id','=',self.id)],
                'context':{'default_vehicle_id':self.id,'default_partner_id':self.partner_id.id}}

    def action_new_service_order(self):
        return {'type':'ir.actions.act_window','name':'New Service Order',
                'res_model':'af.service.order','view_mode':'form',
                'context':{'default_vehicle_id':self.id,'default_partner_id':self.partner_id.id}}
```

---

### `models/af_service_order.py`
The master service order that links ALL modules:

```python
from odoo import models, fields, api, _
from odoo.exceptions import UserError
import datetime

class AfServiceStage(models.Model):
    _name    = 'af.service.stage'
    _description = 'Service Stage'
    _order   = 'sequence, id'

    name         = fields.Char(required=True)
    sequence     = fields.Integer(default=10)
    is_done      = fields.Boolean('Done Stage')
    is_cancelled = fields.Boolean('Cancelled Stage')
    fold         = fields.Boolean('Folded in Kanban')
    color        = fields.Integer('Color Index')
    description  = fields.Text()


class AfServiceOrder(models.Model):
    _name        = 'af.service.order'
    _description = 'AutoFlow 360 Service Order'
    _inherit     = ['mail.thread', 'mail.activity.mixin']
    _rec_name    = 'name'
    _order       = 'id desc'

    # ── Identity ────────────────────────────────────────────
    name       = fields.Char('Reference', default='New', readonly=True, copy=False)
    partner_id = fields.Many2one('res.partner', 'Customer', required=True, tracking=True)
    vehicle_id = fields.Many2one('af.vehicle', 'Vehicle', required=True, tracking=True)

    vehicle_plate = fields.Char(related='vehicle_id.license_plate', string='Plate')
    vehicle_make  = fields.Char(related='vehicle_id.make',          string='Make')
    vehicle_model = fields.Char(related='vehicle_id.model',         string='Model')
    mileage_in    = fields.Integer('Mileage In (km)')
    complaint     = fields.Text('Customer Complaint', required=True)

    # ── Stage ────────────────────────────────────────────────
    stage_id = fields.Many2one(
        'af.service.stage', 'Stage', tracking=True,
        default=lambda self: self.env['af.service.stage'].search([], order='sequence', limit=1),
        group_expand='_read_group_stage_ids', copy=False,
    )
    kanban_state = fields.Selection([
        ('normal','In Progress'),('done','Ready'),('blocked','Blocked'),
    ], default='normal', tracking=True)
    priority = fields.Selection([('0','Normal'),('1','Urgent'),('2','Critical')],
                                 default='0', tracking=True)

    # ── Dates ────────────────────────────────────────────────
    date_received     = fields.Datetime('Date Received', default=fields.Datetime.now)
    promised_delivery = fields.Datetime('Promised Delivery', tracking=True)
    date_completed    = fields.Date('Date Completed')
    drop_type = fields.Selection([
        ('waiting','Customer Waiting'),('dropoff','Drop-off'),('fleet','Fleet'),
    ], default='dropoff')

    # ── Assignment ───────────────────────────────────────────
    technician_id = fields.Many2one('af.technician', 'Technician', tracking=True)
    advisor_id    = fields.Many2one('res.users', 'Service Advisor',
                                    default=lambda self: self.env.user, tracking=True)
    advisor_notes = fields.Html('Advisor Notes')

    # ── Linked Odoo Documents ────────────────────────────────
    crm_lead_id       = fields.Many2one('crm.lead',        'CRM Lead',        copy=False)
    helpdesk_id       = fields.Many2one('helpdesk.ticket', 'Helpdesk Ticket', copy=False)
    sale_order_id     = fields.Many2one('sale.order',      'Sale Order',      copy=False, tracking=True)
    project_id        = fields.Many2one('project.project', 'Project',         copy=False)
    task_id           = fields.Many2one('project.task',    'Task',            copy=False)
    invoice_ids       = fields.Many2many('account.move',   string='Invoices', copy=False)
    invoice_count     = fields.Integer(compute='_compute_invoice_count')
    stock_picking_ids = fields.Many2many('stock.picking',  string='Parts Pickings', copy=False)

    # ── Inspection ───────────────────────────────────────────
    inspection_ids  = fields.One2many('af.inspection',    'service_order_id', 'Inspections')
    inspection_done = fields.Boolean('Inspection Done', tracking=True)

    # ── Job Lines ────────────────────────────────────────────
    job_line_ids    = fields.One2many('af.job.line', 'service_order_id', 'Job Lines')
    estimated_cost  = fields.Float(compute='_compute_estimated_cost', store=True)
    actual_hours    = fields.Float('Actual Hours')

    # ── Parts ────────────────────────────────────────────────
    parts_request_ids = fields.One2many('af.parts.request', 'service_order_id', 'Parts')
    parts_state = fields.Selection([
        ('not_requested','Not Requested'),('requested','Requested'),
        ('partial','Partial'),('ready','All Ready'),('shortage','Shortage'),
    ], compute='_compute_parts_state', store=True, tracking=True)

    # ── Approval ─────────────────────────────────────────────
    approval_state = fields.Selection([
        ('pending','Pending'),('sent','Sent'),
        ('approved','Approved'),('partial','Partial'),('rejected','Rejected'),
    ], default='pending', tracking=True)
    approval_date  = fields.Datetime('Approved On')
    approval_token = fields.Char('Portal Token', copy=False)   # for portal URL

    # ── Feedback ─────────────────────────────────────────────
    feedback_ids  = fields.One2many('af.feedback', 'service_order_id', 'Feedback')
    avg_rating    = fields.Float(compute='_compute_avg_rating')

    # ── Service Intelligence Score ────────────────────────────
    intelligence_score = fields.Integer(
        'Intelligence Score', compute='_compute_intelligence_score', store=True)
    score_label        = fields.Char(compute='_compute_score_meta')
    score_color        = fields.Char(compute='_compute_score_meta')
    delay_risk         = fields.Boolean(compute='_compute_delay_risk', store=True)

    active = fields.Boolean(default=True)

    # ── Sequence ─────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for v in vals_list:
            if v.get('name', 'New') == 'New':
                v['name'] = self.env['ir.sequence'].next_by_code('af.service.order') or 'New'
        return super().create(vals_list)

    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        return self.env['af.service.stage'].search([], order='sequence')

    # ── Computes ──────────────────────────────────────────────
    @api.depends('job_line_ids.price_subtotal')
    def _compute_estimated_cost(self):
        for r in self:
            r.estimated_cost = sum(r.job_line_ids.mapped('price_subtotal'))

    @api.depends('parts_request_ids.state')
    def _compute_parts_state(self):
        for r in self:
            parts = r.parts_request_ids
            if not parts:
                r.parts_state = 'not_requested'
            elif all(p.state == 'available' for p in parts):
                r.parts_state = 'ready'
            elif any(p.state == 'shortage' for p in parts):
                r.parts_state = 'shortage'
            elif any(p.state == 'available' for p in parts):
                r.parts_state = 'partial'
            else:
                r.parts_state = 'requested'

    @api.depends('invoice_ids')
    def _compute_invoice_count(self):
        for r in self:
            r.invoice_count = len(r.invoice_ids)

    @api.depends('feedback_ids.rating_int')
    def _compute_avg_rating(self):
        for r in self:
            ratings = r.feedback_ids.mapped('rating_int')
            r.avg_rating = sum(ratings) / len(ratings) if ratings else 0.0

    @api.depends(
        'approval_state','parts_state','technician_id',
        'promised_delivery','priority','stage_id','inspection_done',
    )
    def _compute_intelligence_score(self):
        """
        Score = Approval(25) + Parts(25) + Technician(20) + Time(20) + Priority(10)
        """
        for r in self:
            score = 0
            score += {'approved':25,'partial':15,'sent':10,'pending':5,'rejected':0}.get(r.approval_state, 5)
            score += {'ready':25,'partial':15,'requested':10,'not_requested':10,'shortage':0}.get(r.parts_state, 10)
            score += 20 if r.technician_id else 0
            if r.promised_delivery and not r.stage_id.is_done:
                delta = (r.promised_delivery - fields.Datetime.now()).total_seconds() / 3600
                score += 20 if delta > 4 else 12 if delta > 2 else 5 if delta > 0 else 0
            elif r.stage_id.is_done:
                score += 20
            else:
                score += 10
            score += {'0':10,'1':5,'2':0}.get(r.priority, 10)
            r.intelligence_score = min(score, 100)

    @api.depends('intelligence_score')
    def _compute_score_meta(self):
        for r in self:
            if r.intelligence_score >= 90:
                r.score_label = 'On Track'
                r.score_color = '#1A8C5B'
            elif r.intelligence_score >= 60:
                r.score_label = 'Needs Attention'
                r.score_color = '#D4830A'
            else:
                r.score_label = 'High Delay Risk'
                r.score_color = '#C0392B'

    @api.depends('intelligence_score','stage_id')
    def _compute_delay_risk(self):
        for r in self:
            r.delay_risk = r.intelligence_score < 60 and not r.stage_id.is_done

    # ════════════════════════════════════════════════════════
    # ACTION METHODS — FULL ODOO INTEGRATION
    # ════════════════════════════════════════════════════════

    # ── INSPECTION ───────────────────────────────────────────
    def action_start_inspection(self):
        stage = self.env['af.service.stage'].search([('name','ilike','inspect')], limit=1)
        if stage:
            self.stage_id = stage
        self.message_post(body=_('Inspection started.'))

    def action_complete_inspection(self):
        self.write({'inspection_done': True})
        self.message_post(body=_('Inspection completed — ready to send estimate to customer.'))

    # ── SALE ORDER (Estimate) ─────────────────────────────────
    def action_create_sale_order(self):
        """Create a Sale Order from job lines and link it back."""
        self.ensure_one()
        if self.sale_order_id:
            raise UserError(_('A sale order already exists for this service order.'))

        lines = []
        for line in self.job_line_ids:
            lines.append((0, 0, {
                'name':       line.name,
                'product_id': line.product_id.id if line.product_id else False,
                'product_uom_qty': line.quantity,
                'price_unit': line.price_unit,
            }))

        sale = self.env['sale.order'].create({
            'partner_id':   self.partner_id.id,
            'origin':       self.name,
            'note':         f"Service Order: {self.name}\nVehicle: {self.vehicle_id.display_name}\nComplaint: {self.complaint}",
            'order_line':   lines,
        })
        self.sale_order_id = sale
        self.message_post(body=_('Sale order %s created.') % sale.name)
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order',
            'res_id': sale.id,
            'view_mode': 'form',
        }

    # ── CUSTOMER APPROVAL via Sale Portal ────────────────────
    def action_send_approval(self):
        """Send customer the portal link to approve/reject the sale order."""
        self.ensure_one()
        if not self.sale_order_id:
            self.action_create_sale_order()
        # Set approval state
        self.write({'approval_state': 'sent'})
        # Send quotation email via standard Odoo Sale portal
        self.sale_order_id.action_quotation_send()
        self.message_post(body=_('Approval email sent to %s via Sale portal.') % self.partner_id.email)

    def action_approve(self):
        self.write({'approval_state': 'approved', 'approval_date': fields.Datetime.now()})
        if self.sale_order_id and self.sale_order_id.state == 'draft':
            self.sale_order_id.action_confirm()
        self.message_post(body=_('Customer approved the service estimate. Sale order confirmed.'))
        self._move_to_next_stage()

    def action_reject(self):
        self.write({'approval_state': 'rejected'})
        if self.sale_order_id:
            self.sale_order_id.action_cancel()
        self.message_post(body=_('Customer rejected the estimate. Sale order cancelled.'))

    # ── PARTS (Inventory) ─────────────────────────────────────
    def action_reserve_parts(self):
        """Reserve parts in Inventory for this service order."""
        self.ensure_one()
        if not self.parts_request_ids:
            raise UserError(_('No parts requested. Add parts in the Parts tab first.'))

        # Create an internal picking to reserve parts
        if not self.stock_picking_ids:
            picking_type = self.env['stock.picking.type'].search(
                [('code','=','internal')], limit=1
            )
            location_src = self.env.ref('stock.stock_location_stock', raise_if_not_found=False)
            location_dest = self.env['stock.location'].search(
                [('name','ilike','Workshop')], limit=1
            )
            if not location_dest:
                location_dest = location_src

            move_lines = []
            for part in self.parts_request_ids:
                if part.product_id:
                    move_lines.append((0, 0, {
                        'name':            part.product_id.name,
                        'product_id':      part.product_id.id,
                        'product_uom_qty': part.quantity_requested,
                        'product_uom':     part.product_id.uom_id.id,
                        'location_id':     location_src.id,
                        'location_dest_id': location_dest.id,
                    }))

            if move_lines:
                picking = self.env['stock.picking'].create({
                    'picking_type_id': picking_type.id,
                    'location_id':     location_src.id,
                    'location_dest_id': location_dest.id,
                    'origin':          self.name,
                    'move_ids':        move_lines,
                })
                self.stock_picking_ids = [(4, picking.id)]
                picking.action_confirm()
                picking.action_assign()
                self.message_post(body=_('Parts picking %s created and reserved.') % picking.name)

        # Update parts state
        for part in self.parts_request_ids:
            if part.product_id.qty_available >= part.quantity_requested:
                part.state = 'available'
            elif part.product_id.qty_available > 0:
                part.state = 'partial'
            else:
                part.state = 'shortage'

    # ── PROJECT TASK (Technician Board) ───────────────────────
    def action_create_task(self):
        """Create a Project task for the technician."""
        self.ensure_one()
        if self.task_id:
            return {'type':'ir.actions.act_window','res_model':'project.task',
                    'res_id':self.task_id.id,'view_mode':'form'}

        # Get or create AutoFlow 360 project
        project = self.env['project.project'].search([('name','=','AutoFlow 360 Workshop')], limit=1)
        if not project:
            project = self.env['project.project'].create({
                'name': 'AutoFlow 360 Workshop',
                'allow_timesheets': True,
            })
        self.project_id = project

        task = self.env['project.task'].create({
            'name':        f"[{self.name}] {self.vehicle_id.display_name}",
            'project_id':  project.id,
            'user_ids':    [(4, self.technician_id.user_id.id)] if self.technician_id and self.technician_id.user_id else [],
            'description': f"<p><b>Customer:</b> {self.partner_id.name}</p>"
                           f"<p><b>Vehicle:</b> {self.vehicle_id.display_name}</p>"
                           f"<p><b>Complaint:</b> {self.complaint}</p>"
                           f"<p><b>Promised:</b> {self.promised_delivery}</p>",
            'date_deadline': self.promised_delivery.date() if self.promised_delivery else False,
            'priority':    '1' if self.priority in ('1','2') else '0',
        })
        self.task_id = task
        self.message_post(body=_('Project task %s created for technician.') % task.name)
        return {'type':'ir.actions.act_window','res_model':'project.task',
                'res_id':task.id,'view_mode':'form'}

    # ── INVOICE (Accounting) ──────────────────────────────────
    def action_create_invoice(self):
        """Create invoice from the confirmed Sale Order."""
        self.ensure_one()
        if not self.sale_order_id:
            raise UserError(_('Create and confirm the sale order first.'))
        if self.sale_order_id.state not in ('sale','done'):
            raise UserError(_('Confirm the sale order before invoicing.'))

        # Use native Odoo SO invoicing
        inv_wizard = self.env['sale.advance.payment.inv'].with_context(
            active_ids=[self.sale_order_id.id],
            active_model='sale.order',
        ).create({'advance_payment_method': 'delivered'})
        inv_wizard.create_invoices()

        invoices = self.sale_order_id.invoice_ids
        self.invoice_ids = [(4, inv.id) for inv in invoices]
        self.message_post(body=_('%d invoice(s) created from sale order.') % len(invoices))
        if len(invoices) == 1:
            return {'type':'ir.actions.act_window','res_model':'account.move',
                    'res_id':invoices[0].id,'view_mode':'form'}
        return {'type':'ir.actions.act_window','res_model':'account.move',
                'view_mode':'list,form','domain':[('id','in',invoices.ids)]}

    def action_view_invoices(self):
        return {'type':'ir.actions.act_window','name':'Invoices',
                'res_model':'account.move','view_mode':'list,form',
                'domain':[('id','in',self.invoice_ids.ids)]}

    def action_view_sale_order(self):
        return {'type':'ir.actions.act_window','res_model':'sale.order',
                'res_id':self.sale_order_id.id,'view_mode':'form'}

    def action_view_task(self):
        if not self.task_id:
            return self.action_create_task()
        return {'type':'ir.actions.act_window','res_model':'project.task',
                'res_id':self.task_id.id,'view_mode':'form'}

    def action_view_parts_pickings(self):
        return {'type':'ir.actions.act_window','name':'Parts Pickings',
                'res_model':'stock.picking','view_mode':'list,form',
                'domain':[('id','in',self.stock_picking_ids.ids)]}

    # ── MARK DONE & COMPLETE FLOW ─────────────────────────────
    def action_mark_done(self):
        done_stage = self.env['af.service.stage'].search([('is_done','=',True)], limit=1)
        if done_stage:
            self.write({'stage_id':done_stage.id,'date_completed':fields.Date.today(),
                        'kanban_state':'done'})
        self.message_post(body=_('Service completed. Vehicle ready for delivery.'))

    def action_request_feedback(self):
        return {'type':'ir.actions.act_window','name':'Request Feedback',
                'res_model':'af.feedback','view_mode':'form',
                'context':{'default_service_order_id':self.id,
                           'default_partner_id':self.partner_id.id},
                'target':'new'}

    def _move_to_next_stage(self):
        next_stage = self.env['af.service.stage'].search(
            [('sequence','>',self.stage_id.sequence),('is_cancelled','=',False)],
            order='sequence', limit=1,
        )
        if next_stage:
            self.stage_id = next_stage
```

---

### `models/af_job_line.py`
```python
from odoo import models, fields, api

class AfJobLine(models.Model):
    _name = 'af.job.line'
    _description = 'Service Job Line'

    service_order_id = fields.Many2one('af.service.order', ondelete='cascade')
    product_id       = fields.Many2one('product.product', 'Service / Part')
    name             = fields.Char('Description', required=True)
    job_type         = fields.Selection([
        ('labour','Labour'),('parts','Parts'),('inspection','Inspection'),('other','Other'),
    ], default='labour')
    quantity         = fields.Float('Qty', default=1.0)
    price_unit       = fields.Float('Unit Price')
    price_subtotal   = fields.Float(compute='_compute_subtotal', store=True)
    approved         = fields.Boolean('Customer Approved', default=False)
    technician_id    = fields.Many2one('af.technician', 'Technician')
    estimated_hours  = fields.Float('Est. Hours')

    @api.depends('quantity','price_unit')
    def _compute_subtotal(self):
        for r in self:
            r.price_subtotal = r.quantity * r.price_unit

    @api.onchange('product_id')
    def _onchange_product(self):
        if self.product_id:
            self.name = self.product_id.name
            self.price_unit = self.product_id.lst_price
```

---

### `models/af_technician.py`
Extends `hr.employee` concept without creating a new HR record:

```python
from odoo import models, fields, api

class AfTechnician(models.Model):
    _name = 'af.technician'
    _description = 'Workshop Technician'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name           = fields.Char('Name', required=True)
    user_id        = fields.Many2one('res.users', 'Odoo User')
    employee_id    = fields.Many2one('hr.employee', 'HR Employee')
    phone          = fields.Char('Phone')
    email          = fields.Char('Email')
    image          = fields.Binary('Photo', attachment=True)
    specialization = fields.Selection([
        ('general','General'),('electrical','Electrical'),('bodywork','Bodywork'),
        ('ac','AC & Climate'),('brakes','Brakes'),('engine','Engine'),
        ('tyres','Tyres'),('express','Express'),
    ], required=True, default='general')
    state = fields.Selection([
        ('available','Available'),('busy','Busy'),('on_leave','On Leave'),
    ], default='available', tracking=True)

    service_order_ids  = fields.One2many('af.service.order', 'technician_id', 'Jobs')
    active_jobs        = fields.Integer(compute='_compute_stats')
    completed_jobs     = fields.Integer(compute='_compute_stats')
    quality_score      = fields.Float(compute='_compute_stats')
    productivity_score = fields.Float(compute='_compute_stats')
    active             = fields.Boolean(default=True)

    @api.depends('service_order_ids','service_order_ids.stage_id','service_order_ids.feedback_ids')
    def _compute_stats(self):
        for r in self:
            done    = r.service_order_ids.filtered(lambda s: s.stage_id.is_done)
            active  = r.service_order_ids.filtered(lambda s: not s.stage_id.is_done and not s.stage_id.is_cancelled)
            ratings = [f.rating_int for s in done for f in s.feedback_ids]
            r.active_jobs        = len(active)
            r.completed_jobs     = len(done)
            r.quality_score      = (sum(ratings) / (len(ratings) * 5) * 100) if ratings else 0.0
            total                = len(done) + len(active)
            r.productivity_score = (len(done) / total * 100) if total else 0.0
```

---

### `models/af_inspection.py`
```python
from odoo import models, fields

class AfInspection(models.Model):
    _name  = 'af.inspection'
    _description = 'Vehicle Inspection Checklist Item'
    _order = 'category, sequence'

    service_order_id = fields.Many2one('af.service.order', ondelete='cascade')
    sequence  = fields.Integer(default=10)
    category  = fields.Selection([
        ('exterior','Exterior'),('engine','Engine'),('brakes','Brakes & Suspension'),
        ('electrical','Electrical'),('interior','Interior'),('tyres','Tyres'),
        ('fluids','Fluids'),('other','Other'),
    ], required=True, default='engine')
    name      = fields.Char('Inspection Point', required=True)
    result    = fields.Selection([
        ('ok','OK'),('attention','Needs Attention'),('critical','Critical'),('na','N/A'),
    ], default='ok')
    recommend_repair = fields.Boolean('Recommend Repair')
    notes     = fields.Text('Notes')
    photo     = fields.Binary('Photo', attachment=True)
    technician_id = fields.Many2one('af.technician', 'Inspector')
```

---

### `models/af_parts_request.py`
```python
from odoo import models, fields, api

class AfPartsRequest(models.Model):
    _name  = 'af.parts.request'
    _description = 'Parts Request'
    _inherit = ['mail.thread']

    service_order_id    = fields.Many2one('af.service.order', ondelete='cascade')
    product_id          = fields.Many2one('product.product', 'Part', required=True)
    part_number         = fields.Char('Part Number')
    quantity_requested  = fields.Float('Qty Needed', default=1.0)
    quantity_available  = fields.Float('Qty in Stock', compute='_compute_availability')
    uom_id              = fields.Many2one(related='product_id.uom_id')
    state = fields.Selection([
        ('requested','Requested'),('available','Available'),
        ('partial','Partial'),('shortage','Shortage'),('ordered','Ordered'),
    ], default='requested', tracking=True)
    alternative_part    = fields.Char('Alternative Part #')
    estimated_arrival   = fields.Date('Est. Arrival')
    notes               = fields.Text()

    @api.depends('product_id')
    def _compute_availability(self):
        for r in self:
            r.quantity_available = r.product_id.qty_available if r.product_id else 0.0

    def action_check_stock(self):
        for r in self:
            r.quantity_available = r.product_id.qty_available
            if r.quantity_available >= r.quantity_requested:
                r.state = 'available'
            elif r.quantity_available > 0:
                r.state = 'partial'
            else:
                r.state = 'shortage'
```

---

### `models/af_feedback.py`
```python
from odoo import models, fields, api

class AfFeedback(models.Model):
    _name  = 'af.feedback'
    _description = 'Customer Feedback'
    _inherit = ['mail.thread']

    service_order_id = fields.Many2one('af.service.order', required=True)
    partner_id       = fields.Many2one('res.partner', 'Customer')
    date             = fields.Date(default=fields.Date.today)
    rating           = fields.Selection([
        ('1','1 – Very Poor'),('2','2 – Poor'),('3','3 – Average'),
        ('4','4 – Good'),('5','5 – Excellent'),
    ], required=True)
    rating_int       = fields.Integer(compute='_compute_rating_int', store=True)
    service_quality  = fields.Selection([('1','1'),('2','2'),('3','3'),('4','4'),('5','5')])
    communication    = fields.Selection([('1','1'),('2','2'),('3','3'),('4','4'),('5','5')])
    timeliness       = fields.Selection([('1','1'),('2','2'),('3','3'),('4','4'),('5','5')])
    would_recommend  = fields.Boolean('Would Recommend', default=True)
    comments         = fields.Text()

    @api.depends('rating')
    def _compute_rating_int(self):
        for r in self:
            r.rating_int = int(r.rating) if r.rating else 0
```

---

### `models/crm_lead_inherit.py`
Extend CRM Lead with vehicle & service fields:

```python
from odoo import models, fields, api

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    # Vehicle info captured in CRM
    vehicle_id         = fields.Many2one('af.vehicle', 'Vehicle')
    vehicle_make       = fields.Char('Vehicle Make')
    vehicle_model_name = fields.Char('Vehicle Model')
    vehicle_plate      = fields.Char('License Plate')
    mileage            = fields.Integer('Mileage (km)')
    complaint_text     = fields.Text('Customer Complaint')

    # Linked service order (after conversion)
    service_order_id   = fields.Many2one('af.service.order', 'Service Order', copy=False)
    service_order_count = fields.Integer(compute='_compute_service_count')

    @api.depends('service_order_id')
    def _compute_service_count(self):
        for r in self:
            r.service_order_count = 1 if r.service_order_id else 0

    def action_convert_to_service_order(self):
        """Open wizard to convert this CRM lead into a service order."""
        self.ensure_one()
        return {
            'type':    'ir.actions.act_window',
            'name':    'Create Service Order',
            'res_model': 'af.create.service.from.crm',
            'view_mode': 'form',
            'target':  'new',
            'context': {'default_crm_lead_id': self.id},
        }

    def action_view_service_order(self):
        return {'type':'ir.actions.act_window','res_model':'af.service.order',
                'res_id':self.service_order_id.id,'view_mode':'form'}
```

---

### `models/helpdesk_ticket_inherit.py`
Extend Helpdesk Ticket to link to service order:

```python
from odoo import models, fields, api

class HelpdeskTicket(models.Model):
    _inherit = 'helpdesk.ticket'

    vehicle_id       = fields.Many2one('af.vehicle', 'Vehicle')
    vehicle_plate    = fields.Char('License Plate')
    service_order_id = fields.Many2one('af.service.order', 'Service Order', copy=False)

    def action_create_service_order(self):
        """Convert helpdesk ticket to service order."""
        self.ensure_one()
        return {
            'type':    'ir.actions.act_window',
            'name':    'Create Service Order from Ticket',
            'res_model': 'af.create.service.from.helpdesk',
            'view_mode': 'form',
            'target':  'new',
            'context': {'default_helpdesk_id': self.id},
        }

    def action_view_service_order(self):
        return {'type':'ir.actions.act_window','res_model':'af.service.order',
                'res_id':self.service_order_id.id,'view_mode':'form'}
```

---

### `models/sale_order_inherit.py`
Extend Sale Order to link back to service order:

```python
from odoo import models, fields

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    service_order_id = fields.Many2one('af.service.order', 'Service Order', copy=False)

    def action_view_service_order(self):
        return {'type':'ir.actions.act_window','res_model':'af.service.order',
                'res_id':self.service_order_id.id,'view_mode':'form'}
```

---

### `models/stock_picking_inherit.py`
```python
from odoo import models, fields

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    service_order_ids = fields.Many2many('af.service.order', string='Service Orders')
```

---

### `models/res_partner_inherit.py`
Add vehicle history to customer contact:

```python
from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    vehicle_ids      = fields.One2many('af.vehicle', 'partner_id', 'Vehicles')
    vehicle_count    = fields.Integer(compute='_compute_vehicle_count')
    service_order_ids= fields.One2many('af.service.order', 'partner_id', 'Service Orders')
    service_count    = fields.Integer(compute='_compute_service_count')

    def _compute_vehicle_count(self):
        for r in self:
            r.vehicle_count = len(r.vehicle_ids)

    def _compute_service_count(self):
        for r in self:
            r.service_count = len(r.service_order_ids)

    def action_view_vehicles(self):
        return {'type':'ir.actions.act_window','name':'Vehicles','res_model':'af.vehicle',
                'view_mode':'kanban,list,form','domain':[('partner_id','=',self.id)],
                'context':{'default_partner_id':self.id}}

    def action_view_service_orders(self):
        return {'type':'ir.actions.act_window','name':'Service Orders',
                'res_model':'af.service.order','view_mode':'list,form',
                'domain':[('partner_id','=',self.id)]}
```

---

## PART 3 — WIZARDS

### `wizards/__init__.py`
```python
from . import af_create_service_from_crm
from . import af_create_service_from_helpdesk
from . import af_send_approval_wizard
from . import af_parts_shortage_wizard
```

### `wizards/af_create_service_from_crm.py`
```python
from odoo import models, fields, api, _

class AfCreateServiceFromCrm(models.TransientModel):
    _name = 'af.create.service.from.crm'
    _description = 'Create Service Order from CRM Lead'

    crm_lead_id  = fields.Many2one('crm.lead',    required=True)
    partner_id   = fields.Many2one('res.partner',  required=True)
    vehicle_id   = fields.Many2one('af.vehicle',   required=True)
    complaint    = fields.Text('Complaint', required=True)
    priority     = fields.Selection([('0','Normal'),('1','Urgent'),('2','Critical')], default='0')
    promised_delivery = fields.Datetime('Promised Delivery')

    @api.onchange('crm_lead_id')
    def _onchange_crm(self):
        if self.crm_lead_id:
            self.partner_id  = self.crm_lead_id.partner_id
            self.vehicle_id  = self.crm_lead_id.vehicle_id
            self.complaint   = self.crm_lead_id.complaint_text or self.crm_lead_id.description

    def action_create(self):
        so = self.env['af.service.order'].create({
            'partner_id':        self.partner_id.id,
            'vehicle_id':        self.vehicle_id.id,
            'complaint':         self.complaint,
            'priority':          self.priority,
            'promised_delivery': self.promised_delivery,
            'crm_lead_id':       self.crm_lead_id.id,
        })
        self.crm_lead_id.write({'service_order_id': so.id, 'stage_id':
            self.env['crm.stage'].search([('name','ilike','won')], limit=1).id})
        return {'type':'ir.actions.act_window','res_model':'af.service.order',
                'res_id':so.id,'view_mode':'form'}
```

### `wizards/af_create_service_from_helpdesk.py`
```python
from odoo import models, fields, api

class AfCreateServiceFromHelpdesk(models.TransientModel):
    _name = 'af.create.service.from.helpdesk'
    _description = 'Create Service Order from Helpdesk Ticket'

    helpdesk_id  = fields.Many2one('helpdesk.ticket', required=True)
    partner_id   = fields.Many2one('res.partner',      required=True)
    vehicle_id   = fields.Many2one('af.vehicle',       required=True)
    complaint    = fields.Text('Complaint', required=True)
    priority     = fields.Selection([('0','Normal'),('1','Urgent'),('2','Critical')], default='0')
    promised_delivery = fields.Datetime('Promised Delivery')

    @api.onchange('helpdesk_id')
    def _onchange_helpdesk(self):
        if self.helpdesk_id:
            self.partner_id = self.helpdesk_id.partner_id
            self.vehicle_id = self.helpdesk_id.vehicle_id
            self.complaint  = self.helpdesk_id.description or self.helpdesk_id.name

    def action_create(self):
        so = self.env['af.service.order'].create({
            'partner_id':        self.partner_id.id,
            'vehicle_id':        self.vehicle_id.id,
            'complaint':         self.complaint,
            'priority':          self.priority,
            'promised_delivery': self.promised_delivery,
            'helpdesk_id':       self.helpdesk_id.id,
        })
        self.helpdesk_id.service_order_id = so
        return {'type':'ir.actions.act_window','res_model':'af.service.order',
                'res_id':so.id,'view_mode':'form'}
```

### `wizards/af_send_approval_wizard.py`
```python
from odoo import models, fields, api, _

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
            self.email_to    = self.service_order_id.partner_id.email or ''
            self.job_line_ids= self.service_order_id.job_line_ids
            self.message     = f"""
                <p>Dear {self.service_order_id.partner_id.name},</p>
                <p>Please review and approve your vehicle service estimate.</p>
                <p>Vehicle: <strong>{self.service_order_id.vehicle_id.display_name}</strong></p>
                <p>Estimated Cost: <strong>{self.service_order_id.estimated_cost} AED</strong></p>
            """

    def action_send_and_approve_all(self):
        self.service_order_id.job_line_ids.write({'approved': True})
        self.service_order_id.action_approve()
        return {'type': 'ir.actions.act_window_close'}

    def action_send_email(self):
        self.service_order_id.action_send_approval()
        return {'type': 'ir.actions.act_window_close'}
```

### `wizards/af_parts_shortage_wizard.py`
```python
from odoo import models, fields

class AfPartsShortageWizard(models.TransientModel):
    _name = 'af.parts.shortage.wizard'
    _description = 'Parts Shortage Action'

    service_order_id   = fields.Many2one('af.service.order', required=True)
    shortage_line_ids  = fields.Many2many('af.parts.request', string='Shortage Parts')
    action_type        = fields.Selection([
        ('wait','Wait for Stock'),('alternative','Use Alternative Part'),
        ('order','Order from Supplier'),('inform','Inform Customer'),
    ], default='inform', required=True)
    notes = fields.Text('Notes / Instructions')

    def action_confirm(self):
        for part in self.shortage_line_ids:
            if self.action_type == 'order':
                part.state = 'ordered'
            elif self.action_type == 'alternative' and part.alternative_part:
                part.notes = f"Using alternative: {part.alternative_part}"
        self.service_order_id.message_post(
            body=f"Parts shortage handled: {self.action_type}. {self.notes or ''}"
        )
        return {'type': 'ir.actions.act_window_close'}
```

---

## PART 4 — WEBSITE BOOKING CONTROLLER

### `controllers/__init__.py`
```python
from . import website_booking
from . import portal_approval
```

### `controllers/website_booking.py`
Full website booking controller. Route: `/autoflow/book`

```python
from odoo import http, _
from odoo.http import request

class AutoFlowBooking(http.Controller):

    @http.route('/autoflow/book', type='http', auth='public', website=True)
    def booking_page(self, **kwargs):
        """Public booking form — show available services."""
        services = request.env['product.product'].sudo().search([
            ('type', '=', 'service'),
            ('sale_ok', '=', True),
        ])
        return request.render('autoflow_360.booking_page', {
            'services': services,
            'page_name': 'Book a Service',
        })

    @http.route('/autoflow/book/submit', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def booking_submit(self, **post):
        """Handle booking form submission."""
        sudo_env = request.env.sudo()

        # Find or create partner
        partner = sudo_env['res.partner'].search([('email','=',post.get('email'))], limit=1)
        if not partner:
            partner = sudo_env['res.partner'].create({
                'name':  post.get('name'),
                'email': post.get('email'),
                'phone': post.get('phone'),
            })

        # Find or create vehicle
        vehicle = sudo_env['af.vehicle'].search([
            ('license_plate','=', post.get('license_plate')),
        ], limit=1)
        if not vehicle:
            vehicle = sudo_env['af.vehicle'].create({
                'license_plate': post.get('license_plate'),
                'make':          post.get('make', 'Unknown'),
                'model':         post.get('model', 'Unknown'),
                'partner_id':    partner.id,
            })

        # Create CRM Lead first (captures the booking as a lead)
        lead = sudo_env['crm.lead'].create({
            'name':           f"Service Booking – {vehicle.display_name}",
            'partner_id':     partner.id,
            'vehicle_id':     vehicle.id,
            'vehicle_plate':  post.get('license_plate'),
            'complaint_text': post.get('complaint'),
            'description':    post.get('complaint'),
            'type':           'opportunity',
        })

        # Also create the service order directly
        service_order = sudo_env['af.service.order'].create({
            'partner_id':  partner.id,
            'vehicle_id':  vehicle.id,
            'complaint':   post.get('complaint') or 'General Service',
            'crm_lead_id': lead.id,
            'drop_type':   post.get('drop_type', 'dropoff'),
        })
        lead.service_order_id = service_order

        # Send confirmation email using mail template
        template = sudo_env['mail.template'].search([
            ('name','ilike','AutoFlow Booking Confirmation')
        ], limit=1)
        if template:
            template.send_mail(service_order.id, force_send=True)

        return request.render('autoflow_360.booking_confirm', {
            'service_order': service_order,
            'partner':       partner,
            'page_name':     'Booking Confirmed',
        })
```

### `controllers/portal_approval.py`
Customer portal: view & approve service orders

```python
from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager

class AutoFlowPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'service_order_count' in counters:
            values['service_order_count'] = request.env['af.service.order'].search_count([
                ('partner_id', '=', request.env.user.partner_id.id)
            ])
        return values

    @http.route('/my/service-orders', type='http', auth='user', website=True)
    def portal_service_orders(self, **kwargs):
        partner = request.env.user.partner_id
        orders  = request.env['af.service.order'].sudo().search([
            ('partner_id', '=', partner.id)
        ], order='id desc')
        return request.render('autoflow_360.portal_service_list', {
            'service_orders': orders,
            'page_name':      'My Service Orders',
        })

    @http.route('/my/service-orders/<int:order_id>', type='http', auth='user', website=True)
    def portal_service_detail(self, order_id, **kwargs):
        order = request.env['af.service.order'].sudo().browse(order_id)
        if order.partner_id != request.env.user.partner_id:
            return request.redirect('/my/service-orders')
        return request.render('autoflow_360.portal_service_detail', {
            'order':      order,
            'page_name':  f'Service Order {order.name}',
        })

    @http.route('/my/service-orders/<int:order_id>/approve', type='http', auth='user', website=True, methods=['POST'])
    def portal_approve(self, order_id, job_line_ids=None, **kwargs):
        order = request.env['af.service.order'].sudo().browse(order_id)
        if order.partner_id == request.env.user.partner_id:
            # Approve selected job lines
            if job_line_ids:
                approved_ids = [int(x) for x in request.httprequest.form.getlist('job_line_ids')]
                for line in order.job_line_ids:
                    line.approved = line.id in approved_ids
            else:
                order.job_line_ids.write({'approved': True})
            order.action_approve()
        return request.redirect(f'/my/service-orders/{order_id}')

    @http.route('/my/service-orders/<int:order_id>/reject', type='http', auth='user', website=True, methods=['POST'])
    def portal_reject(self, order_id, **kwargs):
        order = request.env['af.service.order'].sudo().browse(order_id)
        if order.partner_id == request.env.user.partner_id:
            order.action_reject()
        return request.redirect(f'/my/service-orders/{order_id}')
```

---

## PART 5 — WEBSITE TEMPLATES

### `website_templates/booking_page.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
<template id="booking_page" name="AutoFlow 360 — Book a Service">
    <t t-call="website.layout">
        <t t-set="pageName" t-value="'Book a Service'"/>
        <div class="container my-5">
            <div class="row justify-content-center">
                <div class="col-lg-8">

                    <!-- Header -->
                    <div class="text-center mb-5">
                        <h1 class="display-5 fw-bold" style="color:#0D3B6E;">
                            Book Your Service
                        </h1>
                        <p class="lead text-muted">
                            Fill in your details and we'll confirm your booking right away.
                        </p>
                    </div>

                    <!-- Booking Form -->
                    <form action="/autoflow/book/submit" method="post" class="af-booking-form">
                        <input type="hidden" name="csrf_token" t-att-value="request.csrf_token()"/>

                        <!-- Customer Info -->
                        <div class="card shadow-sm mb-4">
                            <div class="card-header" style="background:#0D3B6E; color:white;">
                                <h5 class="mb-0"><i class="fa fa-user me-2"/>Your Details</h5>
                            </div>
                            <div class="card-body">
                                <div class="row g-3">
                                    <div class="col-md-6">
                                        <label class="form-label fw-semibold">Full Name *</label>
                                        <input type="text" name="name" class="form-control"
                                               placeholder="John Smith" required="1"/>
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label fw-semibold">Email *</label>
                                        <input type="email" name="email" class="form-control"
                                               placeholder="john@example.com" required="1"/>
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label fw-semibold">Phone</label>
                                        <input type="tel" name="phone" class="form-control"
                                               placeholder="+971 50 123 4567"/>
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label fw-semibold">Drop-off Type</label>
                                        <select name="drop_type" class="form-select">
                                            <option value="dropoff">Drop-off</option>
                                            <option value="waiting">Waiting</option>
                                            <option value="fleet">Fleet Vehicle</option>
                                        </select>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <!-- Vehicle Info -->
                        <div class="card shadow-sm mb-4">
                            <div class="card-header" style="background:#0E7C86; color:white;">
                                <h5 class="mb-0"><i class="fa fa-car me-2"/>Vehicle Details</h5>
                            </div>
                            <div class="card-body">
                                <div class="row g-3">
                                    <div class="col-md-4">
                                        <label class="form-label fw-semibold">License Plate *</label>
                                        <input type="text" name="license_plate" class="form-control"
                                               placeholder="A 12345" required="1"/>
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label fw-semibold">Make</label>
                                        <input type="text" name="make" class="form-control"
                                               placeholder="Toyota"/>
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label fw-semibold">Model</label>
                                        <input type="text" name="model" class="form-control"
                                               placeholder="Camry"/>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <!-- Complaint -->
                        <div class="card shadow-sm mb-4">
                            <div class="card-header" style="background:#E8A020; color:white;">
                                <h5 class="mb-0"><i class="fa fa-wrench me-2"/>What needs attention?</h5>
                            </div>
                            <div class="card-body">
                                <textarea name="complaint" class="form-control" rows="4"
                                          placeholder="Describe the issue or service required..."
                                          required="1"/>
                            </div>
                        </div>

                        <div class="text-center">
                            <button type="submit" class="btn btn-lg px-5 py-3"
                                    style="background:#0D3B6E; color:white; border-radius:8px;">
                                <i class="fa fa-check-circle me-2"/>
                                Confirm Booking
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </t>
</template>
</odoo>
```

### `website_templates/booking_confirm.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
<template id="booking_confirm" name="AutoFlow 360 — Booking Confirmed">
    <t t-call="website.layout">
        <div class="container my-5">
            <div class="row justify-content-center">
                <div class="col-lg-6 text-center">
                    <div class="mb-4" style="font-size:80px; color:#1A8C5B;">
                        <i class="fa fa-check-circle"/>
                    </div>
                    <h2 class="fw-bold" style="color:#0D3B6E;">Booking Confirmed!</h2>
                    <p class="lead text-muted">
                        Your service order <strong t-esc="service_order.name"/>
                        has been created successfully.
                    </p>
                    <div class="card shadow-sm p-4 mb-4 text-start">
                        <table class="table table-borderless mb-0">
                            <tr>
                                <td class="fw-semibold text-muted">Reference</td>
                                <td><strong t-esc="service_order.name"/></td>
                            </tr>
                            <tr>
                                <td class="fw-semibold text-muted">Vehicle</td>
                                <td t-esc="service_order.vehicle_id.display_name"/>
                            </tr>
                            <tr>
                                <td class="fw-semibold text-muted">Status</td>
                                <td>
                                    <span class="badge" style="background:#0D3B6E;">
                                        <t t-esc="service_order.stage_id.name"/>
                                    </span>
                                </td>
                            </tr>
                        </table>
                    </div>
                    <a href="/my/service-orders" class="btn btn-primary me-2">
                        Track My Service
                    </a>
                    <a href="/autoflow/book" class="btn btn-outline-secondary">
                        Book Another
                    </a>
                </div>
            </div>
        </div>
    </t>
</template>
</odoo>
```

### `website_templates/portal_service_list.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
<template id="portal_service_list" name="My Service Orders" inherit_id="portal.portal_my_home"
          priority="30">
    <xpath expr="//div[hasclass('o_portal_docs')]" position="inside">
        <t t-if="service_order_count" t-call="portal.portal_docs_entry">
            <t t-set="title">Service Orders</t>
            <t t-set="url">/my/service-orders</t>
            <t t-set="count" t-value="service_order_count"/>
        </t>
    </xpath>
</template>

<template id="portal_service_list_page" name="Service Orders List">
    <t t-call="portal.portal_layout">
        <t t-set="breadcrumbs_searchbar" t-value="True"/>
        <t t-call="portal.portal_searchbar">
            <t t-set="title">My Service Orders</t>
        </t>
        <t t-if="not service_orders">
            <div class="alert alert-info">No service orders found.</div>
        </t>
        <t t-if="service_orders">
            <div class="card shadow-sm">
                <div class="card-body p-0">
                    <table class="table table-hover mb-0">
                        <thead style="background:#0D3B6E; color:white;">
                            <tr>
                                <th>Reference</th>
                                <th>Vehicle</th>
                                <th>Status</th>
                                <th>Intelligence Score</th>
                                <th>Promised</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <t t-foreach="service_orders" t-as="order">
                                <tr>
                                    <td><strong t-esc="order.name"/></td>
                                    <td t-esc="order.vehicle_id.display_name"/>
                                    <td>
                                        <span class="badge bg-secondary">
                                            <t t-esc="order.stage_id.name"/>
                                        </span>
                                    </td>
                                    <td>
                                        <span class="badge"
                                              t-attf-style="background:#{order.score_color}; color:white;">
                                            <t t-esc="order.intelligence_score"/>
                                            — <t t-esc="order.score_label"/>
                                        </span>
                                    </td>
                                    <td t-esc="order.promised_delivery"/>
                                    <td>
                                        <a t-attf-href="/my/service-orders/#{order.id}"
                                           class="btn btn-sm btn-primary">View</a>
                                    </td>
                                </tr>
                            </t>
                        </tbody>
                    </table>
                </div>
            </div>
        </t>
    </t>
</template>
</odoo>
```

### `website_templates/portal_service_detail.xml`
Full customer portal detail page with approve/reject buttons:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
<template id="portal_service_detail" name="Service Order Detail">
    <t t-call="portal.portal_layout">

        <!-- Intelligence Score Banner -->
        <div class="af-score-banner p-3 mb-3 rounded"
             t-attf-style="border-left: 6px solid #{order.score_color}; background: #f8f9fa;">
            <div class="d-flex align-items-center gap-3">
                <div class="af-score-circle"
                     t-attf-style="background:#{order.score_color}; color:white;
                                   width:60px; height:60px; border-radius:50%;
                                   display:flex; align-items:center; justify-content:center;
                                   font-size:20px; font-weight:bold;">
                    <t t-esc="order.intelligence_score"/>
                </div>
                <div>
                    <h5 class="mb-0" t-attf-style="color:#{order.score_color};">
                        <t t-esc="order.score_label"/>
                    </h5>
                    <small class="text-muted">Service Intelligence Score</small>
                </div>
                <t t-if="order.delay_risk">
                    <div class="alert alert-danger mb-0 py-1 px-3 ms-auto">
                        <i class="fa fa-exclamation-triangle"/>
                        Delay Risk Detected
                    </div>
                </t>
            </div>
        </div>

        <!-- Order Info -->
        <div class="card shadow-sm mb-4">
            <div class="card-header fw-bold" style="background:#0D3B6E; color:white;">
                Service Order <t t-esc="order.name"/>
            </div>
            <div class="card-body">
                <div class="row">
                    <div class="col-md-6">
                        <p><strong>Vehicle:</strong>
                            <t t-esc="order.vehicle_id.display_name"/></p>
                        <p><strong>Stage:</strong>
                            <span class="badge bg-primary"><t t-esc="order.stage_id.name"/></span></p>
                        <p><strong>Technician:</strong>
                            <t t-esc="order.technician_id.name or 'Not yet assigned'"/></p>
                    </div>
                    <div class="col-md-6">
                        <p><strong>Received:</strong>
                            <t t-esc="order.date_received"/></p>
                        <p><strong>Promised Delivery:</strong>
                            <t t-esc="order.promised_delivery"/></p>
                        <p><strong>Approval Status:</strong>
                            <t t-esc="order.approval_state"/></p>
                    </div>
                </div>
                <hr/>
                <p><strong>Your Complaint:</strong></p>
                <p t-esc="order.complaint"/>
            </div>
        </div>

        <!-- Job Lines Approval Form -->
        <t t-if="order.approval_state in ('pending','sent')">
            <div class="card shadow-sm mb-4 border-warning">
                <div class="card-header fw-bold bg-warning text-dark">
                    <i class="fa fa-clipboard-check me-2"/>
                    Approve Service Jobs
                </div>
                <div class="card-body">
                    <p class="text-muted">Select the jobs you approve. Unselected items will not be performed.</p>
                    <form t-attf-action="/my/service-orders/#{order.id}/approve" method="post">
                        <input type="hidden" name="csrf_token" t-att-value="request.csrf_token()"/>
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Approve</th>
                                    <th>Description</th>
                                    <th>Type</th>
                                    <th>Qty</th>
                                    <th>Price</th>
                                    <th>Subtotal</th>
                                </tr>
                            </thead>
                            <tbody>
                                <t t-foreach="order.job_line_ids" t-as="line">
                                    <tr>
                                        <td>
                                            <input type="checkbox" name="job_line_ids"
                                                   t-att-value="line.id"
                                                   t-att-checked="line.approved"/>
                                        </td>
                                        <td t-esc="line.name"/>
                                        <td t-esc="line.job_type"/>
                                        <td t-esc="line.quantity"/>
                                        <td t-esc="line.price_unit"/>
                                        <td><strong t-esc="line.price_subtotal"/></td>
                                    </tr>
                                </t>
                            </tbody>
                            <tfoot>
                                <tr>
                                    <td colspan="5" class="text-end fw-bold">Total Estimate:</td>
                                    <td><strong t-esc="order.estimated_cost"/></td>
                                </tr>
                            </tfoot>
                        </table>
                        <div class="d-flex gap-2">
                            <button type="submit" class="btn btn-success">
                                <i class="fa fa-check me-1"/> Approve Selected
                            </button>
                        </div>
                    </form>
                    <form t-attf-action="/my/service-orders/#{order.id}/reject" method="post"
                          class="mt-2">
                        <input type="hidden" name="csrf_token" t-att-value="request.csrf_token()"/>
                        <button type="submit" class="btn btn-outline-danger">
                            <i class="fa fa-times me-1"/> Reject All
                        </button>
                    </form>
                </div>
            </div>
        </t>

        <!-- Approved message -->
        <t t-if="order.approval_state == 'approved'">
            <div class="alert alert-success">
                <i class="fa fa-check-circle me-2"/>
                You have approved this service estimate. Our team will proceed with the work.
            </div>
        </t>
        <t t-if="order.approval_state == 'rejected'">
            <div class="alert alert-danger">
                <i class="fa fa-times-circle me-2"/>
                You rejected this estimate. Please contact us if you change your mind.
            </div>
        </t>

        <div class="text-center mt-3">
            <a href="/my/service-orders" class="btn btn-outline-secondary">
                <i class="fa fa-arrow-left me-1"/> Back to My Orders
            </a>
        </div>
    </t>
</template>
</odoo>
```

---

## PART 6 — DATA FILES

### `data/af_sequence_data.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="seq_service_order" model="ir.sequence">
        <field name="name">AutoFlow Service Order</field>
        <field name="code">af.service.order</field>
        <field name="prefix">AF/%(year)s/%(month)s/</field>
        <field name="padding">4</field>
        <field name="company_id" eval="False"/>
    </record>
</odoo>
```

### `data/af_stage_data.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="stage_booked"     model="af.service.stage"><field name="name">Booked</field><field name="sequence">1</field></record>
    <record id="stage_received"   model="af.service.stage"><field name="name">Vehicle Received</field><field name="sequence">2</field></record>
    <record id="stage_inspection" model="af.service.stage"><field name="name">Inspection</field><field name="sequence">3</field></record>
    <record id="stage_approval"   model="af.service.stage"><field name="name">Awaiting Approval</field><field name="sequence">4</field></record>
    <record id="stage_parts"      model="af.service.stage"><field name="name">Parts Reserved</field><field name="sequence">5</field></record>
    <record id="stage_wip"        model="af.service.stage"><field name="name">Work in Progress</field><field name="sequence">6</field></record>
    <record id="stage_qc"         model="af.service.stage"><field name="name">Quality Check</field><field name="sequence">7</field></record>
    <record id="stage_ready"      model="af.service.stage"><field name="name">Ready for Delivery</field><field name="sequence">8</field></record>
    <record id="stage_invoiced"   model="af.service.stage"><field name="name">Invoiced</field><field name="sequence">9</field><field name="is_done">True</field></record>
    <record id="stage_feedback"   model="af.service.stage"><field name="name">Feedback Collected</field><field name="sequence">10</field><field name="is_done">True</field><field name="fold">True</field></record>
    <record id="stage_cancelled"  model="af.service.stage"><field name="name">Cancelled</field><field name="sequence">99</field><field name="is_cancelled">True</field><field name="fold">True</field></record>
</odoo>
```

### `data/af_mail_template_data.xml`
Create these 4 email templates:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>

    <!-- 1. Booking Confirmation -->
    <record id="mail_template_booking_confirm" model="mail.template">
        <field name="name">AutoFlow Booking Confirmation</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="subject">✅ Booking Confirmed – {{ object.name }}</field>
        <field name="email_to">{{ object.partner_id.email }}</field>
        <field name="body_html"><![CDATA[
<div style="font-family:Arial,sans-serif; max-width:600px; margin:0 auto;">
  <div style="background:#0D3B6E; padding:24px; text-align:center;">
    <h1 style="color:white; margin:0;">AutoFlow 360</h1>
    <p style="color:#E8A020; margin:4px 0;">Your Booking is Confirmed</p>
  </div>
  <div style="padding:24px; background:#f8f9fa;">
    <p>Dear <strong>{{ object.partner_id.name }}</strong>,</p>
    <p>Your service booking has been received. Here are your details:</p>
    <table style="width:100%; border-collapse:collapse; margin:16px 0;">
      <tr style="background:#0D3B6E; color:white;"><td colspan="2" style="padding:8px 12px; font-weight:bold;">Service Order Details</td></tr>
      <tr><td style="padding:8px 12px; border:1px solid #dee2e6; font-weight:bold;">Reference</td><td style="padding:8px 12px; border:1px solid #dee2e6;">{{ object.name }}</td></tr>
      <tr><td style="padding:8px 12px; border:1px solid #dee2e6; font-weight:bold;">Vehicle</td><td style="padding:8px 12px; border:1px solid #dee2e6;">{{ object.vehicle_id.display_name }}</td></tr>
      <tr><td style="padding:8px 12px; border:1px solid #dee2e6; font-weight:bold;">Status</td><td style="padding:8px 12px; border:1px solid #dee2e6;">{{ object.stage_id.name }}</td></tr>
    </table>
    <p>You can track your vehicle status anytime at:</p>
    <a href="/my/service-orders" style="background:#0D3B6E; color:white; padding:12px 24px; border-radius:6px; text-decoration:none; display:inline-block;">Track My Service</a>
  </div>
</div>
        ]]></field>
        <field name="auto_delete" eval="True"/>
    </record>

    <!-- 2. Approval Request -->
    <record id="mail_template_approval_request" model="mail.template">
        <field name="name">AutoFlow Customer Approval Request</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="subject">🔧 Action Required: Approve Your Service Estimate – {{ object.name }}</field>
        <field name="email_to">{{ object.partner_id.email }}</field>
        <field name="body_html"><![CDATA[
<div style="font-family:Arial,sans-serif; max-width:600px; margin:0 auto;">
  <div style="background:#0D3B6E; padding:24px; text-align:center;">
    <h1 style="color:white; margin:0;">AutoFlow 360</h1>
    <p style="color:#E8A020;">Service Estimate Ready for Your Approval</p>
  </div>
  <div style="padding:24px;">
    <p>Dear <strong>{{ object.partner_id.name }}</strong>,</p>
    <p>Our team has completed the inspection of your vehicle <strong>{{ object.vehicle_id.display_name }}</strong> and has prepared a service estimate for your approval.</p>
    <p><strong>Estimated Cost: {{ object.estimated_cost }} AED</strong></p>
    <p>Please click below to review and approve or reject the recommended jobs:</p>
    <a href="/my/service-orders/{{ object.id }}" style="background:#E8A020; color:white; padding:14px 28px; border-radius:6px; text-decoration:none; display:inline-block; font-weight:bold;">Review &amp; Approve</a>
    <p style="margin-top:24px; color:#666;">This approval is required before we proceed with any work.</p>
  </div>
</div>
        ]]></field>
        <field name="auto_delete" eval="True"/>
    </record>

    <!-- 3. Delay Alert to Customer -->
    <record id="mail_template_delay_alert" model="mail.template">
        <field name="name">AutoFlow Delay Alert to Customer</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="subject">⚠️ Service Update: {{ object.name }} – Slight Delay</field>
        <field name="email_to">{{ object.partner_id.email }}</field>
        <field name="body_html"><![CDATA[
<div style="font-family:Arial,sans-serif; max-width:600px; margin:0 auto;">
  <div style="background:#C0392B; padding:24px; text-align:center;">
    <h1 style="color:white; margin:0;">⚠️ Service Update</h1>
  </div>
  <div style="padding:24px;">
    <p>Dear <strong>{{ object.partner_id.name }}</strong>,</p>
    <p>We want to keep you informed. Your vehicle <strong>{{ object.vehicle_id.display_name }}</strong> ({{ object.name }}) may experience a slight delay.</p>
    <p>Our team is working to resolve this as quickly as possible. We will update you shortly.</p>
    <a href="/my/service-orders/{{ object.id }}" style="background:#0D3B6E; color:white; padding:12px 24px; border-radius:6px; text-decoration:none; display:inline-block;">Check Status</a>
  </div>
</div>
        ]]></field>
        <field name="auto_delete" eval="True"/>
    </record>

    <!-- 4. Vehicle Ready for Collection -->
    <record id="mail_template_vehicle_ready" model="mail.template">
        <field name="name">AutoFlow Vehicle Ready for Collection</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="subject">🚗 Your Vehicle is Ready! – {{ object.name }}</field>
        <field name="email_to">{{ object.partner_id.email }}</field>
        <field name="body_html"><![CDATA[
<div style="font-family:Arial,sans-serif; max-width:600px; margin:0 auto;">
  <div style="background:#1A8C5B; padding:24px; text-align:center;">
    <h1 style="color:white; margin:0;">✅ Vehicle Ready!</h1>
  </div>
  <div style="padding:24px;">
    <p>Dear <strong>{{ object.partner_id.name }}</strong>,</p>
    <p>Great news! Your vehicle <strong>{{ object.vehicle_id.display_name }}</strong> has been serviced and is ready for collection.</p>
    <p><strong>Service Order:</strong> {{ object.name }}<br/>
       <strong>Completed:</strong> {{ object.date_completed }}</p>
    <p>Please collect your vehicle at your earliest convenience. We look forward to seeing you.</p>
  </div>
</div>
        ]]></field>
        <field name="auto_delete" eval="True"/>
    </record>

</odoo>
```

### `data/af_automated_actions.xml`
Wire up all automatic triggers:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>

    <!-- Action 1: Send Delay Alert when delay_risk becomes True -->
    <record id="action_delay_risk_alert" model="base.automation">
        <field name="name">AutoFlow – Send Delay Alert Email</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="trigger">on_write</field>
        <field name="filter_pre_domain">[('delay_risk','=',False)]</field>
        <field name="filter_domain">[('delay_risk','=',True)]</field>
        <field name="action_server_ids" eval="[(0,0,{
            'name': 'Send Delay Alert',
            'model_id': ref('model_af_service_order'),
            'state': 'email',
            'template_id': ref('mail_template_delay_alert'),
        })]"/>
    </record>

    <!-- Action 2: When stage = Ready for Delivery → send vehicle ready email -->
    <record id="action_vehicle_ready_email" model="base.automation">
        <field name="name">AutoFlow – Vehicle Ready Notification</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="trigger">on_write</field>
        <field name="filter_domain">[('stage_id.name','=','Ready for Delivery')]</field>
        <field name="action_server_ids" eval="[(0,0,{
            'name': 'Send Vehicle Ready Email',
            'model_id': ref('model_af_service_order'),
            'state': 'email',
            'template_id': ref('mail_template_vehicle_ready'),
        })]"/>
    </record>

    <!-- Action 3: When approval_state = sent → send approval request email -->
    <record id="action_approval_request_email" model="base.automation">
        <field name="name">AutoFlow – Send Approval Request</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="trigger">on_write</field>
        <field name="filter_pre_domain">[('approval_state','!=','sent')]</field>
        <field name="filter_domain">[('approval_state','=','sent')]</field>
        <field name="action_server_ids" eval="[(0,0,{
            'name': 'Send Approval Email',
            'model_id': ref('model_af_service_order'),
            'state': 'email',
            'template_id': ref('mail_template_approval_request'),
        })]"/>
    </record>

    <!-- Action 4: When parts_state = shortage → post chatter message + activity -->
    <record id="action_parts_shortage_alert" model="base.automation">
        <field name="name">AutoFlow – Parts Shortage Alert</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="trigger">on_write</field>
        <field name="filter_pre_domain">[('parts_state','!=','shortage')]</field>
        <field name="filter_domain">[('parts_state','=','shortage')]</field>
        <field name="action_server_ids" eval="[(0,0,{
            'name': 'Post Shortage Alert',
            'model_id': ref('model_af_service_order'),
            'state': 'code',
            'code': '''
for record in records:
    record.message_post(
        body=&quot;&lt;b&gt;⚠️ Parts Shortage Alert&lt;/b&gt;: One or more parts for this service order are not available in stock. Please review the Parts tab and take action.&quot;,
        message_type=&quot;notification&quot;,
        subtype_xmlid=&quot;mail.mt_note&quot;,
    )
    record.activity_schedule(
        &quot;mail.mail_activity_data_todo&quot;,
        summary=&quot;Parts Shortage — Action Required&quot;,
        note=&quot;Check parts availability and order or find alternatives.&quot;,
    )
''',
        })]"/>
    </record>

    <!-- Action 5: On create → send booking confirmation email -->
    <record id="action_booking_confirm_email" model="base.automation">
        <field name="name">AutoFlow – Booking Confirmation Email</field>
        <field name="model_id" ref="model_af_service_order"/>
        <field name="trigger">on_create</field>
        <field name="action_server_ids" eval="[(0,0,{
            'name': 'Send Booking Confirm',
            'model_id': ref('model_af_service_order'),
            'state': 'email',
            'template_id': ref('mail_template_booking_confirm'),
        })]"/>
    </record>

</odoo>
```

---

## PART 7 — VIEWS (BACKEND)

### CRM Lead Inherited View — `views/crm_lead_inherit_views.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="crm_lead_view_form_inherit_af" model="ir.ui.view">
        <field name="name">crm.lead.form.af</field>
        <field name="model">crm.lead</field>
        <field name="inherit_id" ref="crm.crm_lead_all_leads"/>
        <field name="arch" type="xml">
            <!-- Smart button for service order -->
            <xpath expr="//div[hasclass('oe_button_box')]" position="inside">
                <button class="oe_stat_button" type="object"
                        name="action_view_service_order" icon="fa-wrench"
                        invisible="service_order_count == 0">
                    <div class="o_stat_info">
                        <span class="o_stat_value">
                            <field name="service_order_count"/>
                        </span>
                        <span class="o_stat_text">Service Order</span>
                    </div>
                </button>
            </xpath>
            <!-- Vehicle section inside CRM form -->
            <xpath expr="//field[@name='partner_id']" position="after">
                <separator string="Vehicle Information"/>
                <group>
                    <group>
                        <field name="vehicle_id" domain="[('partner_id','=',partner_id)]"/>
                        <field name="vehicle_plate"/>
                        <field name="vehicle_make"/>
                        <field name="vehicle_model_name"/>
                        <field name="mileage"/>
                    </group>
                </group>
                <field name="complaint_text" placeholder="Describe the customer's complaint..."/>
            </xpath>
        </field>
    </record>

    <!-- Button on CRM form to convert to service order -->
    <record id="crm_lead_view_form_button_af" model="ir.ui.view">
        <field name="name">crm.lead.form.button.af</field>
        <field name="model">crm.lead</field>
        <field name="inherit_id" ref="crm.crm_lead_all_leads"/>
        <field name="arch" type="xml">
            <xpath expr="//header" position="inside">
                <button name="action_convert_to_service_order" type="object"
                        string="Create Service Order"
                        class="btn-primary"
                        invisible="service_order_count != 0"/>
            </xpath>
        </field>
    </record>
</odoo>
```

### Helpdesk Ticket Inherited View — `views/helpdesk_ticket_inherit_views.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="helpdesk_ticket_view_form_inherit_af" model="ir.ui.view">
        <field name="name">helpdesk.ticket.form.af</field>
        <field name="model">helpdesk.ticket</field>
        <field name="inherit_id" ref="helpdesk.helpdesk_ticket_view_form"/>
        <field name="arch" type="xml">
            <xpath expr="//div[hasclass('oe_button_box')]" position="inside">
                <button class="oe_stat_button" type="object"
                        name="action_view_service_order" icon="fa-wrench"
                        invisible="not service_order_id">
                    <div class="o_stat_info">
                        <span class="o_stat_value">1</span>
                        <span class="o_stat_text">Service Order</span>
                    </div>
                </button>
            </xpath>
            <xpath expr="//field[@name='partner_id']" position="after">
                <group string="Vehicle">
                    <field name="vehicle_id" domain="[('partner_id','=',partner_id)]"/>
                    <field name="vehicle_plate"/>
                </group>
            </xpath>
            <xpath expr="//header" position="inside">
                <button name="action_create_service_order" type="object"
                        string="Create Service Order" class="btn-primary"
                        invisible="service_order_id != False"/>
            </xpath>
        </field>
    </record>
</odoo>
```

### Sale Order Inherited View — `views/sale_order_inherit_views.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="sale_order_view_form_inherit_af" model="ir.ui.view">
        <field name="name">sale.order.form.af</field>
        <field name="model">sale.order</field>
        <field name="inherit_id" ref="sale.view_order_form"/>
        <field name="arch" type="xml">
            <xpath expr="//div[hasclass('oe_button_box')]" position="inside">
                <button class="oe_stat_button" type="object"
                        name="action_view_service_order" icon="fa-car"
                        invisible="not service_order_id">
                    <div class="o_stat_info">
                        <span class="o_stat_value">1</span>
                        <span class="o_stat_text">Service Order</span>
                    </div>
                </button>
            </xpath>
        </field>
    </record>
</odoo>
```

### Customer Contact Inherited View — `views/res_partner_inherit_views.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="res_partner_view_form_inherit_af" model="ir.ui.view">
        <field name="name">res.partner.form.af</field>
        <field name="model">res.partner</field>
        <field name="inherit_id" ref="base.view_partner_form"/>
        <field name="arch" type="xml">
            <xpath expr="//div[hasclass('oe_button_box')]" position="inside">
                <button class="oe_stat_button" type="object"
                        name="action_view_vehicles" icon="fa-car"
                        invisible="vehicle_count == 0">
                    <div class="o_stat_info">
                        <span class="o_stat_value"><field name="vehicle_count"/></span>
                        <span class="o_stat_text">Vehicles</span>
                    </div>
                </button>
                <button class="oe_stat_button" type="object"
                        name="action_view_service_orders" icon="fa-wrench"
                        invisible="service_count == 0">
                    <div class="o_stat_info">
                        <span class="o_stat_value"><field name="service_count"/></span>
                        <span class="o_stat_text">Service Orders</span>
                    </div>
                </button>
            </xpath>
        </field>
    </record>
</odoo>
```

---

## PART 8 — SERVICE ORDER FORM VIEW (FULL)

### `views/af_service_order_views.xml`
Build the complete form with ALL sections:

**HEADER:** statusbar on stage_id + these header buttons:
- "Start Inspection" (action_start_inspection, invisible if inspection_done)
- "Complete Inspection" (action_complete_inspection)  
- "Create Sale Order" (action_create_sale_order, invisible if sale_order_id exists)
- "Send for Approval" (action_send_approval, btn-warning, invisible if sale_order_id is empty)
- "Approve" (action_approve, btn-success, visible if approval_state=sent)
- "Reject" (action_reject, btn-danger, visible if approval_state=sent)
- "Reserve Parts" (action_reserve_parts)
- "Create Task" (action_create_task)
- "Mark Done" (action_mark_done, btn-success)
- "Create Invoice" (action_create_invoice, visible if stage is_done)
- "Request Feedback" (action_request_feedback)

**SMART BUTTONS (oe_button_box):**
- invoice_count → action_view_invoices (icon fa-file-invoice)
- sale_order_id → action_view_sale_order (icon fa-file-text)
- task_id → action_view_task (icon fa-tasks)
- len(stock_picking_ids) → action_view_parts_pickings (icon fa-cubes)
- intelligence_score colored badge (no action, just display)

**DELAY RISK BANNER** (full width red alert, only visible if delay_risk=True):
```xml
<div class="alert alert-danger" role="alert" invisible="delay_risk == False">
    <strong>⚠ DELAY RISK DETECTED</strong> — This service order has a Service Intelligence Score
    below 60. Immediate action is required to avoid missing the promised delivery time.
    Score: <field name="intelligence_score" readonly="1"/>% — <field name="score_label" readonly="1"/>
</div>
```

**SCORE INFO BAR** (colored bar showing the 5 score components):
Show: approval_state badge | parts_state badge | technician assigned yes/no | promised delivery countdown | kanban_state widget

**BODY** (sheet, 2 columns):
Left: name(readonly), partner_id, vehicle_id, vehicle_plate(readonly), vehicle_make(readonly), complaint, mileage_in, drop_type, priority(widget=priority), date_received, promised_delivery, technician_id, advisor_id, advisor_notes(html)
Right: estimated_cost(monetary, readonly), actual_hours, approval_state, parts_state, inspection_done, date_completed, crm_lead_id(readonly), helpdesk_id(readonly), sale_order_id(readonly)

**NOTEBOOK TABS:**

Tab 1 "Job Lines": job_line_ids editable list with product_id, name, job_type, quantity, price_unit, price_subtotal(readonly), approved(checkbox), technician_id, estimated_hours. Footer: total estimated_cost. Buttons: Add Labour, Add Part.

Tab 2 "Inspection": inspection_ids editable list grouped by category with name, result(colored selection using decoration-danger/warning/success), recommend_repair, notes, photo. Button: "Add Standard Checklist".

Tab 3 "Parts": parts_request_ids editable list with product_id, part_number, quantity_requested, quantity_available(readonly colored green/red), state(badge), alternative_part, estimated_arrival. Buttons: "Check All Stock" (calls action_reserve_parts), "Handle Shortage" (opens shortage wizard). Summary footer counts.

Tab 4 "Approval": approval_state, approval_date(readonly), approval_notes. Show job_line_ids readonly with approved checkboxes. Buttons: "Send for Approval", "Approve All (Walk-in)".

Tab 5 "Linked Documents": sale_order_id(readonly+button), crm_lead_id(readonly), helpdesk_id(readonly), task_id(readonly), stock_picking_ids(list readonly), invoice_ids(list readonly).

Tab 6 "Feedback": feedback_ids list with date, rating, service_quality, timeliness, would_recommend, comments. Show avg_rating at bottom.

**Chatter** at bottom.

**KANBAN VIEW:** Card must show:
- Reference name (bold) + priority stars
- Customer name + vehicle plate
- Intelligence Score circle (colored background matching score_color)
- Delay risk red badge if True
- Stage (colored ribbon top-left)
- Technician or "Unassigned" 
- Approval state badge + Parts state badge
- Promised delivery (red if overdue)
- Estimated cost

**LIST VIEW** with `decoration-danger="delay_risk"` and `decoration-warning="intelligence_score &lt; 60"` and `decoration-success="stage_id.is_done"`:
Columns: name, partner_id, vehicle_plate, stage_id, priority, technician_id, approval_state, parts_state, intelligence_score, promised_delivery, estimated_cost, delay_risk(checkbox)

---

## PART 9 — SECURITY

### `security/af_security.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="module_category_af" model="ir.module.category">
        <field name="name">AutoFlow 360</field>
        <field name="sequence">100</field>
    </record>
    <record id="group_af_user" model="res.groups">
        <field name="name">Workshop User</field>
        <field name="category_id" ref="module_category_af"/>
    </record>
    <record id="group_af_advisor" model="res.groups">
        <field name="name">Service Advisor</field>
        <field name="category_id" ref="module_category_af"/>
        <field name="implied_ids" eval="[(4, ref('group_af_user'))]"/>
    </record>
    <record id="group_af_manager" model="res.groups">
        <field name="name">Workshop Manager</field>
        <field name="category_id" ref="module_category_af"/>
        <field name="implied_ids" eval="[(4, ref('group_af_advisor'))]"/>
    </record>
</odoo>
```

### `security/ir.model.access.csv`
```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_af_vehicle_user,af.vehicle.user,model_af_vehicle,group_af_user,1,0,0,0
access_af_vehicle_advisor,af.vehicle.advisor,model_af_vehicle,group_af_advisor,1,1,1,0
access_af_vehicle_manager,af.vehicle.manager,model_af_vehicle,group_af_manager,1,1,1,1
access_af_service_order_user,af.service.order.user,model_af_service_order,group_af_user,1,0,0,0
access_af_service_order_advisor,af.service.order.advisor,model_af_service_order,group_af_advisor,1,1,1,0
access_af_service_order_manager,af.service.order.manager,model_af_service_order,group_af_manager,1,1,1,1
access_af_service_stage_user,af.service.stage.user,model_af_service_stage,group_af_user,1,0,0,0
access_af_service_stage_manager,af.service.stage.manager,model_af_service_stage,group_af_manager,1,1,1,1
access_af_job_line_user,af.job.line.user,model_af_job_line,group_af_user,1,0,0,0
access_af_job_line_advisor,af.job.line.advisor,model_af_job_line,group_af_advisor,1,1,1,1
access_af_inspection_user,af.inspection.user,model_af_inspection,group_af_user,1,0,0,0
access_af_inspection_advisor,af.inspection.advisor,model_af_inspection,group_af_advisor,1,1,1,1
access_af_technician_user,af.technician.user,model_af_technician,group_af_user,1,0,0,0
access_af_technician_advisor,af.technician.advisor,model_af_technician,group_af_advisor,1,1,1,0
access_af_technician_manager,af.technician.manager,model_af_technician,group_af_manager,1,1,1,1
access_af_parts_request_user,af.parts.request.user,model_af_parts_request,group_af_user,1,0,0,0
access_af_parts_request_advisor,af.parts.request.advisor,model_af_parts_request,group_af_advisor,1,1,1,1
access_af_feedback_user,af.feedback.user,model_af_feedback,group_af_user,1,0,0,0
access_af_feedback_advisor,af.feedback.advisor,model_af_feedback,group_af_advisor,1,1,1,0
access_af_create_service_crm,af.create.service.crm,model_af_create_service_from_crm,group_af_advisor,1,1,1,1
access_af_create_service_helpdesk,af.create.service.helpdesk,model_af_create_service_from_helpdesk,group_af_advisor,1,1,1,1
access_af_send_approval_wizard,af.send.approval.wizard,model_af_send_approval_wizard,group_af_advisor,1,1,1,1
access_af_parts_shortage_wizard,af.parts.shortage.wizard,model_af_parts_shortage_wizard,group_af_advisor,1,1,1,1
```

---

## PART 10 — PDF REPORT TEMPLATE

### `report/af_service_order_report_template.xml`
Create a full professional PDF with:
- AutoFlow 360 logo header (dark navy background, white text)
- Customer info box (left) + Vehicle info box (right)
- Service reference, dates, technician, stage
- Complaint / advisor notes section
- Job Lines table: #, Description, Type, Qty, Unit Price, Subtotal, Approved tick
- Inspection summary: Category | Item | Result (color coded) | Recommend Repair
- Parts list: Part | Part# | Qty Needed | Qty Available | Status
- Totals section: Subtotal, estimated total
- Approval section: Status, approved on, approval notes
- Signature lines: Customer signature | Technician signature
- Footer: AutoFlow 360 | page X of Y

---

## PART 11 — INSTALLATION COMMANDS

After Claude Code creates all files, run these commands from `Desktop/odoo/server/`:

```bash
# Step 1: Check Python syntax on all model files
python -c "
import ast, os, sys
errors = []
for root, dirs, files in os.walk('Workshop/autoflow_360/models'):
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f)
            try:
                ast.parse(open(path).read())
            except SyntaxError as e:
                errors.append(f'{path}: {e}')
for root, dirs, files in os.walk('Workshop/autoflow_360/wizards'):
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f)
            try:
                ast.parse(open(path).read())
            except SyntaxError as e:
                errors.append(f'{path}: {e}')
if errors:
    print('SYNTAX ERRORS:')
    for e in errors: print(e)
    sys.exit(1)
else:
    print('All Python files OK')
"

# Step 2: Update module
python odoo -c odoo.conf -u autoflow_360 --stop-after-init

# Step 3: Start server
python odoo -c odoo.conf
```

Then in Odoo browser:
1. Settings → Apps → Search "AutoFlow 360" → Install
2. Navigate to AutoFlow 360 menu
3. Go to Website → visit /autoflow/book to test booking form
4. Log in as portal user → /my/service-orders to test approval

---

## COMPLETE INTEGRATION FLOW VERIFICATION CHECKLIST

After install, verify this complete flow works end-to-end:

```
[WEBSITE]                [CRM]               [SERVICE ORDER]
Customer fills      →    CRM Lead created  →  Service Order linked
booking form at          with vehicle            to lead
/autoflow/book           & complaint

[HELPDESK]                                   [SERVICE ORDER]
Customer calls      →    Helpdesk Ticket   →  Button: Create
with complaint           created               Service Order

[SERVICE ORDER]     [SALE ORDER]             [PORTAL]
Advisor adds   →    Sale Order created  →    Customer gets email
job lines +         with line items          → visits /my/service-orders
sends approval                               → approves/rejects jobs

[SERVICE ORDER]     [INVENTORY]              [PROJECT]
Advisor clicks →    Stock Picking       →    Project Task
Reserve Parts       created + parts          created for
                    reserved                 technician

[AUTOMATED ACTIONS] fire on:
- delay_risk=True          → Customer delay alert email sent
- stage = Ready            → Customer vehicle ready email sent
- approval_state = sent    → Customer approval request email sent
- parts_state = shortage   → Internal chatter alert + activity created
- on_create                → Booking confirmation email sent

[ACCOUNTING]        [FEEDBACK]
Invoice created →   Payment recorded  →  Feedback request sent
from sale order                           → Customer rates service
```

---

## CRITICAL IMPLEMENTATION NOTES

1. **Odoo 17 XML syntax**: Use `<list>` not `<tree>`. Use `invisible="condition"` directly, not `attrs`. Use `column_invisible` inside list views.

2. **helpdesk dependency**: If `helpdesk` module is not available in your Odoo installation, remove it from `depends` in manifest and remove `helpdesk_ticket_inherit.py` and its view. The rest still works.

3. **Every action reference** in `af_menus.xml` must have a corresponding `ir.actions.act_window` defined in a view XML file loaded before the menus file.

4. **Portal templates** inherit from `portal.portal_layout` — this requires the `portal` module which is included in depends.

5. **Website booking** route `/autoflow/book` requires `website` module. Test with: open browser → `http://localhost:8069/autoflow/book`

6. **Mail templates** reference `model_af_service_order` — this external ID is auto-generated by Odoo from the model `af.service.order`.

7. **Stock integration**: The `action_reserve_parts` method searches for a `stock.picking.type` with `code='internal'`. Ensure Internal Transfers is set up in Inventory configuration.

8. **Sale Order integration**: `action_create_invoice` uses `sale.advance.payment.inv` wizard — this is the standard Odoo 17 way to invoice from a sale order.

9. **Do NOT skip any file.** Do NOT use placeholder comments. Write complete working code for every method, every view, every template.

10. **After writing all files**, run the Python syntax check command above before attempting to install.
