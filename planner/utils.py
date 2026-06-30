import calendar
from django.utils.html import escape
from django.utils import timezone

class ReservationCalendar(calendar.HTMLCalendar):
    def __init__(self, reservations):
        super().__init__()
        self.reservations = reservations

    def formatday(self, day, weekday):
        if day != 0:
            cssclass = self.cssclasses[weekday]
            if weekday >= 5:
                cssclass += ' bg-slate-50 opacity-50'
                
            day_html = f'<div class="font-bold text-slate-700 text-sm mb-1">{day}</div>'
            
            for res in self.reservations:
                res_date = res.start_time.astimezone(timezone.get_current_timezone())
                if res_date.day == day:
                    color = "bg-blue-100 text-blue-800"
                    if res.status == 'APPROVED':
                        color = "bg-emerald-100 text-emerald-800"
                    elif res.status == 'REJECTED':
                        color = "bg-rose-100 text-rose-800"
                    elif res.status == 'CANCELLED':
                        color = "bg-gray-100 text-gray-800"
                        
                    res_html = f'<div class="text-[10px] p-1 mb-1 rounded-sm leading-tight {color} truncate" title="{escape(res.resource.name)}"><strong>{res.start_time.strftime("%H:%M")}</strong> {escape(res.resource.name)}</div>'
                    day_html += res_html
                    
            return f'<td class="border border-slate-200 p-2 h-24 align-top w-[14%] {cssclass}">{day_html}</td>'
        return '<td class="border border-slate-200 p-2 h-24 bg-slate-50 w-[14%]"></td>'

    def formatmonth(self, theyear, themonth, withyear=True):
        self.year, self.month = theyear, themonth
        
        v = []
        a = v.append
        a('<table border="0" cellpadding="0" cellspacing="0" class="w-full bg-white rounded-lg overflow-hidden border-collapse">')
        a('\n')
        a(self.formatmonthname(theyear, themonth, withyear=withyear))
        a('\n')
        
        days = ['Pon', 'Wto', 'Śro', 'Czw', 'Pią', 'Sob', 'Nie']
        a('<tr>')
        for d in days:
            a(f'<th class="border border-slate-200 bg-slate-100 p-2 text-xs font-semibold text-slate-600 uppercase text-center">{d}</th>')
        a('</tr>\n')
        
        for week in self.monthdays2calendar(theyear, themonth):
            a(self.formatweek(week))
            a('\n')
        a('</table>')
        a('\n')
        return ''.join(v)
        
    def formatmonthname(self, theyear, themonth, withyear=True):
        months = ["", "Styczeń", "Luty", "Marzec", "Kwiecień", "Maj", "Czerwiec", "Lipiec", "Sierpień", "Wrzesień", "Październik", "Listopad", "Grudzień"]
        s = f'{months[themonth]} {theyear}'
        return f'<tr><th colspan="7" class="py-4 text-xl font-bold text-slate-800 bg-white border border-slate-200">{s}</th></tr>'
