"""
Views do Sistema de Reconhecimento Facial
"""

from .main import MainView
from .faces import FacesView
from .login import LoginView
from .users import UsersView
from .settings import SettingsView
from .register import RegisterView

__all__ = [
    'MainView',
    'FacesView',
    'LoginView',
    'UsersView',
    'SettingsView',
    'RegisterView'
]