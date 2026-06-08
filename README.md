# AutoFlow 360 — Smart Automotive Workshop Management System

<p align="center">
  <img src="addons/autoflow_360/static/description/icon.png" alt="AutoFlow 360" width="120"/>
</p>

<p align="center">
  <strong>A complete, production-ready automotive workshop management platform built on Odoo 19</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Odoo-19.0-875A7B?style=flat-square&logo=odoo" alt="Odoo 19"/>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python" alt="Python"/>
  <img src="https://img.shields.io/badge/PostgreSQL-9.2%2B-336791?style=flat-square&logo=postgresql" alt="PostgreSQL"/>
  <img src="https://img.shields.io/badge/License-LGPL--3-blue?style=flat-square" alt="License"/>
  <img src="https://img.shields.io/badge/Version-19.0.2.0.0-green?style=flat-square" alt="Version"/>
</p>

---

## What is AutoFlow 360?

**AutoFlow 360** is a full-stack automotive workshop management system that extends Odoo 19 with a dedicated `autoflow_360` module. It connects CRM, Sales, Inventory, Accounting, Project, HR, and Website into a single unified service workflow — purpose-built for modern vehicle service centers.

Rather than replacing what Odoo already does well, AutoFlow 360 **orchestrates native Odoo modules** and adds the automotive-specific layer: Vehicle Health Cards, Digital Inspections, a Service Intelligence Score, and a Customer Approval Portal.

---

## Key Features

| Feature | Description |
|---|---|
| **Vehicle Health Cards** | Digital vehicle profiles with full service history, VIN, mileage, and warranty tracking |
| **Digital Inspection Checklists** | Category-based inspection (engine, brakes, tyres, fluids, electrical) with photo capture and repair recommendations |
| **Customer Approval Portal** | Send service estimates to customers, receive digital approvals before work begins at `/my/service-orders` |
| **Parts Readiness Engine** | Real-time stock checks, shortage alerts, and supplier order tracking integrated with Odoo Inventory |
| **Technician Management** | Profiles with specializations, live job assignment, performance KPIs, and workload tracking |
| **Service Intelligence Score** | Composite 0–100 score predicting delay risk based on approval, parts, technician, and delivery time factors |
| **Delay Prediction Alerts** | Automatic visual warnings for orders at risk of missing promised delivery |
| **Online Booking Form** | Public-facing booking page at `/autoflow/book` — no login required |
| **Automated Invoicing** | Generate invoices from approved job lines with one click |
| **Customer Feedback** | Structured 1–5 star post-service surveys with comments |
| **Executive Dashboard** | Live overview of all active service orders, delays, and performance KPIs |

---

## System Architecture

AutoFlow 360 integrates natively with these Odoo modules:

```
website      →  Online booking form (/autoflow/book)
crm          →  Customer & vehicle pipeline, lead-to-service conversion
sale         →  Estimates, customer approval portal, signed quotations
stock        →  Parts reservation, shortage alerts, supplier tracking
account      →  Auto-invoicing from approved service orders
project      →  Technician task board & job scheduling
hr           →  Technician profiles extending hr.employee
mail         →  All chatter, notifications, automated emails
portal       →  Customer self-service approval at /my/service-orders
```

---

## Module Structure

```
addons/autoflow_360/
├── __manifest__.py
├── models/
│   ├── af_vehicle.py              # Vehicle Health Card
│   ├── af_service_order.py        # Master service order + Intelligence Score
│   ├── af_inspection.py           # Digital inspection checklist
│   ├── af_technician.py           # Technician management
│   ├── af_job_line.py             # Service job lines with pricing
│   ├── af_parts_request.py        # Parts requests + shortage tracking
│   ├── af_feedback.py             # Customer satisfaction (1-5 stars)
│   ├── crm_lead_inherit.py        # Extends CRM with vehicle fields
│   ├── sale_order_inherit.py      # Links Sale Orders to service orders
│   ├── stock_picking_inherit.py   # Extends Stock for parts reservation
│   └── res_partner_inherit.py     # Customer vehicle history
├── views/
│   ├── af_service_order_views.xml # Kanban, list, form + dashboard
│   ├── af_vehicle_views.xml
│   ├── af_inspection_views.xml
│   ├── af_technician_views.xml
│   ├── af_parts_request_views.xml
│   ├── af_feedback_views.xml
│   ├── af_dashboard_views.xml
│   └── af_menus.xml
├── wizards/
│   ├── af_create_service_from_crm.py      # CRM lead → Service order
│   ├── af_customer_approval_wizard.py     # Send approval to customer
│   ├── af_send_approval_wizard.py         # Approval workflow
│   └── af_parts_shortage_wizard.py        # Handle shortage scenarios
├── controllers/
│   ├── website_booking.py         # /autoflow/book public route
│   └── portal_approval.py         # /my/service-orders customer portal
├── website_templates/
│   ├── booking_page.xml
│   ├── booking_confirm.xml
│   ├── portal_service_list.xml
│   └── portal_service_detail.xml
├── data/
│   ├── af_sequence_data.xml       # Auto-numbering AF/YYYY/NNNNN
│   ├── af_stage_data.xml
│   ├── af_mail_template_data.xml
│   └── af_automated_actions.xml
├── report/
│   └── af_service_order_report.xml  # PDF service order with signature
├── security/
│   ├── af_security.xml            # Role definitions
│   └── ir.model.access.csv        # Access control rules
└── static/
    ├── src/css/autoflow.css
    └── src/js/autoflow_dashboard.js
```

