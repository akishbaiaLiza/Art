from flask import render_template, redirect, url_for, flash, request, abort
from forms import RegisterForm, LoginForm, ArtworkForm, DeleteAccountForm, AdminPermissionForm
from models import Artwork, User
from os import path
import os

from ext import app, db, login_manager
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from uuid import uuid4
from flask_login import login_user, logout_user, login_required, current_user

from flask_wtf import FlaskForm


class CSRFOnlyForm(FlaskForm):
    """CSRF token only (for simple POST actions like delete)."""
    pass


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def require_artwork_permission():
    return current_user.is_authenticated and (current_user.is_admin or current_user.can_add_artwork)


@app.route("/")
def home():
    artworks = Artwork.query.order_by(Artwork.id.desc()).all()
    csrf_form = CSRFOnlyForm()
    return render_template("index.html", artworks=artworks, csrf_form=csrf_form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    form = LoginForm()
    if form.validate_on_submit():
        identifier = form.email_or_username.data.strip()
        user = User.query.filter((User.email == identifier.lower()) | (User.username == identifier)).first()

        if not user or not check_password_hash(user.password_hash, form.password.data):
            flash("Invalid login details. Please try again.", "danger")
            return render_template("login.html", form=form)

        if not user.is_active:
            flash("This account is disabled.", "warning")
            return render_template("login.html", form=form)

        login_user(user, remember=form.remember.data)
        flash("Welcome back!", "success")

        next_url = request.args.get("next")
        return redirect(next_url or url_for("home"))

    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You logged out.", "info")
    return redirect(url_for("home"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            email=form.email.data.strip().lower(),
            username=form.username.data.strip(),
            phone=form.phone.data.strip() if form.phone.data else None,
            gender=form.gender.data if form.gender.data else None,
            country=form.country.data if form.country.data else None,
            birthdate=form.birthdate.data if form.birthdate.data else None,
            password_hash=generate_password_hash(form.password.data),

            is_admin=False,
            can_add_artwork=False,
        )
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash("Account created successfully! An admin must approve artwork uploads.", "info")
        return redirect(url_for("home"))

    return render_template("register.html", form=form)


@app.route("/account")
@login_required
def account():
    delete_form = DeleteAccountForm()
    return render_template("account.html", delete_form=delete_form)


@app.route("/account/delete", methods=["POST"])
@login_required
def account_delete():
    form = DeleteAccountForm()
    if not form.validate_on_submit():
        flash("Please confirm deletion to continue.", "warning")
        return redirect(url_for("account"))

    user_id = current_user.id
    logout_user()

    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
        db.session.commit()

    flash("Your account has been deleted.", "info")
    return redirect(url_for("home"))


@app.route("/admin", methods=["GET"])
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        abort(403)

    users = User.query.order_by(User.created_at.desc()).all()
    perm_form = AdminPermissionForm()
    return render_template("admin_dashboard.html", users=users, perm_form=perm_form)


@app.route("/admin/permissions", methods=["POST"])
@login_required
def admin_update_permission():
    if not current_user.is_admin:
        abort(403)

    form = AdminPermissionForm()
    if not form.validate_on_submit():
        flash(f"Invalid request. Errors: {form.errors}", "danger")
        return redirect(url_for("admin_dashboard"))

    user = User.query.get(int(form.user_id.data))
    if not user:
        flash("User not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    if user.is_admin:
        flash("Admins are always allowed.", "info")
        return redirect(url_for("admin_dashboard"))

    user.can_add_artwork = bool(form.can_add_artwork.data)
    db.session.commit()

    flash(f"Updated permission for {user.username}.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/add_artwork", methods=["GET", "POST"])
@login_required
def add_artwork():
    if not require_artwork_permission():
        flash("You don't have permission to add artworks. Ask an admin to approve you.", "warning")
        return redirect(url_for("home"))

    form = ArtworkForm()
    if form.validate_on_submit():
        new_artwork = Artwork(
            title=form.title.data,
            creation_year=form.creation_year.data,
            artist=form.artist.data,

            medium=form.medium.data or None,
            technique=form.technique.data or None,
            dimensions=form.dimensions.data or None,
            location=form.location.data or None,
            tags=form.tags.data or None,
            status=form.status.data,
            price_usd=form.price_usd.data,
            description=form.description.data or None,
        )

        image = form.img.data
        if image and getattr(image, "filename", ""):
            original = secure_filename(image.filename)
            unique_name = f"{uuid4().hex}_{original}"

            save_dir = path.join(app.root_path, "static", "images")
            os.makedirs(save_dir, exist_ok=True)

            file_path = path.join(save_dir, unique_name)
            image.save(file_path)

            new_artwork.img = unique_name

        db.session.add(new_artwork)
        db.session.commit()

        flash("Artwork added successfully!", "success")
        return redirect(url_for("home"))

    return render_template("add_artwork.html", form=form)


@app.route("/artwork/<int:art_id>/delete", methods=["POST"])
@login_required
def delete_artwork(art_id):
    if not current_user.is_admin:
        abort(403)

    csrf_form = CSRFOnlyForm()
    if not csrf_form.validate_on_submit():
        flash("Invalid request (CSRF). Please try again.", "danger")
        return redirect(url_for("home"))

    art = Artwork.query.get(art_id)
    if not art:
        flash("Artwork not found.", "warning")
        return redirect(url_for("home"))


    if art.img and not str(art.img).lower().startswith(("http://", "https://")):
        img_path = path.join(app.root_path, "static", "images", art.img)
        if path.isfile(img_path):
            try:
                os.remove(img_path)
            except Exception:
                pass

    db.session.delete(art)
    db.session.commit()

    flash("Artwork deleted.", "info")
    return redirect(url_for("home"))


@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/art_movements")
def art_movements():
    return render_template("art_movements.html")

@app.route("/artists")
def artists():
    return render_template("artists.html")