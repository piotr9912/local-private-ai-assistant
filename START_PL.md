# Folio na Windows 11

## Pierwsze uruchomienie

1. Rozpakuj ZIP przez „Wyodrębnij wszystkie”. Wejdź do folderu local-private-ai-assistant.
2. Kliknij dwa razy start_windows.bat. Potrzebujesz Pythona 3.12–3.14 z poleceniem py. Pierwsze uruchomienie pobiera biblioteki.
3. Zostaw okno terminala otwarte. Jeżeli przeglądarka nie otworzy się automatycznie, skopiuj adres http://127.0.0.1 z numerem portu z terminala.
4. Kliknij „Wczytaj 3 przykłady”, a następnie „Potwierdzenia FX”. Odszukaj 15:30 CET w wierszu 3. To fikcyjna procedura do testowania.
5. Przyciskiem „Dodaj dokument” możesz wczytać PDF z tekstem, TXT lub MD. Używaj zaufanych, fikcyjnych materiałów. Baza na dysku nie jest szyfrowana. Nie wczytuj dokumentów pracodawcy ani danych klientów.
6. Zakończ pracę przez Ctrl+C w terminalu. Dokumenty pozostaną w bazie %USERPROFILE%\.folio20\library.sqlite. Krzyżyk przy dokumencie usuwa jego kopię z biblioteki po potwierdzeniu.

## Dodanie lokalnej AI

Pobierz Ollamę ze strony https://ollama.com/download/windows i uruchom ją. Jeśli chcesz wyłączyć funkcje chmurowe Ollamy, w PowerShell wpisz poniższe polecenie, a następnie całkowicie zamknij Ollamę z zasobnika i uruchom ją ponownie.

```powershell
setx OLLAMA_NO_CLOUD 1
```

W nowym oknie PowerShell wykonaj kolejno poniższe polecenia. Pobieranie modeli wymaga internetu i kilku GB wolnego miejsca.

```powershell
ollama pull qwen2.5:3b
ollama pull embeddinggemma
ollama list
```

Wróć do Folio. Wybierz „Wszystkie dokumenty”, zmień „Wyszukiwanie” na „Lokalne AI” i kliknij „Potwierdzenia FX”. Pierwsze pytanie może potrwać dłużej, bo program tworzy wektory fragmentów. Sprawdź odsyłacze w nawiasach kwadratowych. Model może się pomylić.

Jeżeli AI nie odpowiada, sprawdź, czy Ollama jest uruchomiona i czy oba modele widnieją w ollama list. Zwykłe wyszukiwanie działa również bez Ollamy.

## Test w VS Code

Po pierwszym uruchomieniu otwórz folder projektu w VS Code. W terminalu PowerShell uruchom testy bez modelu, a po instalacji Ollamy również próbę z rzeczywistym modelem.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe -m tests.live
```

## Ćwiczenie z Pythona

Otwórz folio/engine.py i znajdź słownik DEMO. Dopisz własną fikcyjną procedurę z nazwą kończącą się na .md. Uruchom program ponownie i kliknij „Wczytaj 3 przykłady”. Sprawdź, czy pojawił się czwarty plik. Potem zmień podpis przycisku w folio/web/index.html.
