import asyncio
import sys
import uuid
from pathlib import Path

# Ensure backend root is on PYTHONPATH when run as `python scripts/seed_data.py`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select

from app.core.database import async_session_factory
from app.core.security import hash_password
from app.models.user import Role, User
from app.models.user_data import UserSettings


async def seed():
    async with async_session_factory() as session:
        for role_name, desc in [
            ("admin", "Administrator with full access"),
            ("user", "Standard user"),
            ("viewer", "Read-only access"),
        ]:
            existing = await session.execute(select(Role).where(Role.name == role_name))
            if not existing.scalar_one_or_none():
                session.add(Role(id=uuid.uuid4(), name=role_name, description=desc))

        await session.flush()

        admin_role = (
            await session.execute(select(Role).where(Role.name == "admin"))
        ).scalar_one()
        user_role = (
            await session.execute(select(Role).where(Role.name == "user"))
        ).scalar_one()

        admin_email = "admin@neuradesk.app"
        existing_admin = await session.execute(select(User).where(User.email == admin_email))
        if not existing_admin.scalar_one_or_none():
            admin = User(
                email=admin_email,
                password_hash=hash_password("Admin123!"),
                full_name="NeuraDesk Admin",
                role_id=admin_role.id,
                is_verified=True,
            )
            session.add(admin)
            await session.flush()
            session.add(UserSettings(user_id=admin.id))

        demo_email = "demo@neuradesk.app"
        existing_demo = await session.execute(select(User).where(User.email == demo_email))
        if not existing_demo.scalar_one_or_none():
            demo = User(
                email=demo_email,
                password_hash=hash_password("Demo123!"),
                full_name="Demo User",
                role_id=user_role.id,
                is_verified=True,
            )
            session.add(demo)
            await session.flush()
            session.add(UserSettings(user_id=demo.id))

        await session.commit()
        print("Seed data created successfully")
        print("  Admin: admin@neuradesk.app / Admin123!")
        print("  Demo:  demo@neuradesk.app / Demo123!")


if __name__ == "__main__":
    asyncio.run(seed())
