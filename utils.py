from config import ADMIN_ID


def is_admin(user_id: int):
    print(user_id)
    return user_id in ADMIN_ID
