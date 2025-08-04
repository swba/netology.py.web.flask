import jwt
from flask_httpauth import HTTPTokenAuth

import config
from manager import get_instance
from models import User

auth = HTTPTokenAuth('Bearer')


@auth.verify_token
def verify_token(token) -> User | None:
    try:
        data = jwt.decode(token, key=config.SECRET_KEY, algorithms=['HS256'])
        if 'uid' in data:
            return get_instance(User, data['uid'])
    except jwt.PyJWTError:
        pass
