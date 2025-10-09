from django.urls import path
from .views import tomar_asistencia

urlpatterns = [
    path('', tomar_asistencia, name='tomar_asistencia'),
]
