// Copyright (c) 2026, ztek and contributors
// For license information, please see license.txt

frappe.ui.form.on("Mes Setting", {
	refresh(frm) {
        //let mes_srv = frappe.defaults.get_default("mes_srv");
        //frappe.msgprint("Form đã được mở:"+mes_srv);
	},
    connection(frm) {

        frappe.call({
            method: "mesi.api.setting.get_token",
            freeze: true,
            freeze_message: __("Getting token..."),

            callback: function(r) {

                if (r.message?.success) {

                    frappe.show_alert({
                        message: __("Token updated successfully"),
                        indicator: "green"
                    });

                    frm.reload_doc();
                }
            }
        });

    },
    test_connect(frm) {
        // frappe.msgprint(
            // msg="Test thành công!",
            // title="MES Intergration",
            // indicator="green"
        // )
        frappe.call({
            method: "mesi.api.setting.test_connect",
            callback: function(r) {
                console.log("Response:", r);

                frappe.msgprint({
                    title: "MES Connection",
                    message: JSON.stringify(r.message, null, 2),
                    indicator: r.message?.ok ? "green" : "red"
                });
            },
            error: function(r) {
                console.error("API Error:", r);
                frappe.msgprint("Lỗi khi gọi test_connection");
            }
        });
    }

});
