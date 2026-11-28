from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    EmailField,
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
from wtforms.fields import FieldList, FormField

from app.forms.public import validate_url


class TechnologyForm(FlaskForm):
    name = StringField("Technology name", validators=[DataRequired(), Length(max=50)])
    submit = SubmitField("Save")


class ProjectForm(FlaskForm):
    name = StringField("Project name", validators=[DataRequired(), Length(max=200)])
    slug = StringField("Slug", validators=[Length(max=200), Regexp(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", message="Use lowercase letters, numbers and hyphens only.")])
    short_description = TextAreaField("Short description", validators=[Optional(), Length(max=500)])
    long_description = TextAreaField("Long description", validators=[Optional()])
    features = TextAreaField("Features (one per line)", validators=[Optional()])
    category_id = SelectField("Category", coerce=int, validators=[Optional()])
    live_url = StringField("Live URL", validators=[Optional(), validate_url])
    demo_url = StringField("Demo URL", validators=[Optional(), validate_url])
    github_url = StringField("GitHub URL", validators=[Optional(), validate_url])
    thumbnail = StringField("Thumbnail path", validators=[Optional(), Length(max=500)])
    card_color = StringField("Card color", validators=[Optional(), Length(max=7)])
    is_concept = BooleanField("Is a concept project")
    is_featured = BooleanField("Featured on homepage")
    is_published = BooleanField("Published")
    display_order = IntegerField("Display order", default=0, validators=[Optional()])
    submit = SubmitField("Save project")


class ProjectImageForm(FlaskForm):
    image_path = StringField("Image path", validators=[DataRequired(), Length(max=500)])
    caption = StringField("Caption", validators=[Optional(), Length(max=200)])
    display_order = IntegerField("Order", default=0, validators=[Optional()])
    submit = SubmitField("Add image")


class SkillForm(FlaskForm):
    name = StringField("Skill name", validators=[DataRequired(), Length(max=100)])
    category_id = SelectField("Category", coerce=int, validators=[DataRequired()])
    icon_key = StringField("Icon key (devicon/lucide)", validators=[Optional(), Length(max=100)])
    icon_path = StringField("Icon path", validators=[Optional(), Length(max=500)])
    proficiency = IntegerField("Proficiency (0-100)", default=None, validators=[Optional(), Length(min=0, max=100)])
    show_in_hero = BooleanField("Show in hero")
    is_published = BooleanField("Published")
    display_order = IntegerField("Display order", default=0, validators=[Optional()])
    submit = SubmitField("Save skill")


class SkillCategoryForm(FlaskForm):
    name = StringField("Category name", validators=[DataRequired(), Length(max=100)])
    display_order = IntegerField("Display order", default=0, validators=[Optional()])
    submit = SubmitField("Save category")


class ServiceForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    slug = StringField("Slug", validators=[Length(max=200), Regexp(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", message="Use lowercase letters, numbers and hyphens only.")])
    description = TextAreaField("Description", validators=[Optional()])
    icon_key = StringField("Icon key", validators=[Optional(), Length(max=100)])
    features = TextAreaField("Features (one per line)", validators=[Optional()])
    image_path = StringField("Image path", validators=[Optional(), Length(max=500)])
    is_published = BooleanField("Published")
    display_order = IntegerField("Display order", default=0, validators=[Optional()])
    submit = SubmitField("Save service")


class ProfileForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=100)])
    designation = StringField("Designation", validators=[DataRequired(), Length(max=200)])
    hero_heading = TextAreaField("Hero heading", validators=[DataRequired(), Length(max=300)])
    hero_description = TextAreaField("Hero description", validators=[Optional()])
    about_title = TextAreaField("About title", validators=[DataRequired(), Length(max=200)])
    about_intro = TextAreaField("About intro", validators=[DataRequired(), Length(max=500)])
    about_body = TextAreaField("About body", validators=[Optional()])
    approach_text = TextAreaField("Approach text", validators=[Optional()])
    hero_badge_text = StringField("Hero badge text", validators=[Optional(), Length(max=100)])
    portrait_path = StringField("Portrait path", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Save profile")


class SocialLinkForm(FlaskForm):
    platform = SelectField("Platform", choices=[
        ("github", "GitHub"),
        ("x", "X (Twitter)"),
        ("linkedin", "LinkedIn"),
        ("whatsapp", "WhatsApp"),
        ("email", "Email"),
        ("other", "Other"),
    ], validators=[DataRequired()])
    url = StringField("URL", validators=[DataRequired(), Length(max=500)])
    display_order = IntegerField("Display order", default=0, validators=[Optional()])
    is_active = BooleanField("Active")
    submit = SubmitField("Save")


class WebsiteSettingsForm(FlaskForm):
    site_title = StringField("Site title", validators=[DataRequired(), Length(max=200)])
    meta_description = TextAreaField("Meta description", validators=[Optional(), Length(max=300)])
    footer_text = TextAreaField("Footer text", validators=[DataRequired(), Length(max=500)])
    contact_email = EmailField("Contact email", validators=[Optional()])
    contact_phone = StringField("Contact phone", validators=[Optional(), Length(max=30)])
    copyright_year = IntegerField("Copyright year", default=2026, validators=[DataRequired()])
    og_image_path = StringField("OG image path", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Save settings")


class InquiryReplyForm(FlaskForm):
    status = SelectField("Status", choices=[
        ("new", "New"),
        ("contacted", "Contacted"),
        ("completed", "Completed"),
    ], validators=[DataRequired()])
    submit = SubmitField("Update status")