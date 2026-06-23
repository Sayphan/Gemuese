from abc import abstractmethod, ABCMeta
from re import findall
from bs4 import BeautifulSoup
from requests import get as requestGet
from pymupdf import Document, Page, table
from Data import Menue, TagesMenue, KantinenMenue, Uebersicht


class AnnouncementInfoException(Exception):
    def __init__(self, *args):
        super().__init__(*args)


class BaseMenuLoader(metaclass=ABCMeta):
    def __init__(self, kw: str, kantine: str):
        self.wochenDict: dict[int, str] = {0: "Montag", 1: "Dienstag", 2: "Mittwoch", 3: "Donnerstag", 4: "Freitag"}
        self._url: str = ""
        self._kw = kw
        self._kantine = kantine

    @abstractmethod
    def _getProperties(self) -> tuple[str, list[str]]:
        ''' Gibt die Eigenschaften für die Kantine zurück'''
        pass

    @property
    def pdfURL(self):
        """URL zum PDF mit der Mittagsübersicht"""
        return self._url

    @pdfURL.setter
    def pdfURL(self, value: str):
        self._url = value

    @property
    def kw(self) -> str:
        """Aktuelle KW"""
        return self._kw

    @property
    def kantine(self) -> str:
        """Kantinenname"""
        return self._kantine

    @property
    def freietage(self) -> list[str]:
        '''Liste an Bezeichnungen für freie Tage'''
        return ["geschlossen", "tag der deutschen einheit", "feiertag", "ruhetag", "neujahr",
                "karfreitag", "ostermontag", "tag der arbeit", "christi himmelfahrt",
                "pfingstmontag", "weltkindertag", "reformationstag", "weihnachten",
                "2. weihnachtsfeiertag", "zweiter weihnachtsfeiertag", "heiligabend",
                "erster weihnachtsfeiertag", "erster weihnachtsfeiertag", "silvester"]

    # region helper
    def _checkAllInString(self, searchTerms: list[str], value: str) -> bool:
        '''Prüft ob alle Ausdrücke im zu durchsuchenden String vorhanden sind.'''
        # nur den Dateinamen !!
        value = value.split('/').pop()

        for searchTerm in searchTerms:
            if searchTerm.lower() not in value.lower():
                return False

        return True

    def _replaceString(self, value: str) -> str:
        '''Entfernt alle Leerzeichen und Zeilenumbrüche aus dem übergebenen String und gibt ihn zurück.'''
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

    def isFreierTag(self, value: str) -> bool:
        """prüfe ob der übergebene Text für einen freien Tag steht"""
        for freierTag in self.freietage:
            if freierTag in value.lower():
                return True
        return False
    # endregion

    # region getMenues
    def _getFileAsBytes(self) -> bytes:
        '''
        Sucht einen Dateilink mittels des gegebenen Suchnamen von der gegebenen URL
        und lädt die Datei in einen Byte-String.
        '''
        url, searchNames = self._getProperties()

        # lädt die Website und formatieren die Antwort ...
        response = requestGet(url, timeout=5)
        soup = BeautifulSoup(response.content, "html.parser")

        # ... um Link-Elemente zu finden ...
        link_elements = soup.find_all('a')
        for link in link_elements:
            url_link = link['href']
            # ...die den Suchnamen im Text haben ...
            if self._checkAllInString(searchNames, url_link):
                # ... um die Datei des Links herunterzuladen
                self.pdfURL = url_link
                response = requestGet(url_link)
                # Prüfung ob die Datei korrekt geladen werden konnte
                if response.status_code != 200:
                    raise Exception(f'Beim Zugriff auf: {url}\r\n ist der folgende Fehler aufgetreten:\r\n \
                                    {response.status_code} - {response.reason}')

                return response.content

        # Wenn nichts gefunden worde, dann werfen wir eine Exception
        raise FileNotFoundError(f'Der Speiseplan konnte nicht von der Seite: {url} geladen werden.')

    def _createEmptyMenu(self, uebersicht: Uebersicht, text: str) -> None:
        for day in self.wochenDict.keys():
            currentMenu = KantinenMenue(self.kantine, "")
            currentMenu.append(Menue(self._replaceString(text), ""))

            tagesMenue = TagesMenue(self.wochenDict.get(day), currentMenu)

            uebersicht.appendTagesMenu(tagesMenue)

    def getMenus(self, uebersicht: Uebersicht) -> None:
        '''Öffnet die gegebene Datei und lädt alle gefundenen Menüs in die Übersicht.'''
        try:
            self._loadMenus(uebersicht)
        except AnnouncementInfoException as Ex:
            # wir erzeugen das Announcement als Eintrag, wird hoffendlich Aussagekräftig sein
            self._createEmptyMenu(uebersicht, str(Ex))
        except Exception as Ex:
            # erzeuge ein neues leeres Menü
            self._createEmptyMenu(uebersicht, "Es konnte kein Speiseplan gefunden werden.")
            uebersicht.appendError(f'{self.kantine}: {str(Ex)}')

    def _loadMenus(self, uebersicht: Uebersicht) -> None:
        datei = self._getFileAsBytes()
        doc: Document = Document(stream=datei)
        page: Page = doc[0]
        tableFinder: table.TableFinder = page.find_tables(vertical_strategy="lines_strict",
                                                          horizontal_strategy='lines_strict')

        # wenn wir Tabellen gefunden haben, dann laden wir alle Informationen aus der ersten Tabelle
        if len(tableFinder.tables) > 0:
            tab: table = tableFinder[0]
            data: list[str | None] = tab.extract()

            # laden aller Preise aus der ersten Zeile der Tabelle
            preise: list[str] = [self._getEuroFromString(header_value) for header_value in data[0][1:]]

            for wochentag in range(0, 5):   # Mo bis Fr
                currentMenu = KantinenMenue(self.kantine, self.pdfURL)
                # Erste Zeile ist Tabellenkopf und ab zweiter Zeile sind die Menüs der einzelnen Tage:
                data_array = data[wochentag + 1]
                counter = 0
                for value in data_array[1:]:    # erste Spalte ist der Tagesname, brauchen wir nicht
                    if self.isFreierTag(value):
                        currentMenu.append(Menue(self._replaceString(value), ""))
                        break  # wenn freier Tag, dann können wir bereits abbrechen
                    elif preise[counter]:    # wenn ein Preis gefunden worde
                        currentMenu.append(Menue(self._replaceString(value), preise[counter]))
                    else:
                        currentMenu.append(Menue(self._replaceString(value), ""))
                    counter += 1

                tagesMenue = TagesMenue(self.wochenDict.get(wochentag), currentMenu)
                uebersicht.appendTagesMenu(tagesMenue)
        else:
            self._createEmptyMenu(uebersicht, "Es konnte keine Tagesübersicht gefunden werden.")
    # endregion
