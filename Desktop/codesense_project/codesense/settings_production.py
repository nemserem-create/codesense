from .settings import *

# Override for production
DEBUG = False

# Force HTTPS
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Render specific
ALLOWED_HOSTS = []
CSRF_TRUSTED_ORIGINS = ['http://*.onrender.com']

# Use Render's PostgreSQL
import dj_database_url
DATABASES = {
    'default': dj_database_url.config(conn_max_age=600)
}