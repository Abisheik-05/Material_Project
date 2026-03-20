import sys
import traceback

sys.path.append('d:/Mini_Project')

try:
    from backend.models.user_model import UserRegister
    from backend.services.auth_service import register_user

    user = UserRegister(name='Test3', email='test3@example.com', password='secure123')
    register_user(user)
    print('SUCCESS')
except Exception as e:
    with open('d:/Mini_Project/error_log.txt', 'w') as f:
        traceback.print_exc(file=f)
    print('FAILED')
