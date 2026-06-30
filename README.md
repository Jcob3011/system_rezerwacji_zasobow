# Dokumentacja Projektu: System Rezerwacji Zasobów

## 1. Temat Projektu
System rezerwacji wewnętrznych zasobów firmowych. 
Celem projektu jest stworzenie platformy umożliwiającej zarządzanie dostępnością i rezerwacją różnego rodzaju zasobów (m.in. sal konferencyjnych, pojazdów służbowych oraz sprzętu IT) przez pracowników firmy.

## 2. Założenia i Architektura (MVP)
Aplikacja została zaprojektowana w architekturze klient-serwer jako Minimum Viable Product (MVP), ze szczególnym naciskiem na integralność danych i logikę po stronie serwera (backend).

### Główne mechanizmy biznesowe:
* **Role-Based Access Control (RBAC):** Podział na role (Pracownik, Administrator) z odpowiednim systemem uprawnień oraz automatycznym routingiem po uwierzytelnieniu.
* **Logika Domenowa (Domain Logic):**
  * Bezwzględna walidacja zapobiegająca konfliktom czasowym (pokrywaniu się) zarezerwowanych obiektów.
  * Implementacja reguł dostępu dla poszczególnych kategorii (np. wymuszenie rezerwacji sal konferencyjnych wyłącznie w dni robocze oraz w godzinach pracy od 08:00 do 18:00).
* **Ślad Rewizyjny (Audit Log):** Śledzenie decyzji administracyjnych. W systemie trwale zapisywana jest informacja o tym, który administrator rozpatrzył dany wniosek oraz w jakim czasie.

## 3. Wykorzystane Technologie
Projekt został oparty o sprawdzony i stabilny stos technologiczny, z celowym wykluczeniem złożonych frameworków warstwy prezentacji na rzecz szybszego dostarczenia krytycznej logiki backendowej:
* **Backend:** Python + Django (zastosowanie wzorca architektonicznego MVT oraz Class-Based Views).
* **Baza Danych:** PostgreSQL.
* **Frontend:** Szablony Django (HTML) wspomagane biblioteką CSS Tailwind dla zapewnienia responsywności i czytelności interfejsu. Własny silnik generowania kalendarza oparty w 100% o natywnego Pythona (`calendar.HTMLCalendar`).
* **Zarządzanie:** Wbudowany moduł Django Admin rozbudowany o interfejs `django-jazzmin` dla profesjonalnego środowiska zarządzania danymi.
* **Infrastruktura:** Docker i Docker Compose w celu pełnej standaryzacji środowiska uruchomieniowego.

## 4. Wybrane Rozwiązania Techniczne i Ich Uzasadnienie
* **Brak oddzielnego API oraz SPA:** Zastosowanie klasycznego renderowania po stronie serwera (SSR) znacząco przyspieszyło proces developmentu i zapewniło wysoką stabilność rozwiązania bez konieczności utrzymywania dodatkowej warstwy abstrakcji.
* **Generowanie Kalendarza z poziomu Backend'u:** Zamiast importowania ciężkich bibliotek skryptowych (typu FullCalendar.js), kalendarz widoczny w panelu pracownika jest od podstaw budowany i parsowany przez wbudowane biblioteki Pythona, co zmniejsza narzut na przeglądarkę klienta.
* **Akcje Administracyjne (Custom Actions):** Z poziomu panelu zarządzania zaimplementowano funkcjonalność masowego eksportu danych rezerwacyjnych do formatu CSV w celu wsparcia narzędzi raportowania (jak Excel).
* **Miękka Dostępność (is_active):** Zamiast permanentnego usuwania zepsutych/niedostępnych urządzeń z bazy, wprowadzono flagę aktywności (`boolean`). Administrator z poziomu panelu może w ułamku sekundy wyłączyć widoczność sprzętu dla pracowników zachowując ciągłość ewidencji (historii).
* **Hermetyzacja Walidacji (Clean):** Model danych korzysta z natywnych mechanizmów Django (metoda `clean()` w modelu bazodanowym) by przenieść ciężar sprawdzania kolizji dat oraz reguł biznesowych bezpośrednio do ORM (Object-Relational Mapping). W ten sposób na poziomie samej bazy uniemożliwiono rejestrację błędnych danych.

---

## 5. Instrukcja Uruchomienia i Testowania

Wdrożenie projektu zautomatyzowano przy użyciu konteneryzacji (Docker).

### 5.1. Uruchomienie środowiska
W głównym katalogu projektu uruchom w terminalu polecenie:
```bash
docker compose up --build
```
Proces ten samodzielnie pobierze zależności, zainicjuje bazę PostgreSQL, wykona schematy danych (migracje) oraz uruchomi skrypt `setup_test_data.py`, który wstrzyknie do bazy zestaw testowych zasobów oraz kont użytkowników.

### 5.2. Dane autoryzacyjne
Aplikacja po zbudowaniu obrazu dostępna jest pod adresem: http://localhost:8000

* **Konto Administratora** (Dostęp do panelu zarządzania):
  * Login: `admin`
  * Hasło: `admin123`
* **Konto Pracownika** (Dostęp do pulpitu i kalendarza):
  * Login: `pracownik`
  * Hasło: `pracownik123`

*(Strona domyślna podsiada wbudowany mechanizm rozpoznawania ról i automatycznego przekierowywania profilu po uwierzytelnieniu).*

### 5.3. Zakończenie pracy i resetowanie bazy
Aby wyłączyć kontener wduś `CTRL+C`. 
Aby wyłączyć serwer i **całkowicie usunąć wygenerowane dane z bazy** (tzw. "twardy reset" środowiska do stanu początkowego z nowymi rekordami testowymi), wykonaj:
```bash
docker compose down -v
```
