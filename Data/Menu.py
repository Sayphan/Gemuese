from re import findall


class Menue(object):
    """Datenobjekt, welches ein Menü und dessen Preis enthält."""
    def __init__(self, menu: str, preis: str):
        # erster Buchstabe immer Groß
        if len(menu) > 1:
            self.menu = menu[0].upper() + menu[1:]
        else:
            self.menu = menu

        self.preis = preis

    @classmethod
    def createFromText(cls, text: str) -> 'Menue':
        menues: list[str] = []
        preise: list[str] = []

        for string in text.split(") "):
            # finde den Preis aus Teilstring
            preis_value: list[float] = findall(r"[-+]?(?:\d*\,*\d+)", string)
            if len(preis_value) > 0:
                preise.append(f'{preis_value[0]} €')

            # entferne Preise, Klammerm am Ende und ein eventuell vorkommendes "oder"
            string = string.rstrip('0123456789,€() ')
            string = string.removeprefix('oder ')
            menues.append(string)

        return cls(' / '.join(menues), ' / '.join(preise))


class KantinenMenue(object):
    """Datenobjekt, welches alle Menüs für eine Kantine enthält."""
    def __init__(self, kantine: str, url: str):
        self.kantine = kantine
        self.url = url
        self.menues: list[Menue] = []

    def append(self, menue: Menue) -> None:
        """Fügt ein Menü hinzu."""
        self.menues.append(menue)

    def extend(self, menues: list[Menue]) -> None:
        self.menues.extend(menues)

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
