from ext import db
from flask_login import UserMixin
from datetime import datetime


class Artwork(db.Model):
    __tablename__ = "artworks"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200))
    creation_year = db.Column(db.Integer)
    artist = db.Column(db.String(200))
    img = db.Column(db.String(300))  # filename or URL

    medium = db.Column(db.String(120))
    technique = db.Column(db.String(200))
    dimensions = db.Column(db.String(80))
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    tags = db.Column(db.String(400))
    status = db.Column(db.String(30), default="not_for_sale")
    price_usd = db.Column(db.Float)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)

    phone = db.Column(db.String(30), unique=True, nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    country = db.Column(db.String(109), nullable=True)
    birthdate = db.Column(db.Date, nullable=True)

    password_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)


    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    can_add_artwork = db.Column(db.Boolean, default=False, nullable=False)
