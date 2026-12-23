import pymysql

# Make PyMySQL act as MySQLdb for Django's MySQL backend (compatible with XAMPP MySQL)
pymysql.install_as_MySQLdb()
pymysql.version_info = (2, 2, 7, "final", 0)

# Allow XAMPP's bundled MariaDB 10.4.x to work seamlessly with Django 6+
from django.db.backends.base.base import BaseDatabaseWrapper
BaseDatabaseWrapper.check_database_version_supported = lambda self: None

