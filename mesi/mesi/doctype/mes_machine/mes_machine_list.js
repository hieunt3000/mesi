frappe.listview_settings["Mes Machine"] = {
    // onload(listview) {
        // listview.page.add_inner_button(__("Test Connection"), function () {
            // frappe.call({
                // method: "mesi.api.setting.test_connect",
                // freeze: true,
                // freeze_message: __("Đang kiểm tra kết nối MES..."),
                // callback(r) {
                    // const res = r.message;
                    // frappe.msgprint({
                        // title: res && res.ok ? __("Thành công") : __("Kết nối thất bại"),
                        // indicator: res && res.ok ? "green" : "red",
                        // message: `<pre>${frappe.utils.escape_html(JSON.stringify(res || r, null, 2))}</pre>`
                    // });
                    // listview.refresh();
                // }
            // });
        // });
    // }
    onload: function(listview) {
        listview.page.add_inner_button("Sync Data", function() {
            //UpdateAge(listview);
            frappe.call({
                // method: "mesi.api.connect.syn_workinfo",
                // args: {
                    // id: 1
                // },
                method: "mesi.api.machine.sync_all_machines_workinfo",
                freeze: true,
                freeze_message: __("Đang đồng bộ thông tin máy {0}...", [1]),
                callback(r) {
                    if (r.exc) {
                        return;
                    }

                    const result = r.message;
                    frappe.msgprint({
                        title: __("Đồng bộ thành công"),
                        indicator: "green",
                        message: `<pre>${frappe.utils.escape_html(JSON.stringify(result, null, 2))}</pre>`
                    });

                    if (typeof onSuccess === "function") {
                        onSuccess(result);
                    }
                },
                error(err) {
                    frappe.msgprint({
                        title: __("Lỗi đồng bộ"),
                        indicator: "red",
                        message: __("Không thể đồng bộ dữ liệu từ MES. Kiểm tra Error Log hoặc console.")
                    });
                    console.error("syn_workinfo error:", err);
                }
            });
        });
    },
};