import pytest


@pytest.fixture(scope='session', autouse=True)
def init_database():
    from models import prepare_database
    prepare_database(True)
