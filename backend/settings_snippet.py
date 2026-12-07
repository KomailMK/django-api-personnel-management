import os

# 1. Database Configuration for MySQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME', 'biosecure_db'),
        'USER': os.getenv('DB_USER', 'your_mysql_user'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'your_mysql_password'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '3306'),
        'CONN_MAX_AGE': int(os.getenv('DB_CONN_MAX_AGE', '60')),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# 2. Installed Apps
INSTALLED_APPS = [
    # ... existing apps
    'rest_framework',
    'corsheaders',
    'backend',  # Assuming your app is named 'backend' or similar
]

# 3. Middleware (for CORS)
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Must be at the top
    # ... existing middleware
]

# 4. CORS Settings (Allow React frontend; comma-separated override via env)
_raw_cors_origins = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000')
CORS_ALLOWED_ORIGINS = [
    origin.strip() for origin in _raw_cors_origins.split(',') if origin.strip()
]

# 5. Django REST Framework & Timezone Defaults
USE_TZ = True
REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
}