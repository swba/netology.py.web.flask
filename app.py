from flask import Flask, jsonify, request

from auth import auth
from db import Session
from errors import HttpError
from views import AdvertisementView, register, login

app = Flask(__name__)


@app.errorhandler(HttpError)
def error_handler(error: HttpError):
    response = jsonify({
        'status': 'error',
        'message': error.message
    })
    response.status_code = error.status_code
    return response

@app.before_request
def before_request():
    request.db = Session()

@app.after_request
def after_request(response):
    # noinspection PyUnresolvedReferences
    request.db.close()
    return response


app.add_url_rule('/api/v1/register', view_func=register, methods=['POST'])
app.add_url_rule('/api/v1/login', view_func=login, methods=['POST'])

advertisement_view = AdvertisementView.as_view('advertisement_view')
advertisement_view_auth = auth.login_required(AdvertisementView.as_view('advertisement_view_auth'))

app.add_url_rule(
    '/api/v1/advertisements',
    view_func=advertisement_view_auth,
    methods=['POST']
)
app.add_url_rule(
    '/api/v1/advertisements/<int:advertisement_id>',
    view_func=advertisement_view,
    methods=['GET']
)
app.add_url_rule(
    '/api/v1/advertisements/<int:advertisement_id>',
    view_func=advertisement_view_auth,
    methods=['PATCH', 'DELETE']
)
