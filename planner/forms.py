from django import forms
from .models import Reservation

from .models import Resource

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['resource', 'start_time', 'end_time']
        widgets = {
            'resource': forms.Select(attrs={'class': 'w-full p-2 border border-gray-300 rounded-md focus:ring focus:ring-blue-200'}),
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'w-full p-2 border border-gray-300 rounded-md'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'w-full p-2 border border-gray-300 rounded-md'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        grouped_choices = [('', '---------')]
        for type_code, type_name in Resource.RESOURCE_TYPES:
            resources = Resource.objects.filter(type=type_code, is_active=True)
            if resources.exists():
                grouped_choices.append((type_name, [(r.id, r.name) for r in resources]))
                
        self.fields['resource'].choices = grouped_choices
