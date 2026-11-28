"""WSGI entry point for production (PythonAnywhere, or Gunicorn: gunicorn -c gunicorn.conf.py wsgi:app)."""
from werkzeug.middleware.proxy_fix import ProxyFix

from app import create_app

app = create_app()

# The server sits behind one proxy (PythonAnywhere / Nginx). Trust its headers so the
# real visitor IP (for rate limits) and https (for secure cookies) are seen correctly.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
