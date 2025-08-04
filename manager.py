from typing import TypeVar

import psycopg
from flask import request
from sqlalchemy import select, ColumnElement
from sqlalchemy.exc import IntegrityError, NoResultFound, MultipleResultsFound

from errors import HttpError
from models import BaseModel

T = TypeVar('T', bound=BaseModel)


def get_instance(model_cls: type[T], value: any, key: str = 'id') -> T:
    field: ColumnElement = getattr(model_cls, key)
    stmt = select(model_cls).where(field == value)
    try:
        # noinspection PyUnresolvedReferences
        return request.db.scalars(stmt).one()
    except NoResultFound:
        raise HttpError(404, f"{model_cls.__name__.title()} with {key}={value} not found")
    except MultipleResultsFound:
        raise HttpError(404, f"Found multiple {model_cls.__name__.lower()}s with {key}={value}")


def save_instance(instance: T):
    try:
        # noinspection PyUnresolvedReferences
        request.db.add(instance)
        # noinspection PyUnresolvedReferences
        request.db.commit()
    except IntegrityError as e:
        if isinstance(e.orig, psycopg.errors.UniqueViolation):
            raise HttpError(409, f"{instance.__class__.__name__.title()} already exists")

def delete_instance(instance: T):
    # noinspection PyUnresolvedReferences
    request.db.delete(instance)
    # noinspection PyUnresolvedReferences
    request.db.commit()
