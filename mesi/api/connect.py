from urllib.parse import quote
import frappe
import requests
#c mesint.mes_intergration.api.log import write_log


@frappe.whitelist()
def syn_workinfo(id=None):
    if not id:
        frappe.throw("Thiếu tham số equipId (id).")

    settings = frappe.get_single("Mes Setting")
    base_url = (settings.mes_url or "").strip().rstrip("/")
    if not base_url:
        frappe.throw("Chưa cấu hình MES URL trong MES Setting.")

    url = (
        f"{base_url}/api/V1/Internal/FrontEnd/WorkshopScreen/Rank/"
        f"MachineWorkInfoApp?equipId={quote(str(id).strip())}"
    )

    headers = {
        "Accept": "application/json",
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=60,
        )
        response.raise_for_status()

        if not response.text or not response.text.strip():
            frappe.throw(f"MES trả về nội dung rỗng (HTTP {response.status_code}).")

        try:
            result = response.json()
        except ValueError:
            frappe.throw(
                f"Phản hồi từ MES không phải JSON hợp lệ: {response.text[:300]}"
            )

        if not isinstance(result, dict):
            return {"data": result}

        if result.get("code") not in (0, "0", None):
            frappe.throw(result.get("message") or f"MES báo lỗi code={result.get('code')}")

        return result

    except requests.exceptions.RequestException as e:
        frappe.log_error(frappe.get_traceback(), "MES syn_workinfo Request Error")
        frappe.throw(f"Lỗi kết nối tới máy chủ MES: {e}")