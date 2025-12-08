from .BaseMenuLoader import BaseMenuLoader
from typing import override
from Data import Menue, TagesMenue, KantinenMenue, Uebersicht
from pymupdf import Document, Page, table

QRCODETEXT = "scan mich"


class GulaschkanoneMenuLoader(BaseMenuLoader):
    def __init__(self, kw: str):
        super().__init__(kw, "Gulaschkanone")

    @override
    def _getProperties(self) -> tuple[str, list[str]]:
        ''' Gibt die Eigenschaften für die Kantine zurück'''
        url = 'https://gulaschkanone-erfurt.de/standorte-und-speiseplaene/'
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
