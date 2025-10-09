from django.shortcuts import render
from django.db import transaction
from django.utils import timezone
from datetime import datetime, time, timedelta  # <-- OJO: timedelta aquí
from .forms import AttendanceForm
from .models import Student, Attendance, RecoveryDNI, Event

# Minutos de gracia opcionales tras la hora de cierre
CLOSING_GRACE_MINUTES = 0  # p.ej. 10

def _is_event_open(event):
    """
    True si 'ahora' está dentro del rango (date + start_time/end_time) del evento.
    Considera minutos de gracia al final si CLOSING_GRACE_MINUTES > 0.
    """
    # ahora en zona local
    now = timezone.localtime()

    start_dt = None
    end_dt = None

    # Combinar fecha + horas del evento en datetimes conscientes de zona
    if event.start_time:
        start_dt = timezone.make_aware(
            datetime.combine(event.date, event.start_time),
            timezone.get_current_timezone()
        )
    if event.end_time:
        end_dt = timezone.make_aware(
            datetime.combine(event.date, event.end_time),
            timezone.get_current_timezone()
        )
        if CLOSING_GRACE_MINUTES:
            end_dt = end_dt + timedelta(minutes=CLOSING_GRACE_MINUTES)

    # Casos posibles
    if start_dt and end_dt:
        return start_dt <= now <= end_dt
    if end_dt and not start_dt:
        return now <= end_dt
    if start_dt and not end_dt:
        end_of_day = timezone.make_aware(
            datetime.combine(event.date, time(23, 59, 59)),
            timezone.get_current_timezone()
        )
        return start_dt <= now <= end_of_day

    # Sin horas definidas: válido sólo el día del evento
    return now.date() == event.date

@transaction.atomic
def tomar_asistencia(request):
    message, status = None, 'info'

    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        # siempre fija el queryset del select de eventos
        form.fields['event'].queryset = Event.objects.order_by('-date')

        if form.is_valid():
            event = form.cleaned_data['event']
            dni = form.cleaned_data['dni'].strip()
            typed_name = form.cleaned_data.get('typed_name', '').strip()

            # Validación de ventana de tiempo
            if not _is_event_open(event):
                message = "⛔ Este evento está cerrado para marcar asistencia."
                status = 'error'
                return render(request, 'asistencia_evento/tomar_asistencia.html', {
                    'form': form, 'message': message, 'status': status
                })

            student = Student.objects.filter(dni=dni).first()
            if student:
                obj, created = Attendance.objects.get_or_create(event=event, student=student)
                if created:
                    message = f"✅ Estudiante registrado: {student.full_name} ({student.dni}). Asistencia marcada."
                    status = 'success'
                else:
                    message = f"ℹ️ Ya estaba marcado: {student.full_name} ({student.dni})."
                    status = 'warning'
            else:
                RecoveryDNI.objects.create(event=event, dni=dni, typed_name=typed_name)
                message = "⚠️ DNI no encontrado en base principal. Guardado en recuperación."
                status = 'error'
    else:
        form = AttendanceForm()
        form.fields['event'].queryset = Event.objects.order_by('-date')

    return render(request, 'asistencia_evento/tomar_asistencia.html', {
        'form': form,
        'message': message,
        'status': status,
    })
