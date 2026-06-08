from odoo import http
from odoo.http import request


class AutoFlowBooking(http.Controller):

    @http.route('/autoflow/book', type='http', auth='public', website=True)
    def booking_page(self, **kwargs):
        services = request.env['product.product'].sudo().search([
            ('type', '=', 'service'),
            ('sale_ok', '=', True),
        ])
        return request.render('autoflow_360.booking_page', {
            'services':  services,
            'page_name': 'Book a Service',
        })

    @http.route('/autoflow/book/submit', type='http', auth='public',
                website=True, methods=['POST'], csrf=True)
    def booking_submit(self, **post):
        env = request.env

        partner = env['res.partner'].sudo().search(
            [('email', '=', post.get('email'))], limit=1
        )
        if not partner:
            partner = env['res.partner'].sudo().create({
                'name':  post.get('name'),
                'email': post.get('email'),
                'phone': post.get('phone'),
            })

        vehicle = env['af.vehicle'].sudo().search(
            [('license_plate', '=', post.get('license_plate'))], limit=1
        )
        if not vehicle:
            vehicle = env['af.vehicle'].sudo().create({
                'license_plate': post.get('license_plate'),
                'make':          post.get('make', 'Unknown'),
                'model':         post.get('model', 'Unknown'),
                'partner_id':    partner.id,
            })

        lead = env['crm.lead'].sudo().create({
            'name':           f"Service Booking – {vehicle.name}",
            'partner_id':     partner.id,
            'vehicle_id':     vehicle.id,
            'vehicle_plate':  post.get('license_plate'),
            'complaint_text': post.get('complaint'),
            'description':    post.get('complaint'),
            'type':           'opportunity',
        })

        service_order = env['af.service.order'].sudo().create({
            'partner_id':  partner.id,
            'vehicle_id':  vehicle.id,
            'complaint':   post.get('complaint') or 'General Service',
            'crm_lead_id': lead.id,
            'drop_type':   post.get('drop_type', 'dropoff'),
        })
        lead.sudo().write({'service_order_id': service_order.id})

        template = env['mail.template'].sudo().search(
            [('name', 'ilike', 'AutoFlow Booking Confirmation')], limit=1
        )
        if template:
            template.send_mail(service_order.id, force_send=True)

        return request.render('autoflow_360.booking_confirm', {
            'service_order': service_order,
            'partner':       partner,
            'page_name':     'Booking Confirmed',
        })
