# AfJobLine is defined in af_service_order.py (class AfJobLine, _name='af.job.line').
# This file extends it so it can be imported separately per the module layout.
from odoo import models


class AfJobLineExt(models.Model):
    _inherit = 'af.job.line'
