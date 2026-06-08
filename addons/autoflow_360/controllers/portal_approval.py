from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class AutoFlowPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'service_order_count' in counters:
            values['service_order_count'] = request.env['af.service.order'].sudo().search_count([
                ('partner_id', '=', request.env.user.partner_id.id)
            ])
        return values

    @http.route('/my/service-orders', type='http', auth='user', website=True)
    def portal_service_orders(self, **kwargs):
        partner = request.env.user.partner_id
        orders  = request.env['af.service.order'].sudo().search(
            [('partner_id', '=', partner.id)], order='id desc'
        )
        return request.render('autoflow_360.portal_service_list_page', {
            'service_orders': orders,
            'page_name':      'My Service Orders',
        })

    @http.route('/my/service-orders/<int:order_id>', type='http', auth='user', website=True)
    def portal_service_detail(self, order_id, **kwargs):
        order = request.env['af.service.order'].sudo().browse(order_id)
        if order.partner_id != request.env.user.partner_id:
            return request.redirect('/my/service-orders')
        return request.render('autoflow_360.portal_service_detail', {
            'order':     order,
            'page_name': f'Service Order {order.name}',
        })

    @http.route('/my/service-orders/<int:order_id>/approve', type='http',
                auth='user', website=True, methods=['POST'])
    def portal_approve(self, order_id, **kwargs):
        order = request.env['af.service.order'].sudo().browse(order_id)
        if order.partner_id == request.env.user.partner_id:
            approved_ids = [int(x) for x in request.httprequest.form.getlist('job_line_ids')]
            if approved_ids:
                for line in order.job_line_ids:
                    line.approved = line.id in approved_ids
            else:
                order.job_line_ids.write({'approved': True})
            order.action_approve()
        return request.redirect(f'/my/service-orders/{order_id}')

    @http.route('/my/service-orders/<int:order_id>/reject', type='http',
                auth='user', website=True, methods=['POST'])
    def portal_reject(self, order_id, **kwargs):
        order = request.env['af.service.order'].sudo().browse(order_id)
        if order.partner_id == request.env.user.partner_id:
            order.action_reject()
        return request.redirect(f'/my/service-orders/{order_id}')
