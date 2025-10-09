# asistencia_evento/forms.py
from django import forms
from .models import Event

class AttendanceForm(forms.Form):
    event = forms.ModelChoiceField(
        queryset=Event.objects.none(),  # se setea en la vista
        empty_label=None,
        label='Evento'
    )
    dni = forms.CharField(max_length=12, label='DNI')
    typed_name = forms.CharField(max_length=150, label='Nombre (si no está en base)', required=False)
