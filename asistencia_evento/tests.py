from django.test import TestCase
from django.utils import timezone
from django.urls import reverse
from .models import Student, Event, Attendance, RecoveryDNI

class AttendanceFlow(TestCase):
    def setUp(self):
        self.event = Event.create(name='Evento', date=timezone.now().date()) if hasattr(Event, 'create') else Event.objects.create(name='Evento', date=timezone.now().date())
        self.st = Student.objects.create(dni='70000001', full_name='Test Alumno')

    def test_mark_known_student(self):
        url = reverse('tomar_asistencia')
        resp = self.client.post(url, {'event': self.event.id, 'dni': '70000001'})
        self.assertContains(resp, 'Estudiante registrado')
        self.assertEqual(Attendance.objects.count(), 1)

    def test_recovery_unknown(self):
        url = reverse('tomar_asistencia')
        resp = self.client.post(url, {'event': self.event.id, 'dni': '79999999', 'typed_name': 'Nombre X'})
        self.assertContains(resp, 'DNI no encontrado')
        self.assertEqual(RecoveryDNI.objects.count(), 1)
