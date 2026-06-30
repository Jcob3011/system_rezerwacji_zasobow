from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

class Resource(models.Model):
    RESOURCE_TYPES = (
        ('ROOM', 'Sale konferencyjne'),
        ('CAR', 'Samochody służbowe'),
        ('LAPTOP', 'Sprzęt IT'),
    )
    name = models.CharField(max_length=255, verbose_name="Nazwa obiektu")
    type = models.CharField(max_length=20, choices=RESOURCE_TYPES, verbose_name="Typ obiektu")
    description = models.TextField(blank=True, verbose_name="Opis")
    is_active = models.BooleanField(default=True, verbose_name="Dostępny w systemie")

    class Meta:
        verbose_name = "Obiekt Rezerwacji"
        verbose_name_plural = "Obiekty Rezerwacji"

    def __str__(self):
        return f"{self.get_type_display()} - {self.name}"

class Reservation(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Oczekująca'),
        ('APPROVED', 'Zaakceptowana'),
        ('REJECTED', 'Odrzucona'),
        ('CANCELLED', 'Anulowana'),
    )
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, verbose_name="Obiekt Rezerwacji")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Pracownik", related_name="reservations")
    start_time = models.DateTimeField(verbose_name="Czas rozpoczęcia")
    end_time = models.DateTimeField(verbose_name="Czas zakończenia")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING', verbose_name="Status")
    
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="reviewed_reservations", verbose_name="Rozpatrujący")
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name="Czas rozpatrzenia")

    def clean(self):
        from django.utils import timezone
        
        if self.start_time and self.end_time:
            if self.start_time >= self.end_time:
                raise ValidationError("Czas zakończenia musi być późniejszy niż czas rozpoczęcia.")
            if self.start_time < timezone.now():
                raise ValidationError("Nie można rezerwować wstecz.")
            
            if self.resource.type == 'ROOM':
                if self.start_time.weekday() >= 5 or self.end_time.weekday() >= 5:
                    raise ValidationError("Rezerwacje sal konferencyjnych w weekendy (sobota, niedziela) są zabronione.")
                    
                start_hour = self.start_time.astimezone(timezone.get_current_timezone()).hour
                end_hour = self.end_time.astimezone(timezone.get_current_timezone()).hour
                
                if start_hour < 8 or end_hour >= 18 or (end_hour == 18 and self.end_time.minute > 0):
                    raise ValidationError("Rezerwacje sal konferencyjnych możliwe są tylko w godzinach pracy (08:00 - 18:00).")
            
            overlapping = Reservation.objects.filter(
                resource=self.resource,
                status='APPROVED',
                start_time__lt=self.end_time,
                end_time__gt=self.start_time
            ).exclude(pk=self.pk)
            
            if overlapping.exists():
                raise ValidationError("Ten obiekt jest już zarezerwowany w wybranym przedziale czasu.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def duration_display(self):
        if self.start_time and self.end_time:
            delta = self.end_time - self.start_time
            hours, remainder = divmod(delta.total_seconds(), 3600)
            minutes, _ = divmod(remainder, 60)
            if hours > 0 and minutes > 0:
                return f"{int(hours)} godz. {int(minutes)} min."
            elif hours > 0:
                return f"{int(hours)} godz."
            return f"{int(minutes)} min."
        return ""

    class Meta:
        verbose_name = "Rezerwacja"
        verbose_name_plural = "Rezerwacje"

    def __str__(self):
        return f"{self.resource.name} | {self.user.username} ({self.start_time.strftime('%Y-%m-%d %H:%M')})"
