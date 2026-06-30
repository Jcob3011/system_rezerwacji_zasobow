from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from planner.models import Resource

class Command(BaseCommand):
    help = 'Tworzy poczatkowe dane testowe (admin, uzytkownik, zasoby)'

    def handle(self, *args, **kwargs):
        if User.objects.filter(username='admin').exists():
            self.stdout.write(self.style.WARNING('Baza danych juz posiada dane testowe (admin istnieje). Pominiento.'))
            return

        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        self.stdout.write(self.style.SUCCESS('Utworzono superuzytkownika: admin / admin123'))

        User.objects.create_user('pracownik', 'pracownik@example.com', 'pracownik123')
        self.stdout.write(self.style.SUCCESS('Utworzono pracownika: pracownik / pracownik123'))

        Resource.objects.create(name='Sala konferencyjna A (10 os.)', type='ROOM', description='Główna sala z projektorem')
        Resource.objects.create(name='Sala konferencyjna B (5 os.)', type='ROOM', description='Mała sala na calle')
        Resource.objects.create(name='Sala szkoleniowa C (20 os.)', type='ROOM', description='Sala multimedialna')
        
        Resource.objects.create(name='Skoda Octavia (WA 12345)', type='CAR', description='Samochod sluzbowy')
        Resource.objects.create(name='Toyota Corolla (WB 98765)', type='CAR', description='Samochod hybrydowy')
        Resource.objects.create(name='Ford Transit (K1 AUTO)', type='CAR', description='Dostawczak w naprawie', is_active=False)
        
        Resource.objects.create(name='MacBook Pro 14 (M2)', type='LAPTOP', description='Laptop na delegacje')
        Resource.objects.create(name='MacBook Air 13 (M1)', type='LAPTOP', description='Lekki laptop')
        Resource.objects.create(name='Dell XPS 15', type='LAPTOP', description='Windows')
        Resource.objects.create(name='Projektor Przenosny Epson', type='LAPTOP', description='Rzutnik 4K')
        
        self.stdout.write(self.style.SUCCESS('Utworzono 11 obiektów testowych do wyboru w formularzu.'))
        self.stdout.write(self.style.SUCCESS('Inicjalizacja zakonczona sukcesem!'))
