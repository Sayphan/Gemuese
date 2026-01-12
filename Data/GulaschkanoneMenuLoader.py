from .BaseMenuLoader import BaseMenuLoader, AnnouncementInfoException
from typing import override
from Data import Menue, TagesMenue, KantinenMenue, Uebersicht
from pymupdf import Document, Page, table
from requests import get as requestGet
from datetime import date

QRCODETEXT = "scan mich"


class GulaschkanoneMenuLoader(BaseMenuLoader):
    def __init__(self, kw: str):
        super().__init__(kw, "Gulaschkanone")

    @override
    def _getProperties(self) -> tuple[str, list[str]]:
        ''' Gibt die Eigenschaften für die Kantine zurück'''
        url = 'https://gulaschkanone-erfurt.de/standorte/'
        searchterms = [f'Sued-Ost-KW{self.kw}', '.pdf']

        return (url, searchterms)

    def _getDefaultMenus(self, page: Document) -> list[Menue]:
        '''Finde alle Standartmenüs'''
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
            elif QRCODETEXT in str.lower(text):
                continue  # kann vorkommen, wenn der QR-Text oberhalb der Tabelle vorkommt
            # solange lesen markiert, lese die Texte als Menüs
            elif len(text) < 5:
                # kein echtes Gericht, wahrscheinlich Emoji
                continue
            elif read:
                gulaschDefault.append(Menue.createFromText(text))

        return gulaschDefault

    def _loopUpJSON(self, dataJSON: list, lookupKey: str, lookupValue: str, targetKey: str, firstOnly: bool = False) -> str:
        """Sucht in der JSON einen Eintrag mit lookupKey==lookupValue
        und gibt für diesen dann den Wert des targetKey zurück"""

        if isinstance(dataJSON, list):
            for item in dataJSON:
                if firstOnly:
                    return item.get(targetKey, '')
                else:
                    if isinstance(item, dict):
                        item: dict
                        if item.get(lookupKey, '').lower() == lookupValue.lower():
                            return item.get(targetKey, '')

        return ''

    @override
    def _getFileAsBytes(self) -> bytes:
        '''
        Die HTML ist nicht mehr statisch sondern lädt per js alle Komponenten dynamisch
        mittels API Calls (JSON) nach und baut so die HTML auf.

        Abfragen der der API nach Locations um anschließend die URL zur PDF aus einem weiteren API-Call zu ermitteln.

        Bei vorhandener URL wird File wie gewohnt als bytes heruntergeladen und zurück gegeben
        '''

        url = 'https://vqwhiwawxkwavfjezzzr.supabase.co/rest/v1/'
        apikey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.'\
            + 'eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZxd2hpd2F3eGt3YXZmamV6enpyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjU0NzcxMDYsImV4cCI6MjA4MTA1MzEwNn0'\
            + '.Kyv-kjy_SAOqVvzkIO-OXTG-xdWRjGpixnJn7G9sccA'
        headers = {"apikey": apikey}

        # wir laden uns alle Informationen über Locations herunter
        payload = {'select': 'id,name,address,hours', 'is_active': 'eq.true', 'order': 'sort_order.asc'}
        response = requestGet(url+'locations', timeout=5, headers=headers, params=payload)
        if response.status_code != 200:
            raise FileNotFoundError(f'Die Locations konnten nicht von der API {url} ausgelesen werden.')

        # wir müssen die ID vom Standort hier vor ort suchen
        locationId = self._loopUpJSON(response.json(), 'name', 'süd-ost', 'id')

        # wir laden uns alle Informationen der Speisepläne herunter
        payload = {'select': '*', 'year': f'eq.{date.today().year}', 'week_number': f'eq.{int(self.kw)}',
                   'is_active': 'eq.true'}
        response = requestGet(url+'weekly_menus', timeout=5, params=payload, headers=headers)
        if response.status_code != 200:
            raise FileNotFoundError(f'Die Speisepläne konnten nicht von der API {url} ausgelesen werden.')

        # wir suchen die URL zum Speiseplan des Vorort-Standortes
        url_link = self._loopUpJSON(response.json(), 'location_id', locationId, 'pdf_url')
        if url_link == '':
            # wenn nichts gefunden, dann schauen wir mal ob es eine Ankündigung gibt
            payload = {'select': '*', 'is_active': 'eq.true', 'limit': f'{1}'}
            response = requestGet(url+'announcements', timeout=5, params=payload, headers=headers)
            if response.status_code == 200:
                text = self._loopUpJSON(response.json(), '', '', 'message_text', True)
                if text != '':
                    # es gibt ein Announcement --> leiten wir das weiter
                    raise AnnouncementInfoException(text)

            # Wenn nichts gefunden wurde, dann werfen wir eine Exception
            raise FileNotFoundError(f'Der Speiseplan konnte nicht von der URL: {url} geladen werden.')

        # jetzt haben wir die URL und können runter laden
        self.pdfURL = url_link
        response = requestGet(url_link)
        # Prüfung ob die Datei korrekt geladen werden konnte
        if response.status_code != 200:
            raise Exception(f'Beim Zugriff auf: {url}\r\n ist der folgende Fehler aufgetreten:\r\n \
                            {response.status_code} - {response.reason}')

        return response.content

    @override
    def _loadMenus(self, uebersicht: Uebersicht) -> None:
        '''Öffnet die gegebene Datei und lädt alle gefundenen Menüs in die Übersicht.'''
        # Öffnen der Datei und aus der ersten Seite suchen wir alle Tabellen
        datei = self._getFileAsBytes()
        doc: Document = Document(stream=datei)
        page: Page = doc[0]

        # Finde alle Standartmenüs
        gulaschDefault: list[Menue] = self._getDefaultMenus(page)

        # Strategy ignoriert füllfarbe von Zellen zur Erkennung
        tableFinder: table.TableFinder = page.find_tables(vertical_strategy="lines_strict",
                                                          horizontal_strategy='lines_strict')

        # wenn wir Tabellen gefunden haben, dann laden wir alle Informationen aus der ersten Tabelle
        if len(tableFinder.tables) > 0:
            tab: table = tableFinder[0]
            data: list[str | None] = tab.extract()

            for wochentag in range(0, 5):   # Mo bis Fr
                currentMenu = KantinenMenue(self.kantine, self.pdfURL)

                # füge alle Standartmenüs hinzu wenn kein Feier/Ruhetag
                firstCellValue: str | None = data[1][wochentag]
                freierTag = self.isFreierTag(firstCellValue)
                if not (firstCellValue is None or freierTag):
                    currentMenu.extend(gulaschDefault)

                # wdh. für jede Datenzeile -> erste Zeile ist Überschrift mit Wochentagen (links nach rechts)
                for dataRow in data[1:]:    # start mit 2. Zeile
                    # Extrahiere den Eintrag aus der Spalte für den entsprechenden Wochentag
                    text = self._replaceString(dataRow[wochentag])

                    # ermittle den Preis aus dem String
                    euro = self._getEuroFromString(text)

                    if freierTag:
                        currentMenu.append(Menue(firstCellValue, ""))
                        break  # wir sind hier fertig
                    # wir wollen keine Leereinträge -> Skip
                    # 'Scan mich: kann entstehen, wenn er den QR Code als Zelle interpretiert
                    elif not text or QRCODETEXT in str.lower(text):
                        continue
                    # Sonderfallbehandlung für bspw chili con carne
                    elif euro is not None and not text[0].isnumeric():
                        # ermittle den eigentlichen Namen aus dem String (Den Betrag und den € entfernen)
                        menu = text.replace(euro.rstrip('€ '), '')
                        menu = menu.replace('€', '')
                        currentMenu.append(Menue(menu, euro))
                    # Wenn der Text auf € endet, ist es der Preis für das Menü aus der vorherigen Zeile
                    elif text[-1] == '€':
                        currentMenu.replaceLastCost(text)
                    # ansonsten ist es das Menü selber
                    else:
                        currentMenu.append(Menue(text, ""))

                tagesMenue = TagesMenue(self.wochenDict.get(wochentag), currentMenu)
                uebersicht.appendTagesMenu(tagesMenue)
        else:
            self._createEmptyMenu(uebersicht, "Es konnte keine Tagesübersicht gefunden werden.")
