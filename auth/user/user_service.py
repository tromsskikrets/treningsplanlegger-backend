from typing import List, Optional
from sqlalchemy.orm import Session as DBSession
from auth.user.user_roles import UserRole
from models import User


class UserService:
    def get_by_id(self, user_id: int, db: DBSession) -> Optional[User]:
        return db.query(User).get(user_id)

    def get_by_idp(self, idp: str, sub: str, db: DBSession) -> Optional[User]:
        return (
            db.query(User)
            .filter(User.idp == idp, User.sub == sub)
            .first()
        )

    def create_from_idp(
        self,
        idp: str,
        sub: str,
        email: str | None,
        user_name: str,
        db: DBSession,
    ) -> User:
        user = User(
            idp=idp,
            sub=sub,
            user_name=user_name,
            email=email,
            # All user will have the user role by default and would need to be elevated if needed
            role=UserRole.USER
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    def update_role(
        self,
        user_id: int,
        new_role: UserRole,
        db: DBSession
    ) -> User:
        """
        Updates a user's role, respecting hierarchy rules.
        """
        target_user = self.get_by_id(user_id, db)
        if not target_user:
            raise ValueError(f"User with id {user_id} not found")

        # Update
        target_user.role = new_role
        db.commit()
        db.refresh(target_user)
        return target_user
    
    def delete_user(self, user_id: int, db: DBSession) -> User:
        """
        Pure DB operation: deletes a user by ID.
        Returns the deleted user.
        Does NOT enforce any policy (self-deletion, permissions, etc.)
        """
        user = db.query(User).get(user_id)
        if not user:
            raise ValueError(f"User with id {user_id} not found")

        db.delete(user)
        db.commit()
        return user
    
    def get_all_users(self, db: DBSession) -> List[User]:
        """
        Pure DB operation: fetches all registered users.
        Returns a list of all users

        Does NOT enforce any policy (ex. Read permissions)
        """
        return db.query(User).all()