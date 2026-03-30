import os
import sys
import django


PROJECT_ROOT = '/braincomua_project'

if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'braincomua_project.settings')

django.setup()
from parser_app.models import Phone, Task
print("Django successfully loaded into the container!")
