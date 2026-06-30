from django.urls import path
from .views import DashboardView, HomeRedirectView, CalendarView

urlpatterns = [
    path('', HomeRedirectView.as_view(), name='home'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('calendar/', CalendarView.as_view(), name='calendar'),
]
