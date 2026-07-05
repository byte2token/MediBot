from passlib.context import CryptContext

_pwd = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

# Demo credentials — swap for a DB-backed store in production
_USERS = {
    "doctor":    {"password": _pwd.hash("doctor123"),  "role": "doctor"},
    "nurse":     {"password": _pwd.hash("nurse123"),   "role": "nurse"},
    "billing":   {"password": _pwd.hash("billing123"), "role": "billing_executive"},
    "technician":{"password": _pwd.hash("tech123"),    "role": "technician"},
    "admin":     {"password": _pwd.hash("admin123"),   "role": "admin"},
}


def verify_user(username, password):
    user = _USERS.get(username)
    if not user or not _pwd.verify(password, user["password"]):
        return None
    return {"username": username, "role": user["role"]}
