import frappe
import requests

@frappe.whitelist()
def get_token():
   
    settings = frappe.get_single("Mes Setting")
    # return "Test"
    payload = {
        "account": settings.account,
        "password": settings.get_password("password")
    }
    
    response = requests.post(
        f"{settings.mes_url}/privatecloudcore/API/V1/Customer/Auth/Login",
        json=payload,
        headers={
            "Content-Type": "application/json"
        },
        timeout=settings.timeout
    )

    response.raise_for_status()

    result = response.json()

    if result.get("code") != 0:
        frappe.throw(result.get("message", "Get token failed"))

    content = result.get("content", {})

    settings.access_token = content.get("accessToken")
    settings.refresh_token = content.get("refreshToken")
    settings.last_connect = frappe.utils.now()

    settings.save(ignore_permissions=True)

    frappe.db.commit()

    return {
        "success": True,
        "message": result.get("message"),
        "access_token": content.get("accessToken")
    }
@frappe.whitelist()
def test_connect():
    try:        
        settings = frappe.get_single("MES Setting")
        base_url = (settings.mes_url or "").strip().rstrip("/")

        if not base_url:
            return {
                "ok": False,
                "error": "Chưa cấu hình MES URL trong MES Setting."
            }

        token = settings.get_password("access_token") or ""
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        url = f"{base_url}/health"
        r = requests.get(url, headers=headers, timeout=10)

        return {
            "ok": r.ok,
            "status_code": r.status_code,
            "url": url,
            "body": r.text
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "MES Test Connection Error")
        return {
            "ok": False,
            "error": str(e)
        }