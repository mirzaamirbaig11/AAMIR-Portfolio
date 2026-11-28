from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
migrate = Migrate(render_as_batch=True)
login_manager = LoginManager()
login_manager.login_view = "admin.login"
login_manager.login_message = "Please log in to access the admin area."
csrf = CSRFProtect()
# No global limit (it would also block CSS/images for normal visitors); limits are set per route.
limiter = Limiter(key_func=get_remote_address, default_limits=[])