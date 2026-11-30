import frappe
from frappe.utils import add_to_date, flt, get_datetime, now_datetime


@frappe.whitelist()
def add_jobcard_time_log(
    job_card: str,
    completed_qty: float,
    employee: str | None = None,
    from_time: str | None = None,
    to_time: str | None = None,
    on_exceed: str = "cap",
    commit: int = 0,
):
    """Thêm 1 dòng Time Log cho Job Card (có hỗ trợ employee) và cập nhật sản lượng."""
    if not job_card or not str(job_card).strip():
        frappe.throw("Thiếu tham số 'job_card'.")

    qty = flt(completed_qty)
    if qty <= 0:
        frappe.throw("'completed_qty' phải lớn hơn 0.")

    if on_exceed not in ("cap", "warn", "block", "allow"):
        frappe.throw("'on_exceed' chỉ hỗ trợ 'cap', 'warn', 'block' hoặc 'allow'.")

    doc = frappe.get_doc("Job Card", job_card)

    target_qty = flt(doc.for_quantity)
    current_qty = flt(doc.total_completed_qty)
    projected_qty = current_qty + qty
    exceeded = target_qty > 0 and projected_qty > target_qty

    final_qty = qty
    if exceeded:
        if on_exceed == "block":
            frappe.throw(
                f"Job Card {doc.name} vượt giới hạn for_quantity ({projected_qty} > {target_qty})."
            )
        elif on_exceed == "cap":
            final_qty = max(0.0, target_qty - current_qty)
            if final_qty <= 0:
                frappe.throw(f"Job Card {doc.name} đã đạt đủ for_quantity ({target_qty}).")
        elif on_exceed == "warn":
            frappe.log_error(
                title="Job Card Time Log Exceeded For Quantity",
                message=f"{doc.name}: projected_qty={projected_qty}, for_quantity={target_qty}",
            )

    # Nếu không truyền employee, thử lấy từ dòng time_logs gần nhất nếu có
    resolved_employee = employee
    if not resolved_employee and doc.get("time_logs"):
        for row in reversed(doc.time_logs):
            if row.get("employee"):
                resolved_employee = row.employee
                break

    end_dt = get_datetime(to_time) if to_time else now_datetime()
    start_dt = get_datetime(from_time) if from_time else add_to_date(end_dt, minutes=-5)
    if start_dt > end_dt:
        frappe.throw("'from_time' không được lớn hơn 'to_time'.")

    time_in_mins = max(0.0, (end_dt - start_dt).total_seconds() / 60.0)

    row_data = {
        "from_time": start_dt,
        "to_time": end_dt,
        "time_in_mins": time_in_mins,
        "completed_qty": final_qty,
    }
    if resolved_employee:
        row_data["employee"] = resolved_employee

    doc.append("time_logs", row_data)

    if hasattr(doc, "set_total_completed_qty"):
        doc.set_total_completed_qty()
    if hasattr(doc, "calculate_time_and_qty"):
        doc.calculate_time_and_qty()

    doc.flags.ignore_permissions = True
    doc.save()

    if int(commit or 0):
        frappe.db.commit()

    return {
        "job_card": doc.name,
        "employee": resolved_employee,
        "added_completed_qty": final_qty,
        "total_completed_qty": flt(doc.total_completed_qty),
        "for_quantity": target_qty,
        "time_logs_count": len(doc.time_logs),
        "exceeded_for_quantity": exceeded,
    }