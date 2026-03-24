import sys
import traceback

sys.path.append('d:/Mini_Project')

try:
    from backend.models.user_model import UserLogin
    from backend.services.auth_service import authenticate_user

    user = UserLogin(email='test3@example.com', password='secure123')
    result = authenticate_user(user)
    print(f'SUCCESS: {result}')
except Exception as e:
    with open('d:/Mini_Project/error_log.txt', 'w') as f:
        traceback.print_exc(file=f)
    print('FAILED')
