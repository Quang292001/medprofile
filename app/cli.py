"""python -m app.cli create-user <username> <role>   (password read from prompt/env)"""
import getpass
import os
import sys

from sqlalchemy import select

from .db import Base, SessionLocal, engine
from .models import User
from .security import ROLES, hash_password


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[0] != "create-user" or argv[2] not in ROLES:
        print(f"usage: python -m app.cli create-user <username> <{'|'.join(ROLES)}>")
        return 2
    Base.metadata.create_all(engine)
    password = os.environ.get("NEW_USER_PASSWORD") or getpass.getpass("Password: ")
    if len(password) < 10:
        print("Password must be at least 10 characters")
        return 1
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.username == argv[1])):
            print("User already exists")
            return 1
        db.add(User(username=argv[1], password_hash=hash_password(password), role=argv[2]))
        db.commit()
    print(f"Created {argv[2]} '{argv[1]}'")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
