# Copyright (c) 2026, ztek and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MesSetting(Document):
    def onload(self):
        #frappe.msgprint(frappe.defaults.get_global_default("mes_srv"))
        # 1. Trường chữ (Data, Select, Link...): trống nếu None hoặc ""
        if not self.mes_url:
            self.mes_url = frappe.defaults.get_global_default("mes_srv")
#	pass
