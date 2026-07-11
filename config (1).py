import os

class Config:
    import os


class Config:
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:@localhost/studentsfeedbacksystem"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-this")