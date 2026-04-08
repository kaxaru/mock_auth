from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()

def create_hash(data: str) -> str:
    return ph.hash(data)


def verify_hash(data: str, hashed: str) -> bool:
    try:
        return ph.verify(hashed, data)
    except VerifyMismatchError:
        return False
