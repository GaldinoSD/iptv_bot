from fastapi import FastAPI, Request
from db.session import SessionLocal
from db.models import Order, IPTVAccount
from .payments import parse_webhook
from .iptv import create_iptv_account
from sqlalchemy import select
import datetime, secrets
app = FastAPI()
@app.get("/health")
def health(): return {"ok": True}
@app.get("/order/{order_id}")
def order_status(order_id: int):
    db = SessionLocal()
    try:
        o = db.get(Order, order_id)
        if not o: return {"error": "not_found"}
        return {"id": o.id, "status": o.status, "paid_at": o.paid_at, "expires_at": o.expires_at}
    finally: db.close()
@app.post("/pix/webhook")
async def pix_webhook(req: Request):
    payload = await req.json()
    parsed = parse_webhook(payload)
    if not parsed or parsed["status"] != "approved": return {"ok": True}
    ext_ref = parsed["external_reference"]
    db = SessionLocal()
    try:
        order = db.execute(select(Order).where(Order.id == int(ext_ref))).scalar_one_or_none()
        if not order or order.status == "paid": return {"ok": True}
        order.status = "paid"; order.paid_at = datetime.datetime.utcnow()
        # cria iptv
        plan = order.plan
        username = f"user{order.user_id}_{order.id}"; password = secrets.token_hex(4)
        created = create_iptv_account(username, password, plan.duration_days)
        acct = IPTVAccount(user_id=order.user_id, username=username, password=password,
                           m3u_url=created["m3u_url"], portal_url=created["portal_url"],
                           expires_at=created["expires_at"], status="active")
        order.expires_at = created["expires_at"]
        db.add(acct); db.commit()
    finally: db.close()
    return {"ok": True}
