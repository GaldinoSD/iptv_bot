import requests, os
from dotenv import load_dotenv
load_dotenv()
MP_TOKEN = os.getenv("MP_ACCESS_TOKEN")
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL")
def create_pix_charge(order_id: int, description: str, amount: float, payer_email: str = None):
    if not MP_TOKEN: raise RuntimeError("MP_ACCESS_TOKEN não configurado")
    if not PUBLIC_BASE_URL: raise RuntimeError("PUBLIC_BASE_URL não configurado")
    url = "https://api.mercadopago.com/v1/payments"
    headers = {"Authorization": f"Bearer {MP_TOKEN}", "Content-Type": "application/json"}
    data = {
      "transaction_amount": float(amount),
      "description": description,
      "payment_method_id": "pix",
      "payer": {"email": payer_email or "comprador@example.com"},
      "external_reference": str(order_id),
      "notification_url": PUBLIC_BASE_URL.rstrip("/") + "/pix/webhook"
    }
    r = requests.post(url, json=data, headers=headers, timeout=30)
    r.raise_for_status(); resp = r.json()
    t = resp.get("point_of_interaction", {}).get("transaction_data", {})
    return {"payment_id": resp.get("id"), "qr_code": t.get("qr_code"),
            "qr_code_base64": t.get("qr_code_base64"), "status": resp.get("status")}
def _mp_get_payment(payment_id: str):
    url = f"https://api.mercadopago.com/v1/payments/{payment_id}"
    headers = {"Authorization": f"Bearer {MP_TOKEN}"}
    r = requests.get(url, headers=headers, timeout=30); r.raise_for_status()
    return r.json()
def parse_webhook(payload: dict):
    pay_id = None
    if payload.get("type") == "payment" or payload.get("topic") == "payment":
        pay_id = payload.get("data", {}).get("id") or payload.get("id")
    elif payload.get("action") in ("payment.created", "payment.updated"):
        pay_id = payload.get("data", {}).get("id")
    if not pay_id: return None
    p = _mp_get_payment(pay_id)
    return {"status": p.get("status"), "external_reference": p.get("external_reference"),
            "payment_id": p.get("id"), "amount": p.get("transaction_amount"),
            "paid_at": p.get("date_approved")}
