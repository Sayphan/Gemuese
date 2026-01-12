# GeMüSE

G - Generierungsscript  
e - einer  
M - Mittags-  
ü - Übersicht für  
S - Standort  
E - Erfurt  

## Beschreibung
Script um die Speisepläne der am Standort Erfurt verfügbaren Mittagsmöglichkeiten zu bündeln und gesammelt zur Verfügung zu stellen.

Hierzu werden die aktuellen Speisepläne für Melexis (Esseecke) und Sportklinik aus deren Websiten direkt gecrawled um das entsprechende PDF herunterzuladen.
Die Speisepläne der Gulaschkanone werden durch Rest-API Aufrufe ermittelt um auch hier die aktuelle PDF herunterzuladen bzw. ein entsprechende Ankündigung zu ermitteln, falls diese nicht gefunden werden konnten.
Anschließend werden diese PDFs "eingelesen" und mittels der erhaltenen Menüoptionen eine html-Seite aus einem definiertem Template genieriert.

Mittels Pipeline und eines definierten Schedules  (Mo-Fr 6 Uhr) wird die Durchführung automatisiert durchgeführt und anschließend auf Gitlab-Pages gehostet.

## Technik
Die eingesetzte Programmiersprache ist Python in Version 3. Desweiteren sind folgende weitere Pakete über PIP zu installieren (siehe auch requirements.txt):
- [Requests](https://pypi.org/project/requests/) : Zugriff auf Ressourcen aus dem WWW per Get-Request / API Zugriff bei der Gulaschkanone
- [beautifulsoup4](https://pypi.org/project/beautifulsoup4/) : Unterstützung beim parsen der html nach den Speiseplänen (pdf) 
- [pymupdf](https://pypi.org/project/PyMuPDF/) : Extraxtion der Texte aus dem pdf der Speisepläne
- [Jinja2](https://pypi.org/project/Jinja2/) : Generierung der Website aus einem definiertem Template und den ermittelten Menüs der Kantinen

## Kontakt
Bei Fragen / Problemen [@Markus Heine](https://ibkgit02.win.ibykus.de/mheine) per Teams/EMail kontaktieren.

## Authoren und Mitwirkende
- [@Markus Heine](https://ibkgit02.win.ibykus.de/mheine)
- [@Scott Zachariä](https://ibkgit02.win.ibykus.de/szachariae)
- [@Steve Lenz](https://ibkgit02.win.ibykus.de/slenz)
- [@Romeo Arnold](https://ibkgit02.win.ibykus.de/rarnold)
