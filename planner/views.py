import datetime
from django.utils import timezone
from django.views.generic import TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.core.paginator import Paginator

from .models import Reservation
from .forms import ReservationForm
from .utils import ReservationCalendar

class HomeRedirectView(View):
    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.is_staff:
            return redirect('/admin/')
        return redirect('dashboard')


class CalendarView(LoginRequiredMixin, TemplateView):
    template_name = 'calendar.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        now = timezone.now()
        try:
            year = int(self.request.GET.get('year', now.year))
            month = int(self.request.GET.get('month', now.month))
        except ValueError:
            year = now.year
            month = now.month
            
        if month == 12:
            next_month = 1
            next_year = year + 1
        else:
            next_month = month + 1
            next_year = year
            
        if month == 1:
            prev_month = 12
            prev_year = year - 1
        else:
            prev_month = month - 1
            prev_year = year
        
        reservations = Reservation.objects.filter(
            user=self.request.user,
            start_time__year=year,
            start_time__month=month
        ).order_by('start_time')
        
        cal = ReservationCalendar(reservations)
        html_calendar = cal.formatmonth(year, month)
        
        context['calendar'] = html_calendar
        context['prev_year'] = prev_year
        context['prev_month'] = prev_month
        context['next_year'] = next_year
        context['next_month'] = next_month
        
        return context

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        reservations_list = Reservation.objects.filter(user=self.request.user).order_by('-start_time')
        
        status_filter = self.request.GET.get('status')
        if status_filter in ['PENDING', 'APPROVED', 'REJECTED', 'CANCELLED']:
            reservations_list = reservations_list.filter(status=status_filter)
            
        paginator = Paginator(reservations_list, 5)
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context['reservations'] = page_obj
        context['current_status_filter'] = status_filter
        if 'form' not in context:
            context['form'] = ReservationForm()
        return context

    def post(self, request, *args, **kwargs):
        if 'cancel_id' in request.POST:
            try:
                res = Reservation.objects.get(id=request.POST['cancel_id'], user=request.user, status='PENDING')
                res.status = 'CANCELLED'
                res.save()
                messages.success(request, 'Pomyślnie anulowano wniosek.')
            except Reservation.DoesNotExist:
                messages.error(request, 'Nie można anulować tej rezerwacji.')
            return redirect('dashboard')

        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.user = request.user
            try:
                reservation.save()
                messages.success(request, 'Pomyślnie zarezerwowano zasób.')
                return redirect('dashboard')
            except Exception as e:
                messages.error(request, 'Błąd: nie udało się zarezerwować zasobu. Prawdopodobnie termin jest już zajęty.')
                
        return self.render_to_response(self.get_context_data(form=form))
