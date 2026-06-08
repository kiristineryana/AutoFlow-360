
# AutoFlow 360 - Realistic Demo Data Seed
from datetime import datetime, timedelta

now = datetime.now()

# ── 1. Create additional technicians ──────────────────────────────────────────
tech_data = [
    {'name': 'Ahmed Al Rashid',   'specialization': 'general',      'state': 'available', 'phone': '+971 50 123 4567', 'email': 'ahmed@workshop.ae'},
    {'name': 'Mohammed Al Farsi', 'specialization': 'engine',     'state': 'available', 'phone': '+971 55 234 5678', 'email': 'mohammed@workshop.ae'},
    {'name': 'Ravi Kumar',        'specialization': 'brakes',     'state': 'available', 'phone': '+971 52 345 6789', 'email': 'ravi@workshop.ae'},
    {'name': 'Carlos Mendez',     'specialization': 'electrical', 'state': 'busy',      'phone': '+971 56 456 7890', 'email': 'carlos@workshop.ae'},
    {'name': 'Ibrahim Hassan',    'specialization': 'bodywork',   'state': 'available', 'phone': '+971 50 567 8901', 'email': 'ibrahim@workshop.ae'},
]

techs = {}
for td in tech_data:
    t = env['af.technician'].sudo().search([('name', '=', td['name'])], limit=1)
    if not t:
        t = env['af.technician'].sudo().create(td)
        print('[CREATED] Technician:', td['name'])
    else:
        print('[EXISTS]  Technician:', td['name'])
    techs[td['name']] = t
env.cr.commit()

# ── 2. Create additional products ─────────────────────────────────────────────
product_data = [
    {'name': 'Engine Oil Change',      'type': 'service', 'list_price': 150.0},
    {'name': 'Brake Pad Set',          'type': 'consu',   'list_price': 320.0, 'is_storable': True},
    {'name': 'AC Service & Regas',     'type': 'service', 'list_price': 280.0},
    {'name': 'Tyre Rotation',          'type': 'service', 'list_price': 80.0},
    {'name': 'Full Inspection',        'type': 'service', 'list_price': 120.0},
    {'name': 'Air Filter Replacement', 'type': 'consu',   'list_price': 65.0},
    {'name': 'Battery Replacement',    'type': 'consu',   'list_price': 450.0, 'is_storable': True},
    {'name': 'Wheel Alignment',        'type': 'service', 'list_price': 90.0},
    {'name': 'Transmission Flush',     'type': 'service', 'list_price': 220.0},
    {'name': 'Labour - General',       'type': 'service', 'list_price': 75.0},
]

prods = {}
for pd in product_data:
    p = env['product.template'].sudo().search([('name', '=', pd['name'])], limit=1)
    if not p:
        p = env['product.template'].sudo().create(pd)
        print('[CREATED] Product:', pd['name'])
    else:
        print('[EXISTS]  Product:', pd['name'])
    prods[pd['name']] = p.product_variant_ids[0]
env.cr.commit()

# ── 3. Get stages ─────────────────────────────────────────────────────────────
def stage(name):
    return env['af.service.stage'].sudo().search([('name', '=', name)], limit=1)

# ── 4. Update each service order with realistic data ──────────────────────────
orders = env['af.service.order'].sudo().search([], order='id')

