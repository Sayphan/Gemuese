class Menue(object):
    """Datenobjekt, welches ein Menü und dessen Preis enthält."""
    def __init__(self, menu: str, preis: str):
        self.menu = menu
        self.preis = preis


class KantinenMenue(object):
    """Datenobjekt, welches alle Menüs für eine Kantine enthält."""
    def __init__(self, kantine: str, url: str):
        self.kantine = kantine
        self.url = url
        self.menues: list[Menue] = []

    def append(self, menue: Menue) -> None:
        """Fügt ein Menü hinzu."""
        self.menues.append(menue)

    def replaceLastCost(self, preis: str) -> None:
        """Ersetzt den Preis in dem letzten Menü"""
        if len(self.menues) < 1:
            raise Exception("Preis des letzten Menüs kann nicht ersetzt werden.")

        item = self.menues[-1]
        item.preis = preis

    def __len__(self) -> int:
        return len(self.menues)


class TagesMenue(object):
    """Datenobjekt, welches alle Menüs des Tages enthält."""
    def __init__(self, Tag: str, enabled: bool, kantinenMenu: KantinenMenue):
        self.tag = Tag
        self.enabled = enabled
        self.kantinenMenues: list[KantinenMenue] = [kantinenMenu]

    def append(self, KantinenMenu: KantinenMenue) -> None:
        """Fügt ein KantinenMenü hinzu."""
        self.kantinenMenues.append(KantinenMenu)

    def __eq__(self, other) -> bool:
        '''Prüfung auf Gleichheit der Klasse'''
        if isinstance(other, TagesMenue):
            return self.tag == other.tag
        else:
            return False


class Uebersicht(object):
    """Datenobjekt, welches alle Menüs und die aufgetretenen Fehler beinhaltet."""
    def __init__(self):
        self.allMenues: list[TagesMenue] = []
        self.allErrors: list[str] = []

    def appendTagesMenu(self, tagesMenue: TagesMenue) -> None:
        """Fügt ein Tagesmenü dem entsprechenden Tag der Übersicht hinzu."""
        # ermittelt, ob es schon Einträge für den Tag gib
        item = next((menu for menu in self.allMenues if menu == tagesMenue), None)

        if item is None:
            self.allMenues.append(tagesMenue)
        else:
            item.append(tagesMenue.kantinenMenues.pop())

    def appendError(self, error: str) -> None:
        """Fügt einen Fehlerstring der Übersicht hinzu."""
        self.allErrors.append(error)
