# asistencia_evento/admin.py
from django.contrib import admin
from django.utils import timezone

from import_export import resources, fields
from import_export.admin import ImportExportModelAdmin
from import_export.widgets import ForeignKeyWidget
from import_export.formats.base_formats import XLSX  # para exportar a Excel

from .models import Student, Event, Attendance, RecoveryDNI

# -----------------------------
# Students
# -----------------------------
class StudentResource(resources.ModelResource):
    class Meta:
        model = Student
        fields = ('id', 'dni', 'full_name', 'email', 'created_at')
        import_id_fields = ('dni',)
        skip_unchanged = True
        report_skipped = True

@admin.register(Student)
class StudentAdmin(ImportExportModelAdmin):
    resource_classes = [StudentResource]
    list_display = ('dni', 'full_name', 'email', 'created_at')
    search_fields = ('dni', 'full_name', 'email')
    list_per_page = 50
    formats = (XLSX,)  # muestra XLSX; agrega CSV si quieres ambos

# -----------------------------
# Events
# -----------------------------
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('name', 'date', 'start_time', 'end_time')
    list_filter = ('date',)
    search_fields = ('name',)
    list_per_page = 50

# -----------------------------
# Attendance (con export “plano”)
# -----------------------------
class AttendanceResource(resources.ModelResource):
    # Evento por nombre (no id)
    event = fields.Field(
        column_name='event',
        attribute='event',
        widget=ForeignKeyWidget(Event, 'name'),
    )
    event_date = fields.Field(column_name='event_date')
    start_time = fields.Field(column_name='start_time')
    end_time = fields.Field(column_name='end_time')

    # Student “plano”
    student_dni = fields.Field(column_name='student_dni')
    student_name = fields.Field(column_name='student_name')

    marked_at_local = fields.Field(column_name='marked_at_local')
    source = fields.Field(attribute='source', column_name='source')

    class Meta:
        model = Attendance
        # Importante: NO exportamos el id de student
        fields = (
            'event',
            'event_date',
            'start_time',
            'end_time',
            'student_dni',
            'student_name',
            'marked_at_local',
            'source',
        )
        export_order = (
            'event',
            'event_date',
            'start_time',
            'end_time',
            'student_dni',
            'student_name',
            'marked_at_local',
            'source',
        )

    # --- Valores calculados ---
    def dehydrate_student_dni(self, obj):
        return obj.student.dni

    def dehydrate_student_name(self, obj):
        return obj.student.full_name

    def dehydrate_event_date(self, obj):
        return obj.event.date.isoformat()

    def dehydrate_start_time(self, obj):
        return obj.event.start_time.isoformat() if obj.event.start_time else ''

    def dehydrate_end_time(self, obj):
        return obj.event.end_time.isoformat() if obj.event.end_time else ''

    def dehydrate_marked_at_local(self, obj):
        return timezone.localtime(obj.marked_at).strftime('%Y-%m-%d %H:%M:%S')

@admin.register(Attendance)
class AttendanceAdmin(ImportExportModelAdmin):
    resource_classes = [AttendanceResource]
    formats = (XLSX,)   # añade CSV si también lo quieres
    list_display = ('event', 'student_dni', 'student_name', 'marked_at', 'source')
    list_filter = ('event', 'source')
    search_fields = ('student__dni', 'student__full_name')
    list_select_related = ('event', 'student')  # performance en listas grandes

    def student_dni(self, obj):
        return obj.student.dni
    student_dni.short_description = 'DNI'

    def student_name(self, obj):
        return obj.student.full_name
    student_name.short_description = 'Nombre'

# -----------------------------
# RecoveryDNI
# -----------------------------
@admin.register(RecoveryDNI)
class RecoveryAdmin(ImportExportModelAdmin):
    list_display = ('event', 'dni', 'typed_name', 'marked_at')
    list_filter = ('event',)
    search_fields = ('dni', 'typed_name')
    formats = (XLSX,)