scenarios = [
    {
        'name': orders[0].name if len(orders) > 0 else None,
        'stage': 'Work in Progress',
        'technician': 'Ahmed Al Rashid',
        'priority': '1',
        'drop_type': 'dropoff',
        'mileage_in': 45200,
        'promised_delivery': now + timedelta(hours=5),
        'approval_state': 'approved',
        'inspection_done': True,
        'complaint': 'Engine oil change overdue. Customer reports rough idle and slight oil leak near valve cover.',
        'job_lines': [
            {'product': 'Engine Oil Change', 'qty': 1, 'price': 150.0, 'approved': True, 'type': 'labour'},
            {'product': 'Air Filter Replacement', 'qty': 1, 'price': 65.0, 'approved': True, 'type': 'parts'},
            {'product': 'Labour - General', 'qty': 1.5, 'price': 75.0, 'approved': True, 'type': 'labour'},
        ],
    },
    {
        'name': orders[1].name if len(orders) > 1 else None,
        'stage': 'Awaiting Approval',
        'technician': 'Mohammed Al Farsi',
        'priority': '2',
        'drop_type': 'waiting',
        'mileage_in': 88500,
        'promised_delivery': now + timedelta(hours=2),
        'approval_state': 'sent',
        'inspection_done': True,
        'complaint': 'Transmission slipping between 2nd and 3rd gear. Unusual whining noise at highway speeds.',
        'job_lines': [
            {'product': 'Transmission Flush', 'qty': 1, 'price': 220.0, 'approved': False, 'type': 'labour'},
            {'product': 'Labour - General', 'qty': 3.0, 'price': 75.0, 'approved': False, 'type': 'labour'},
        ],
    },
    {
        'name': orders[2].name if len(orders) > 2 else None,
        'stage': 'Ready for Delivery',
        'technician': 'Ravi Kumar',
        'priority': '0',
        'drop_type': 'dropoff',
        'mileage_in': 32100,
        'promised_delivery': now + timedelta(hours=1),
        'approval_state': 'approved',
        'inspection_done': True,
        'complaint': 'Annual service. Brake squeal on front left. AC not cooling sufficiently.',
        'job_lines': [
            {'product': 'Brake Pad Set', 'qty': 2, 'price': 320.0, 'approved': True, 'type': 'parts'},
            {'product': 'AC Service & Regas', 'qty': 1, 'price': 280.0, 'approved': True, 'type': 'labour'},
            {'product': 'Full Inspection', 'qty': 1, 'price': 120.0, 'approved': True, 'type': 'inspection'},
            {'product': 'Labour - General', 'qty': 2.0, 'price': 75.0, 'approved': True, 'type': 'labour'},
        ],
    },
    {
        'name': orders[3].name if len(orders) > 3 else None,
        'stage': 'Inspection',
        'technician': 'Carlos Mendez',
        'priority': '1',
        'drop_type': 'fleet',
        'mileage_in': 67800,
        'promised_delivery': now + timedelta(days=1),
        'approval_state': 'pending',
        'inspection_done': False,
        'complaint': 'Electrical fault - dashboard warning lights on. Central locking intermittently failing.',
        'job_lines': [
            {'product': 'Full Inspection', 'qty': 1, 'price': 120.0, 'approved': False, 'type': 'inspection'},
            {'product': 'Labour - General', 'qty': 1.0, 'price': 75.0, 'approved': False, 'type': 'labour'},
        ],
    },
    {
        'name': orders[4].name if len(orders) > 4 else None,
        'stage': 'Invoiced',
        'technician': 'Ibrahim Hassan',
        'priority': '0',
        'drop_type': 'dropoff',
        'mileage_in': 21500,
        'promised_delivery': now - timedelta(hours=3),
        'approval_state': 'approved',
        'inspection_done': True,
        'complaint': 'Wheel alignment and tyre rotation. Front tyres showing uneven wear.',
        'job_lines': [
            {'product': 'Wheel Alignment', 'qty': 1, 'price': 90.0, 'approved': True, 'type': 'labour'},
            {'product': 'Tyre Rotation', 'qty': 1, 'price': 80.0, 'approved': True, 'type': 'labour'},
        ],
    },
    {
        'name': orders[5].name if len(orders) > 5 else None,
        'stage': 'Parts Reserved',
        'technician': 'Ahmed Al Rashid',
        'priority': '2',
        'drop_type': 'dropoff',
        'mileage_in': 112000,
        'promised_delivery': now + timedelta(hours=8),
        'approval_state': 'approved',
        'inspection_done': True,
        'complaint': 'Battery dead - jump-started to arrive. Full diagnostic requested. AC compressor noise.',
        'job_lines': [
            {'product': 'Battery Replacement', 'qty': 1, 'price': 450.0, 'approved': True, 'type': 'parts'},
            {'product': 'Full Inspection', 'qty': 1, 'price': 120.0, 'approved': True, 'type': 'inspection'},
            {'product': 'Labour - General', 'qty': 2.0, 'price': 75.0, 'approved': True, 'type': 'labour'},
        ],
    },
]

for s in scenarios:
    if not s['name']:
        continue
    order = env['af.service.order'].sudo().search([('name', '=', s['name'])], limit=1)
    if not order:
        print('[SKIP] Order not found:', s['name'])
        continue

    st = stage(s['stage'])
    tech = techs.get(s['technician'])

    order.sudo().write({
        'stage_id': st.id if st else order.stage_id.id,
        'technician_id': tech.id if tech else False,
        'priority': s['priority'],
        'drop_type': s['drop_type'],
        'mileage_in': s['mileage_in'],
        'promised_delivery': s['promised_delivery'],
        'approval_state': s['approval_state'],
        'inspection_done': s['inspection_done'],
        'complaint': s['complaint'],
    })

    # Clear and recreate job lines
    order.job_line_ids.sudo().unlink()
    for jl in s['job_lines']:
        p = prods.get(jl['product'])
        env['af.job.line'].sudo().create({
            'service_order_id': order.id,
            'product_id': p.id if p else False,
            'name': jl['product'],
            'quantity': jl['qty'],
            'price_unit': jl['price'],
            'approved': jl['approved'],
            'job_type': jl['type'],
            'technician_id': tech.id if tech else False,
        })

    env.cr.commit()
    # Reload to get computed score
    order.invalidate_recordset()
    print('[UPDATED] %s | %s | Tech: %s | Score: %s (%s)' % (
        order.name, s['stage'], s['technician'],
        order.intelligence_score, order.score_label
    ))

print('')
print('=' * 60)
print('  Realistic Demo Data Complete')
print('=' * 60)
for o in env['af.service.order'].sudo().search([], order='id'):
    print('  %s | %-22s | Tech: %-20s | Score: %3s' % (
        o.name, o.stage_id.name, o.technician_id.name or 'Unassigned', o.intelligence_score
    ))
print('=' * 60)
