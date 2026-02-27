
from auth.user.user_service import UserService


#Singleton refrence
userService = UserService()

def get_user_service():
    return userService