import bcrypt
from datetime import datetime, timezone
from sqlalchemy import insert, select
from app.repository.models import UserModel, AccountModel
from app.repository.database import Database


async def init_test_data(db: Database):
    """
    Создаёт тестовых пользователей и счёт, если их ещё нет.
    Вызывается при старте приложения.
    """
    async with db.session() as session:
        async with session.begin():
            result = await session.execute(
                select(UserModel).where(
                    UserModel.email.in_(["user@example.com", "admin@example.com"])
                )
            )
            existing_users = result.scalars().all()

            if not existing_users:
                user_password_hash = bcrypt.hashpw("user123".encode(), bcrypt.gensalt()).decode()
                admin_password_hash = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()

                users_data = [
                    {
                        "id": 1,
                        "email": "user@example.com",
                        "password_hash": user_password_hash,
                        "full_name": "Test User",
                        "is_admin": False,
                        "created_at": datetime.now(timezone.utc)
                    },
                    {
                        "id": 2,
                        "email": "admin@example.com",
                        "password_hash": admin_password_hash,
                        "full_name": "Test Admin",
                        "is_admin": True,
                        "created_at": datetime.now(timezone.utc)
                    }
                ]
                await session.execute(insert(UserModel), users_data)

                accounts_data = [
                    {
                        "id": 1,
                        "user_id": 1,
                        "balance": 100.00
                    }
                ]
                await session.execute(insert(AccountModel), accounts_data)

                print("Test data inserted: user, admin, account")
            else:
                print("Test data already exists, skipping")