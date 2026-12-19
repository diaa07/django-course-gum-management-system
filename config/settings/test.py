from .base import *
INSTALLED_APPS=[
    app for app in INSTALLED_APPS
    if app not in {"apps.subscriptions","apps.routines"} 
]