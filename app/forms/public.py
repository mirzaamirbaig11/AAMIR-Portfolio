from urllib.parse import urlparse

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    EmailField,
    HiddenField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    Regexp,
    ValidationError,
)


def validate_url(form, field):
    """Accept only http/https URLs with a valid host."""
    value = (field.data or "").strip()
    if not value:
        return
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https"):
        raise ValidationError("Only HTTP and HTTPS URLs are allowed.")
    if not parsed.hostname:
        raise ValidationError("URL must have a valid domain.")


class ContactForm(FlaskForm):
    full_name = StringField("Full Name*", validators=[DataRequired()])
    email = EmailField("Email*", validators=[DataRequired()])
    phone = StringField("Phone*", validators=[
        DataRequired(),
        Length(max=30),
        Regexp(r"^[+0-9 ()-]{7,30}$", message="Please enter a valid phone number."),
    ])
    service = SelectField("Service Required*", choices=[], validators=[DataRequired(message="Please choose a service.")])
    budget = SelectField("Budget (optional)", choices=[
        ("", "Select a budget"),
        ("< ₹10k", "< ₹10k"),
        ("₹10k–25k", "₹10k–25k"),
        ("₹25k–50k", "₹25k–50k"),
        ("₹50k–1L", "₹50k–1L"),
        ("1L+", "1L+"),
        ("Not sure", "Not sure"),
    ], validators=[Optional()])
    description = TextAreaField("Project Description*", validators=[
        DataRequired(),
        Length(min=20, message="Please describe your project in at least 20 characters."),
    ])
    honeypot = HiddenField("")  # invisible bot trap
    submit = SubmitField("Send Inquiry")


class AdminLoginForm(FlaskForm):
    email = EmailField("Email", validators=[DataRequired()])
    password = StringField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Sign In")