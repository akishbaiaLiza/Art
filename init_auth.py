from ext import app, db
from models import Artwork, User

with app.app_context():
    db.create_all()
    print(" Tables created in database.db and auth.db")