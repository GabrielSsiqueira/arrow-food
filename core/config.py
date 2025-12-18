import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = '@ArrowFlask2035f'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, '..', 'instance', 'restaurante.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(BASE_DIR, '..', 'static', 'uploads', 'pratos')
    UPLOAD_FOLDER_CAT = os.path.join(BASE_DIR, '..', 'static', 'uploads', 'categorias')
    UPLOAD_FOLDER_USER = os.path.join(BASE_DIR, '..', 'static', 'uploads', 'usuarios')