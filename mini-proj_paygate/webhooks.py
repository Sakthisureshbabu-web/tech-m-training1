# paygate/webhooks.py (legacy)
import hashlib, hmac
def verify(body: bytes, signature: str, secret: str) -> bool:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest() == signature   # timing-unsafe, no replay check