---

## Service Intelligence Score

The centerpiece of AutoFlow 360 is the **Service Intelligence Score** — a 0–100 composite metric calculated in real time for every active service order:

| Factor | Weight | Logic |
|---|---|---|
| Customer Approval | 25 pts | Approved = 25, Sent = 15, Not sent = 0 |
| Parts Readiness | 25 pts | All available = 25, Partial = 10, Shortage = 0 |
| Technician Assigned | 20 pts | Assigned = 20, Unassigned = 0 |
| Time to Delivery | 20 pts | >48h = 20, 24–48h = 10, <24h = 5, Overdue = 0 |
| Priority Level | 10 pts | Urgent = 10, High = 7, Normal = 4, Low = 0 |

Orders scoring below 50 trigger automatic **Delay Prediction Alerts**.

---

## Security Roles

| Role | Permissions |
|---|---|
| Workshop User | View and create service orders, inspections, parts requests |
| Service Advisor | Full access to service orders, approvals, and customer communication |
| Workshop Manager | Full access including configuration, reports, and performance KPIs |

---

## Installation

### Prerequisites

- Python 3.10+
- PostgreSQL 12+
- Odoo 19.0

### Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/autoflow360.git
cd autoflow360

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure your database in odoo.conf
# (copy the sample and update db_host, db_user, db_password)

# 4. Start Odoo with the AutoFlow 360 module
python odoo-bin -c odoo.conf -i autoflow_360

# 5. Open your browser
# http://localhost:8069
```

### Windows Quick Start

```bat
start_odoo.bat
```

### Install the Module Only (existing Odoo instance)

1. Copy the `addons/autoflow_360` folder into your Odoo addons directory
2. Restart Odoo: `python odoo-bin -c odoo.conf -u autoflow_360`
3. Go to **Settings → Apps → Search "AutoFlow 360" → Install**

### Load Demo Data

```bash
# Basic demo data
python seed_autoflow.py

# Realistic full dataset
python seed_realistic.py
```

---

## Configuration

After installation, configure AutoFlow 360 from:

**AutoFlow 360 → Configuration → Settings**

Key settings:
- Default promise time (hours)
- Parts shortage notification recipients
- Customer portal approval enable/disable
- SMS alerts (optional — requires `sms` module)

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Odoo 19.0 ORM |
| Database | PostgreSQL 12+ |
| Frontend | Odoo QWeb, JavaScript (ES6), CSS3 |
| Reporting | Odoo QWeb Reports (PDF) |
| Web Framework | Werkzeug / Odoo HTTP Controller |
| Email | Odoo Mail Thread + SMTP |
| i18n | Odoo translation framework (60+ languages ready) |

---

## Roadmap

- [ ] Mobile app (PWA) for technicians
- [ ] WhatsApp / SMS customer notifications
- [ ] AI-based service duration prediction
- [ ] Multi-branch / franchise support
- [ ] IoT scanner integration for parts barcode scanning
- [ ] Vehicle OBD-II diagnostics integration

---

## Contributing

Contributions are welcome. Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes
4. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for coding standards.

---

## License

This project is licensed under the **LGPL-3 License** — see [LICENSE](LICENSE) for details.

The Odoo framework is copyright Odoo S.A. and is used under its open source license. AutoFlow 360 is an independent community module.

---

## Author

**AutoFlow 360**
Built on [Odoo Community](https://www.odoo.com) — Open Source Business Apps.

---

> AutoFlow 360 — *From booking to invoice, every step connected.*
