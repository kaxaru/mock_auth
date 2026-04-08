from enum import Enum


class Role_config(Enum):
    admin = 0
    register = 1

    @classmethod
    def is_system(cls, name: str) -> bool:
        return name in {r.name for r in cls}
