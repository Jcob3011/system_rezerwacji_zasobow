import csv
from django.http import HttpResponse
from django.contrib import admin
from .models import Resource, Reservation

@admin.action(description='Eksportuj wybrane rezerwacje do CSV')
def export_to_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rezerwacje.csv"'
    writer = csv.writer(response)
    writer.writerow(['Obiekt', 'Pracownik', 'Od', 'Do', 'Status'])
    for obj in queryset:
        writer.writerow([obj.resource.name, obj.user.username, obj.start_time, obj.end_time, obj.get_status_display()])
    return response

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'is_active')
    list_filter = ('type', 'is_active')
    search_fields = ('name',)
    list_editable = ('is_active',)

from django.utils import timezone

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('resource', 'user', 'start_time', 'end_time', 'status', 'reviewed_by')
    list_filter = ('status', 'resource__type', 'start_time')
    search_fields = ('user__username', 'resource__name')
    list_editable = ('status',)
    readonly_fields = ('reviewed_by', 'reviewed_at')
    actions = [export_to_csv]

    def save_model(self, request, obj, form, change):
        if change and 'status' in form.changed_data:
            if obj.status in ['APPROVED', 'REJECTED']:
                obj.reviewed_by = request.user
                obj.reviewed_at = timezone.now()
        super().save_model(request, obj, form, change)
