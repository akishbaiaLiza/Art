from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, DateField, RadioField, SubmitField,
    SelectField, BooleanField, HiddenField
)
from wtforms.fields import EmailField, IntegerField, TextAreaField, FloatField
import pycountry

from wtforms.validators import (
    DataRequired, EqualTo, Length, Optional, Email, Regexp, ValidationError, NumberRange
)

from flask_wtf.file import FileField, FileAllowed, FileRequired
from sqlalchemy import func


country_list = [(c.name, c.name) for c in pycountry.countries]
country_list.sort(key=lambda x: x[1])
country_list.insert(0, ("", "Choose country"))


class RegisterForm(FlaskForm):
    email = EmailField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    username = StringField("Username", validators=[
        DataRequired(),
        Length(min=3, max=80),
        Regexp(r"^[A-Za-z0-9_\.]+$", message="Username can only contain letters, numbers, underscore, dot.")
    ])

    phone = StringField("Phone number", validators=[
        Optional(),
        Length(min=6, max=30),
        Regexp(r"^[0-9+\-\s()]+$", message="Phone contains invalid characters.")
    ])

    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=72)])
    confirm_password = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password")])

    birthdate = DateField("Birthdate", validators=[Optional()])
    gender = RadioField(
        "Gender",
        choices=[("woman", "Woman"), ("man", "Man"), ("prefer_not", "Prefer not to say")],
        validators=[Optional()]
    )
    country = SelectField("Country", choices=country_list, validators=[Optional()])

    submit = SubmitField("Create account")

    def validate_email(self, field):
        from models import User
        email = (field.data or "").strip().lower()
        field.data = email
        if User.query.filter(func.lower(User.email) == email).first():
            raise ValidationError("Email is already registered.")

    def validate_username(self, field):
        from models import User
        username = (field.data or "").strip()
        field.data = username
        if User.query.filter(func.lower(User.username) == username.lower()).first():
            raise ValidationError("Username is already used. Please choose another one.")

    def validate_phone(self, field):
        from models import User
        if field.data:
            phone = field.data.strip()
            field.data = phone
            if User.query.filter(User.phone == phone).first():
                raise ValidationError("Phone number is already used.")


class LoginForm(FlaskForm):
    email_or_username = StringField("Email or Username", validators=[DataRequired(), Length(min=3, max=255)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=72)])
    remember = BooleanField("Remember me")
    submit = SubmitField("Log in")


class DeleteAccountForm(FlaskForm):
    confirm = BooleanField("I understand this will permanently delete my account.", validators=[DataRequired()])
    submit = SubmitField("Delete account")


class ArtworkForm(FlaskForm):
    img = FileField("Upload Image", validators=[
        FileRequired(),
        FileAllowed(['jpg', 'png', 'jpeg'], 'Images only!')
    ])

    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    creation_year = IntegerField("Creation Year", validators=[Optional(), NumberRange(min=0, max=3000)])
    artist = StringField("Artist", validators=[Optional(), Length(max=200)])

    medium = SelectField(
        "Medium",
        choices=[
            ("", "Choose medium"),
            ("Painting", "Painting"),
            ("Drawing", "Drawing"),
            ("Photography", "Photography"),
            ("Sculpture", "Sculpture"),
            ("Digital", "Digital"),
            ("Mixed Media", "Mixed Media"),
            ("Other", "Other"),
        ],
        validators=[Optional()]
    )

    technique = StringField("Technique / Materials", validators=[Optional(), Length(max=200)])
    dimensions = StringField("Dimensions", validators=[Optional(), Length(max=80)])
    location = StringField("Location / Collection", validators=[Optional(), Length(max=200)])
    tags = StringField("Tags (comma separated)", validators=[Optional(), Length(max=400)])

    status = SelectField(
        "Status",
        choices=[
            ("not_for_sale", "Not for sale"),
            ("for_sale", "For sale"),
            ("sold", "Sold"),
        ],
        default="not_for_sale",
        validators=[DataRequired()]
    )

    price_usd = FloatField("Price (USD)", validators=[Optional(), NumberRange(min=0)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=3000)])

    submit = SubmitField("Add artwork")


class AdminPermissionForm(FlaskForm):
    user_id = HiddenField(validators=[DataRequired()])
    can_add_artwork = BooleanField("Can add artwork")
    submit = SubmitField("Save")
