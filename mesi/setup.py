import frappe

def set_global_defaults():
    # Đặt giá trị mặc định toàn cục (áp dụng cho mọi user nếu user không có setting riêng)
    frappe.defaults.set_global_default("mes_srv", "http://113.161.161.163")