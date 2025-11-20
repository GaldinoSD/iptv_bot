import os, datetime
IPTV_BASE = os.getenv("IPTV_BASE", "https://exemplo-iptv.local")
IPTV_KEY  = os.getenv("IPTV_KEY", "CHAVE_DE_EXEMPLO")
def create_iptv_account(username: str, password: str, days: int):
    expires_at = datetime.datetime.utcnow() + datetime.timedelta(days=days)
    m3u_url = f"{IPTV_BASE}/playlist/{username}.m3u?pwd={password}"
    portal_url = f"{IPTV_BASE}/portal"
    return {"m3u_url": m3u_url, "portal_url": portal_url, "expires_at": expires_at}
def suspend_iptv_account(username: str): return True
