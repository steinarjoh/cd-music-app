from flask import Flask
from .db import db, migrate
from .routes import register_routes
import os
from dotenv import load_dotenv


load_dotenv() # loads .env


def create_app():
app = Flask(__name__)


host = os.getenv('DATABASE_HOST', '127.0.0.1')
port = os.getenv('DATABASE_PORT', '3306')
user = os.getenv('DATABASE_USER', 'cduser')
password = os.getenv('DATABASE_PASSWORD', 'cdpass')
database = os.getenv('DATABASE_NAME', 'cd_music')


app.config['SQLALCHEMY_DATABASE_URI'] = (
f'mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db.init_app(app)
migrate.init_app(app, db)


register_routes(app)


return app