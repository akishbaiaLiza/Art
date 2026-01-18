import os
from ext import app

print("CWD =", os.getcwd())
print("INSTANCE_PATH =", app.instance_path)
print("SQLALCHEMY_DATABASE_URI =", app.config.get("SQLALCHEMY_DATABASE_URI"))
print("SQLALCHEMY_BINDS =", app.config.get("SQLALCHEMY_BINDS"))
