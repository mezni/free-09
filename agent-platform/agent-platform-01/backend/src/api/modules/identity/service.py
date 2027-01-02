from pwdlib import PasswordHash

from api.modules.identity.repo import UserRepository

password_hash = PasswordHash.recommended()


class IdentityService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def register(self, email: str, password: str):
        existing = await self.repo.get_by_email(email)

        if existing:
            raise ValueError("Email already registered")

        hashed = password_hash.hash(password)

        return await self.repo.create(email, hashed)

    async def authenticate(self, email: str, password: str):
        user = await self.repo.get_by_email(email)

        if not user or not password_hash.verify(password, user.password_hash):
            return None

        if not user.is_active:
            return None

        return user
