from environs import env
env.read_env()

from app import app
from models import prepare_database

prepare_database()
app.run()
