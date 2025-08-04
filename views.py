import time

import jwt
from flask import jsonify, request
from flask.views import MethodView
from werkzeug.security import generate_password_hash, check_password_hash

import config
from auth import auth
from errors import HttpError
from manager import get_instance, save_instance, delete_instance
from models import Advertisement, User
from validation import (
    validate_data,
    AdvertisementValidator,
    AdvertisementUpdateValidator,
    UserValidator,
    UserLoginValidator
)


def register():
    data = validate_data(request.json, UserValidator)
    data['password'] = generate_password_hash(data['password'], salt_length=8)
    user = User(**data)
    save_instance(user)
    return jsonify({'id': user.id})

def login():
    data = validate_data(request.json, UserLoginValidator)
    user: User | None = None
    # Try to find user first by username and then by email.
    if 'username' in data:
        user = get_instance(User, data['username'], 'username')
    elif 'email' in data:
        user = get_instance(User, data['email'], 'email')
    if not check_password_hash(str(user.password), data['password']):
        raise HttpError(401, "Invalid password")
    # Generate and return JWT.
    token = jwt.encode(
        {
            'uid': user.id,
            'exp': int(time.time()) + config.TOKEN_TTL
        },
        key=config.SECRET_KEY,
        algorithm='HS256'
    )
    return jsonify({'token': token})


class AdvertisementView(MethodView):

    # noinspection PyMethodMayBeStatic
    def get(self, advertisement_id: int):
        ad = get_instance(Advertisement, advertisement_id)
        return jsonify(ad.dict())

    # noinspection PyMethodMayBeStatic
    def post(self):
        data = validate_data(request.json, AdvertisementValidator)
        ad = Advertisement(**data, owner=auth.current_user())
        save_instance(ad)
        return jsonify(ad.dict())

    def patch(self, advertisement_id: int):
        data = validate_data(request.json, AdvertisementUpdateValidator)
        ad = get_instance(Advertisement, advertisement_id)

        # Check if the current user is the advertisement's owner.
        self.check_advertisement_owner(ad)

        # Update advertisement.
        for k, v in data.items():
            setattr(ad, k, v)
        save_instance(ad)

        return jsonify(ad.dict())

    def delete(self, advertisement_id: int):
        ad = get_instance(Advertisement, advertisement_id)

        # Check if the current user is the advertisement's owner.
        self.check_advertisement_owner(ad)

        delete_instance(ad)
        return jsonify({'message': "Advertisement deleted successfully"})

    @staticmethod
    def check_advertisement_owner(advertisement: Advertisement):
        if advertisement.owner != auth.current_user():
            raise HttpError(403, "Only advertisement owner can edit or delete it")
