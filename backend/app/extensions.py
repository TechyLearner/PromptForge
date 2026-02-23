"""Flask extension instances.

Instantiated here (decoupled from app) to avoid circular imports.
Initialized with the app in the application factory.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from marshmallow import Schema

db = SQLAlchemy()
migrate = Migrate()
cors = CORS()
