import frappe
from frappe.utils import now
from frappe.utils import flt

from mesi.api.connect import syn_workinfo


@frappe.whitelist()
def sync_machine_workinfo(docname=None, equipment_id=None):
    doc = None
    if docname:
        doc = frappe.get_doc("Mes Machine", docname)
        target_id = equipment_id or doc.get("equipment_id")
    else:
        target_id = equipment_id

    if not target_id:
        frappe.throw("Thiếu equipment_id để gọi syn_workinfo.")

    raw_result = syn_workinfo(id=target_id)
    content = raw_result.get("content") if isinstance(raw_result, dict) else None
    if not isinstance(content, dict):
        frappe.throw(f"Dữ liệu 'content' không hợp lệ cho máy {target_id}.")

    if not doc:
        docname_found = frappe.db.get_value("Mes Machine", {"equipment_id": target_id}, "name")
        if not docname_found:
            frappe.throw(f"Không tìm thấy bản ghi mes_machine có equipment_id = {target_id}.")
        doc = frappe.get_doc("Mes Machine", docname_found)

    # Sửa tên field bên trái cho khớp chính xác với fieldname trên DocType mes_machine
    update_payload = {
        "equipment_name": content.get("equipName"),
        "current_part": content.get("currentWorkpiecesNumber"),
        "target_number": content.get("targetNumber"),
        "program": content.get("program"),
        "last_update": now()
    }

    doc.db_set(update_payload, update_modified=True)
    frappe.db.commit()

    return {
        "ok": True,
        "docname": doc.name,
        "equipment_id": target_id,
        "updated": update_payload,
    }


@frappe.whitelist()
def sync_all_machines_workinfo():
    machines = frappe.get_all(
        "Mes Machine",
        fields=["name", "equipment_id"],
        order_by="name asc",
    )

    if not machines:
        frappe.throw("Không tìm thấy bản ghi mes_machine nào để đồng bộ.")

    succeeded = []
    failed = []

    for m in machines:
        mid = m.get("equipment_id")
        docname = m.get("name")
        try:
            res = sync_machine_workinfo(docname=docname, equipment_id=mid)
            succeeded.append({
                "name": docname,
                "equipment_id": mid,
                "updated": res.get("updated"),
            })
        except Exception as e:
            frappe.db.rollback()
            failed.append({
                "name": docname,
                "equipment_id": mid,
                "error": str(e),
            })

    return {
        "total": len(machines),
        "success_count": len(succeeded),
        "failed_count": len(failed),
        "succeeded": succeeded,
        "failed": failed,
    }
    


# @frappe.whitelist()
# def update_jobcard_qty(
    # workstation: str,
    # added_qty: float,
    # mode: str = "increment",
    # docstatus_list: list | None = None,
    # on_exceed: str = "cap",
# ):
    # if not workstation or not str(workstation).strip():
        # frappe.throw("Thiếu tham số 'workstation'.")

    # qty = flt(added_qty)
    # if qty < 0:
        # frappe.throw("'added_qty' không được nhỏ hơn 0.")

    # if mode not in ("increment", "set"):
        # frappe.throw("'mode' chỉ hỗ trợ 'increment' hoặc 'set'.")

    # if on_exceed not in ("cap", "warn", "block"):
        # frappe.throw("'on_exceed' chỉ hỗ trợ 'cap', 'warn' hoặc 'block'.")

    # allowed_docstatus = docstatus_list if docstatus_list is not None else [0, 1]

    # job_cards = frappe.get_all(
        # "Job Card",
        # filters={
            # "workstation": workstation,
            # "status": "Work In Progress",
            # "docstatus": ["in", allowed_docstatus],
        # },
        # fields=["name", "total_completed_qty", "for_quantity"],
        # ignore_permissions=True,
    # )

    # updated = []
    # for jc in job_cards:
        # current_qty = flt(jc.total_completed_qty)
        # target_qty = flt(jc.for_quantity)
        # raw_new_qty = current_qty + qty if mode == "increment" else qty

        # exceeded = target_qty > 0 and raw_new_qty > target_qty
        # new_qty = raw_new_qty

        # if exceeded:
            # if on_exceed == "block":
                # frappe.throw(
                    # f"Job Card {jc.name} vượt giới hạn for_quantity ({raw_new_qty} > {target_qty})."
                # )
            # elif on_exceed == "cap":
                # new_qty = target_qty
            # elif on_exceed == "warn":
                # frappe.log_error(
                    # title="Job Card Exceeded For Quantity",
                    # message=f"{jc.name}: raw_new_qty={raw_new_qty}, for_quantity={target_qty}",
                # )

        # frappe.db.set_value("Job Card", jc.name, "total_completed_qty", new_qty, update_modified=True)
        # updated.append({
            # "name": jc.name,
            # "for_quantity": target_qty,
            # "previous_qty": current_qty,
            # "total_completed_qty": new_qty,
            # "exceeded_for_quantity": exceeded,
        # })

    # return {
        # "workstation": workstation,
        # "status": "Work In Progress",
        # "updated_count": len(updated),
        # "updated_job_cards": updated,
    # }