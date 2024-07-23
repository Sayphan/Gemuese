from bs4 import BeautifulSoup
from requests import get as requestGet
from re import findall
from pymupdf import Document, Page, table
from datetime import date as Date, timedelta
from Data import Menue, TagesMenue, KantinenMenue, Uebersicht


class DataProvider(object):
    def __init__(self, date: Date = Date.today()) -> None:
        self._date = date

        self.wochenDict: dict[int, str] = {0: "Montag", 1: "Dienstag", 2: "Mittwoch", 3: "Donnerstag", 4: "Freitag"}
        self.urlDict: dict[str, str] = {}

    # region Basics
    def getKW(self) -> str:
        """Gibt die akuelle Kalenderwoche zurück"""
        # die Kalenderwochen müssen 2 stellig sein
        return format(self._date.isocalendar()[1], '02d')

    def getWeekStart(self) -> str:
        """Gibt das Datum des Montages der aktuellen KW zurück."""
        date = Date.today() - timedelta(days=Date.today().weekday())
        return date.strftime("%d.%m.%y")

    def getWeekEnd(self) -> str:
        """Gibt das Datum des Sonntages der aktuellen KW zurück."""
        date = Date.today() + timedelta(days=6-Date.today().weekday())
        return date.strftime("%d.%m.%y")

    def _getGulaschPropertys(self) -> tuple[str, list[str]]:
        """Gibt die Eigenschaften für die Gulaschkanone zurück."""
        url = 'https://gulaschkanone-erfurt.de/standorte-und-speiseplaene/'
        searchterms = [f'Sued-Ost-KW{self.getKW()}', '.pdf']

        return (url, searchterms)

    def _getMelexisPropertys(self) -> tuple[str, list[str]]:
        """Gibt die Eigenschaften für das Melexis zurück."""
        url = 'https://www.essecke-erfurt.de/mittagsverpflegung/essecke-melexis/'
        searchterms = [f'Speiseplan+{self.getKW()}', '.pdf']

        return (url, searchterms)

    def _getSportklinikPropertys(self) -> tuple[str, list[str]]:
        """Gibt die Eigenschaften für die Sportklinik zurück."""
        url = 'https://sportklinik-erfurt.de/klinik/'
        searchterms = [f'Kw{self.getKW()}', '.pdf']

        return (url, searchterms)

    def _replaceString(self, value: str) -> str:
        """Entfernt alle Leerzeichen und Zeilenumbrüche aus dem übergebenen String und gibt ihn zurück."""
        if not value:
            return value

        # entferne die Zeilenumbrüche
        value = value.replace("\n", " ")

        # entferne alle führenden "H " und "W " (Marker halbe Protion/Proteinreich Melexis)
        value = value.removeprefix("H ")
        value = value.removeprefix("W ")

        # solange wiederholen bis keine doppelten leerzeichen mehr gefunden werden
        while (True):
            value = value.replace("  ", " ")
            if value.find('  ') == -1:
                return value.strip()

    def _getEuroFromString(self, text: str) -> str:
        """Extrahiert den Euro-Wert aus dem übergebenen String und gibt ihn zurück."""
        if text:
            # finde alle float (separator = Komma) in string
            textValue: list[float] = findall(r"[-+]?(?:\d*\,*\d+)", text)
            # Wenn etwas gefunden worde, nimm den ersten Treffer
            if len(textValue) > 0:
                return f'{textValue[0]} €'
            else:
                return None
        else:
            return text
    # endregion

    # region collect
    def _checkAllInString(self, searchTerms: list[str], value: str) -> bool:
        '''Prüft ob alle Ausdrücke im zu durchsuchenden String vorhanden sind.'''
        for searchTerm in searchTerms:
            if searchTerm not in value:
                return False

        return True

    def _getFileAsBytes(self, cantina: str, url: str, suchNames: list[str]) -> bytes:
        '''
        Sucht einen Dateilink mittels des gegebenen Suchnamen von der gegebenen URL
        und lädt die Datei in einen Byte-String.
        '''
        # lädt die Website und formatieren die Antwort ...
        response = requestGet(url, timeout=5)
        soup = BeautifulSoup(response.content, "html.parser")

        # ... um Link-Elemente zu finden ...
        link_elements = soup.find_all('a')
        for link in link_elements:
            url_link = link['href']
            # ...die den Suchnamen im Text haben ...
            if self._checkAllInString(suchNames, url_link):
                # ... um die Datei des Links herunterzuladen
                self.urlDict[cantina] = url_link
                response = requestGet(url_link)
                # Prüfung ob die Datei korrekt geladen werden konnte
                if response.status_code != 200:
                    raise Exception(f'Beim Zugriff auf: {url}\r\n ist der folgende Fehler aufgetreten:\r\n \
                                    {response.status_code} - {response.reason}')

                return response.content

        # Wenn nichts gefunden worde, dann werfen wir eine Exception
        raise FileNotFoundError(f'Der Speiseplan konnte nicht von der Seite: {url} geladen werden.')

    def _getMenus(self, kantine: str, uebersicht: Uebersicht, datei: bytes) -> None:
        '''Öffnet die gegebene Datei und lädt alle gefundenen Menüs in die Übersicht. Gültig für Melexis/Sportklinik'''
        # Öffnen der Datei und aus der ersten Seite suchen wir alle Tabellen
        doc: Document = Document(stream=datei)
        page: Page = doc[0]
        tableFinder: table.TableFinder = page.find_tables()

        # wenn wir Tabellen gefunden haben, dann laden wir alle Informationen aus der ersten Tabelle
        if len(tableFinder.tables) > 0:
            tab: table = tableFinder[0]
            data: list[str | None] = tab.extract()

            # laden aller Preise aus der ersten Zeile der Tabelle
            preise: list[str] = [self._getEuroFromString(header_value) for header_value in data[0][1:]]

            for wochentag in range(0, 5):   # Mo bis Fr
                currentMenu = KantinenMenue(kantine, self.urlDict.get(kantine))
                # Erste Zeile ist Tabellenkopf und ab zweiter Zeile sind die Menüs der einzelnen Tage:
                data_array = data[wochentag + 1]
                counter = 0
                for value in data_array[1:]:    # erste Spalte ist der Tagesname, brauchen wir nicht
                    if preise[counter]:    # wenn ein Preis gefunden worde
                        currentMenu.append(Menue(self._replaceString(value), preise[counter]))
                    else:
                        currentMenu.append(Menue(self._replaceString(value), ""))
                    counter += 1

                tagesMenue = TagesMenue(self.wochenDict.get(wochentag),
                                        Date.today().weekday() == wochentag,
                                        currentMenu)
                uebersicht.appendTagesMenu(tagesMenue)

    def _getMenusGulaschMenues(self, kantine: str, uebersicht: Uebersicht, file: bytes) -> None:
        '''Öffnet die gegebene Datei und lädt alle gefundenen Menüs in die Übersicht. Gültig für Sportklinik'''
        # Öffnen der Datei und aus der ersten Seite suchen wir alle Tabellen
        doc: Document = Document(stream=file)
        page: Page = doc[0]

        # Finde alle Standartmenüs
        gulaschDefault: list[Menue] = []
        read: bool = False
        # lade den ganzen Text aus der Seite
        for text in page.get_text(option="text").split("\n"):
            # wenn täglich gefunden, markiere für Start des Lesens
            if "täglich" in text:
                read = True
            # wenn gefunden, dann brich Suche ab -> Wir haben alles
            elif "wechselnde Tagesgerichte" in text:
                break
            # solange lesen markiert, lese die Texte als Menüs
            elif read:
                gulaschDefault.append(Menue.createFromText(text))

        # Strategy ignoriert füllfarbe von Zellen zur Erkennung
        tableFinder: table.TableFinder = page.find_tables(vertical_strategy="lines_strict",
                                                          horizontal_strategy='lines_strict')

        # wenn wir Tabellen gefunden haben, dann laden wir alle Informationen aus der ersten Tabelle
        if len(tableFinder.tables) > 0:
            tab: table = tableFinder[0]
            data: list[str | None] = tab.extract()

            for wochentag in range(0, 5):   # Mo bis Fr
                currentMenu = KantinenMenue(kantine, self.urlDict.get(kantine))
                # füge alle Standartmenüs hinzu
                currentMenu.extend(gulaschDefault)
                # wdh. für jede Datenzeile -> erste Zeile ist Überschrift mit Wochentagen (links nach rechts)
                for dataRow in data[1:]:    # start mit 2. Zeile
                    # Extrahiere den Eintrag aus der Spalte für den entsprechenden Wochentag
                    text = self._replaceString(dataRow[wochentag])
                    # wir wollen keine Leereinträge -> Skip
                    # 'Scan mich: kann entstehen, wenn er den QR Code als Zelle interpretiert
                    if not text or 'scan mich:' in str.lower(text):
                        continue
                    # Sonderfallbehandlung für chili con carne
                    elif text[-1] == '~' or (text[-1] == '€' and len(text) > 6):
                        # ermittle den Preis aus dem String
                        euro = self._getEuroFromString(text)
                        # ermittle den eigentlichen Namen aus dem String
                        menu = text.rstrip("0123456789,€~: ")
                        currentMenu.append(Menue(menu, euro))
                    # Wenn der Text auf € endet, ist es der Preis für das Menü aus der vorherigen Zeile
                    elif text[-1] == '€':
                        currentMenu.replaceLastCost(text)
                    # ansonsten ist es das Menü selber
                    else:
                        currentMenu.append(Menue(text, ""))

                tagesMenue = TagesMenue(self.wochenDict.get(wochentag),
                                        Date.today().weekday() == wochentag,
                                        currentMenu)
                uebersicht.appendTagesMenu(tagesMenue)

    def _createEmptyMenu(self, cantina: str, uebersicht: Uebersicht, text: str) -> None:
        for day in self.wochenDict.keys():
            currentMenu = KantinenMenue(cantina, "")
            currentMenu.append(Menue(self._replaceString(text), ""))

            tagesMenue = TagesMenue(self.wochenDict.get(day),
                                    Date.today().weekday() == day,
                                    currentMenu)

            uebersicht.appendTagesMenu(tagesMenue)

    def collectMenues(self) -> Uebersicht:
        '''Lädt alle Menüs und gibt diese als Übersicht zurück.'''
        uebersicht = Uebersicht()

        for name, getProps, getMenues in [('Melexis', self._getMelexisPropertys, self._getMenus),
                                          ('Sportklinik', self._getSportklinikPropertys, self._getMenus),
                                          ('Gulaschkanone', self._getGulaschPropertys,  self._getMenusGulaschMenues)]:
            try:
                url, searchterms = getProps()
                getMenues(name, uebersicht, self._getFileAsBytes(name, url, searchterms))
            except Exception as Ex:
                # erzeuge ein neues leeres Menü
                self._createEmptyMenu(name, uebersicht, "Es konnte kein Speiseplan gefunden werden.")
                uebersicht.appendError(f'{name}: {str(Ex)}')

        return uebersicht
# endregion
