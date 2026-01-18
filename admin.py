
from ext import app, db
from models import User


ADMIN_EMAIL = "youradmin@gmail.com"

with app.app_context():
    admin = User.query.filter_by(email=ADMIN_EMAIL.strip().lower()).first()

    if not admin:
        print("❌ No user found with that email.")
        print("✅ First sign up on the website with this email, then run again.")
        raise SystemExit(1)

    # make this user admin + full permissions
    admin.is_admin = True
    admin.can_add_artwork = True

    db.session.commit()
    print(f"✅ {admin.email} is now ADMIN.")