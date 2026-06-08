
# AutoFlow 360 - Seed Demo Data (Odoo 19)

# 1. Confirm AF/ sequence
seq = env['ir.sequence'].search([('code', '=', 'af.service.order')], limit=1)
if seq:
    print("[OK] Sequence: %s | prefix=%s | next=%s" % (seq.name, seq.prefix, seq.number_next_actual))
else:
    seq = env['ir.sequence'].create({
        'name': 'AutoFlow Service Order',
        'code': 'af.service.order',
        'prefix': 'AF/',
        'padding': 5,
        'number_next': 1,
    })
    print("[CREATED] Sequence: %s" % seq.name)
env.cr.commit()

# 2a. Engine Oil Change - Service product
oil_tmpl = env['product.template'].search([('name', '=', 'Engine Oil Change')], limit=1)
if not oil_tmpl:
    oil_tmpl = env['product.template'].create({
        'name': 'Engine Oil Change',
        'type': 'service',
        'list_price': 150.0,
        'sale_ok': True,
        'purchase_ok': False,
    })
    print("[CREATED] Engine Oil Change (Service) @ 150 AED")
else:
    print("[EXISTS]  Engine Oil Change")
env.cr.commit()

# 2b. Brake Pad Set - Storable product
# Odoo 19: type='consu' (Goods) + is_storable=True = storable/inventory-tracked
brake_tmpl = env['product.template'].search([('name', '=', 'Brake Pad Set')], limit=1)
if not brake_tmpl:
    brake_tmpl = env['product.template'].create({
        'name': 'Brake Pad Set',
        'type': 'consu',
        'is_storable': True,
        'list_price': 320.0,
        'sale_ok': True,
        'purchase_ok': True,
    })
    print("[CREATED] Brake Pad Set (Storable/Goods) @ 320 AED")
else:
    if not brake_tmpl.is_storable:
        brake_tmpl.sudo().write({'is_storable': True})
        print("[FIXED]   Brake Pad Set → is_storable=True (inventory tracking enabled)")
    else:
        print("[EXISTS]  Brake Pad Set (already storable)")
env.cr.commit()

# 2c. Set stock qty = 5 for Brake Pad Set
brake_product = brake_tmpl.product_variant_ids[0]
location = env['stock.location'].search(
    [('usage', '=', 'internal'), ('complete_name', 'ilike', 'WH/Stock')], limit=1
)
if not location:
    location = env['stock.location'].search([('usage', '=', 'internal')], limit=1)

if location and brake_product:
    existing_quant = env['stock.quant'].search([
        ('product_id', '=', brake_product.id),
        ('location_id', '=', location.id),
    ], limit=1)
    if existing_quant:
        existing_quant.sudo().write({'quantity': 5.0})
        print("[STOCK]   Brake Pad Set updated to 5 units @ %s" % location.complete_name)
    else:
        env['stock.quant'].sudo().create({
            'product_id': brake_product.id,
            'location_id': location.id,
            'quantity': 5.0,
        })
        print("[STOCK]   Brake Pad Set set to 5 units @ %s" % location.complete_name)
    env.cr.commit()

# 3. Create Technician
tech = env['af.technician'].search([('name', '=', 'Ahmed Al Rashid')], limit=1)
if not tech:
    tech = env['af.technician'].create({
        'name': 'Ahmed Al Rashid',
        'specialization': 'general',
        'state': 'available',
        'phone': '+971 50 123 4567',
        'email': 'ahmed@workshop.ae',
    })
    print("[CREATED] Technician: Ahmed Al Rashid (General / Available)")
else:
    print("[EXISTS]  Technician: Ahmed Al Rashid")
env.cr.commit()

# 4. Summary
next_seq = seq.number_next_actual
print("")
print("=" * 55)
print("  AutoFlow 360 - Seed Complete")
print("=" * 55)
print("  Sequence : AF/%05d (next order number)" % next_seq)
print("  Products : Engine Oil Change (150 AED), Brake Pad Set (320 AED)")
print("  Stock    : Brake Pad Set = 5 units in %s" % (location.complete_name if location else "N/A"))
print("  Tech     : Ahmed Al Rashid (General, Available)")
print("=" * 55)
