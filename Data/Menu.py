from re import findall


class Menue(object):
    """Datenobjekt, welches ein Menü und dessen Preis enthält."""
    def __init__(self, menu: str, preis: str):
        # erster Buchstabe immer Groß
        if len(menu) > 1:
            self._menu = menu[0].upper() + menu[1:]
        else:
            self._menu = menu

        self._preis = preis

    @property
    def menu(self) -> str:
        return self._menu

    @property
    def preis(self) -> str:
        return self._preis

    @preis.setter
    def preis(self, value: str) -> None:
        self._preis = value

    @classmethod
    def createFromText(cls, text: str) -> 'Menue':
        menues: list[str] = []
        preise: list[str] = []

        for string in text.strip().split(") "):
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
        self._kantine = kantine
        self._url = url
        self._menues: list[Menue] = []

    @property
    def kantine(self) -> str:
        return self._kantine

    @property
    def url(self) -> str:
        return self._url

    @property
    def menues(self) -> list[Menue]:
        return self._menues

    def append(self, menue: Menue) -> None:
        """Fügt ein Menü hinzu."""
        self._menues.append(menue)

    def extend(self, menues: list[Menue]) -> None:
        self._menues.extend(menues)

    def replaceLastCost(self, preis: str) -> None:
        """Ersetzt den Preis in dem letzten Menü"""
        if len(self._menues) < 1:
            raise Exception("Preis des letzten Menüs kann nicht ersetzt werden.")

        item = self._menues[-1]
        item.preis = preis

    def __len__(self) -> int:
        return len(self._menues)


class TagesMenue(object):
    """Datenobjekt, welches alle Menüs des Tages enthält."""
    def __init__(self, Tag: str, kantinenMenu: KantinenMenue):
        self._tag = Tag
        self._kantinenMenues: list[KantinenMenue] = [kantinenMenu]

    @property
    def tag(self) -> str:
        return self._tag

    @property
    def kantinenMenues(self) -> list[KantinenMenue]:
        return self._kantinenMenues

    def append(self, KantinenMenu: KantinenMenue) -> None:
        """Fügt ein KantinenMenü hinzu."""
        self._kantinenMenues.append(KantinenMenu)

    def __eq__(self, other) -> bool:
        '''Prüfung auf Gleichheit der Klasse'''
        if isinstance(other, TagesMenue):
            return self.tag == other.tag
        else:
            return False


class Uebersicht(object):
    """Datenobjekt, welches alle Menüs und die aufgetretenen Fehler beinhaltet."""
    def __init__(self):
        self._allMenues: list[TagesMenue] = []
        self._allErrors: list[str] = []

    @property
    def allMenues(self) -> list[TagesMenue]:
        return self._allMenues

    @property
    def allErrors(self) -> list[str]:
        return self._allErrors

    def appendTagesMenu(self, tagesMenue: TagesMenue) -> None:
        """Fügt ein Tagesmenü dem entsprechenden Tag der Übersicht hinzu."""
        # ermittelt, ob es schon Einträge für den Tag gib
        item = next((menu for menu in self._allMenues if menu == tagesMenue), None)

        if item is None:
            self._allMenues.append(tagesMenue)
        else:
            item.append(tagesMenue.kantinenMenues.pop())

    def appendError(self, error: str) -> None:
        """Fügt einen Fehlerstring der Übersicht hinzu."""
        self._allErrors.append(error)
