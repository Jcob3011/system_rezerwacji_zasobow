# Dokumentacja Techniczna i Użytkowa Projektu
**Temat:** System Rezerwacji Zasobów
**Autor:** Jakub
**Data utworzenia:** 2026

---

## 1. Wstęp
Niniejszy dokument opisuje architekturę, założenia biznesowe oraz instrukcję obsługi aplikacji internetowej "System Rezerwacji Zasobów". Aplikacja została stworzona jako projekt zaliczeniowy, demonstrujący umiejętność projektowania systemów zarządzania relacyjnymi bazami danych, wdrażania zaawansowanej logiki biznesowej oraz konteneryzacji.

## 2. Założenia Systemu
Celem aplikacji jest zautomatyzowanie i scentralizowanie procesu wypożyczania sprzętu firmowego oraz rezerwacji przestrzeni wspólnych.

### 2.1. Cele szczegółowe:
- Wyeliminowanie konfliktów czasowych (tzw. "double-booking") przy rezerwacjach.
- Wdrożenie zróżnicowanych uprawnień dla pracowników i kadry zarządzającej (RBAC).
- Standaryzacja oraz uproszczenie cyklu życia wniosku (Złożenie -> Weryfikacja -> Akceptacja/Odrzucenie/Anulowanie).
- Łatwość audytu i kontroli dostępu do zasobów.

## 3. Architektura i Wykorzystane Technologie
Aplikacja została zbudowana na bazie klasycznej architektury typu **Monolit** z renderowaniem po stronie serwera (SSR), co gwarantuje wysoką stabilność i łatwość wdrażania.

* **Język programowania:** Python 3
* **Framework Webowy:** Django 4.2
* **Baza danych:** PostgreSQL
* **Interfejs (Frontend):** HTML5, wbudowane Tagi Szablonów Django, CSS Tailwind
* **Zarządzanie:** Panel Django Admin, rozszerzenie Jazzmin (zastosowane do polepszenia UI oraz UX administratora)
* **Wirtualizacja / CI-CD:** Docker, Docker Compose

Zrezygnowano z tworzenia dodatkowej warstwy API oraz użycia frameworków SPA (Single Page Application) typu React w celu zaprezentowania dogłębnego zrozumienia działania wbudowanego systemu MVT (Model-View-Template) i natywnego routingu Django.

## 4. Model Danych (Relacyjne Bazy Danych)
Aplikacja opiera się o dwie kluczowe encje:

### 4.1. Model: Resource (Obiekt Rezerwacji)
Przechowuje informacje o dostępnym w systemie sprzęcie lub przestrzeni.
* **name** (Char) - Nazwa obiektu.
* **type** (Char) - Kategoria zasobu (Sala konferencyjna, Samochód służbowy, Sprzęt IT).
* **description** (Text) - Opcjonalne szczegóły dla pracownika.
* **is_active** (Boolean) - Miękki stan dostępności (np. określa, czy auto jest w serwisie i należy je ukryć w formularzu).

### 4.2. Model: Reservation (Rezerwacja)
Przechowuje konkretne wnioski i łączy użytkowników z obiektami.
* **resource** (ForeignKey) - Relacja N:1 do modelu Resource.
* **user** (ForeignKey) - Relacja N:1 do modelu wbudowanego Użytkownika Django.
* **start_time / end_time** (DateTime) - Przedział czasowy wniosku.
* **status** (Char) - Etap cyklu życia wniosku (PENDING, APPROVED, REJECTED, CANCELLED).
* **reviewed_by** (ForeignKey) - Audit Log: ID administratora rozpatrującego wniosek.
* **reviewed_at** (DateTime) - Audit Log: Czas rozpatrzenia wniosku.

## 5. Logika Domenowa i Walidacje Biznesowe
Aplikacja chroni integralność danych na najniższym poziomie - za pomocą metody `clean()` w modelu bazodanowym (ORM).
- **Zabezpieczenie przed nakładaniem (Overlapping):** System weryfikuje bazę danych przed wstawieniem nowego rekordu. Jeżeli jakakolwiek inna rezerwacja (o statusie APPROVED) dla wybranego zasobu pokrywa się czasem z nowym wnioskiem, transakcja zostaje przerwana.
- **Godziny i dni pracy:** Obiekty typu "Sala Konferencyjna" zostały objęte dedykowanym filtrem: niemożliwa jest ich rezerwacja w soboty i niedziele, a także poza standardowymi godzinami biurowymi (08:00 - 18:00). Dla innych zasobów (np. Samochodów) ta reguła nie obowiązuje, umożliwiając wielodniowe wypożyczenia.
- **Blokada rezerwacji w przeszłości:** Każdy wniosek sprawdzany jest względem obecnej strefy czasowej serwera.

## 6. Prezentacja Danych (Generowanie Kalendarza)
Unikalną cechą projektu jest algorytm generowania interaktywnej siatki kalendarza bezpośrednio na serwerze (backend-side rendering). Moduł korzysta z dziedziczenia po wbudowanej klasie `calendar.HTMLCalendar` w Pythonie, dynamicznie wstrzykując powiązane z danym dniem wnioski do struktury HTML. 

## 7. Instrukcja Użytkowania

### 7.1. Uruchomienie aplikacji
Aplikacja spakowana jest do obrazu kontenerowego. Wymagane jest posiadanie zainstalowanego silnika Docker.
1. Otwórz terminal w katalogu z aplikacją.
2. Uruchom komendę: `docker compose up --build`.
3. Środowisko samodzielnie załaduje bazę i wygeneruje początkowe dane testowe.
4. Otwórz przeglądarkę i wejdź na adres: `http://localhost:8000`.

### 7.2. Cykl życia rezerwacji (Przypadek Użycia)
1. Pracownik loguje się do systemu i zgłasza chęć wynajmu w dedykowanym formularzu.
2. Wniosek trafia do bazy ze statusem "Oczekująca" (PENDING).
3. Pracownik, korzystając z kokpitu lub zakładki Kalendarz, może monitorować wniosek, lub samodzielnie go zablokować klikając "Anuluj".
4. Administrator loguje się do panelu zarządzania, przegląda wnioski i zmienia status wybranych z nich na "Zaakceptowane" (APPROVED).
5. Z chwilą zapisu, system "stempluje" wniosek imieniem administratora (Audit Log).
6. Administrator, pod koniec miesiąca, może skorzystać z dedykowanej akcji systemowej w panelu zarządzania, pobierając wszystkie wnioski w wybranym przedziale czasowym do pliku **CSV**.
