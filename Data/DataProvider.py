from datetime import date as Date, timedelta
from Data import Uebersicht
from .BaseMenuLoader import BaseMenuLoader
from .MelexisMenuLoader import MelexisMenuLoader
from .SportklinikMenuLoader import SportklinikMenuLoader
from .GulaschkanoneMenuLoader import GulaschkanoneMenuLoader


class DataProvider(object):
    def __init__(self, date: Date = Date.today()) -> None:
        self._date = date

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
    # endregion

    def collectMenues(self) -> Uebersicht:
        '''Lädt alle Menüs und gibt diese als Übersicht zurück.'''
        uebersicht = Uebersicht()

        for loaderClass in [MelexisMenuLoader, SportklinikMenuLoader, GulaschkanoneMenuLoader]:
            loaderInstance: BaseMenuLoader = loaderClass(self.getKW())
            loaderInstance.getMenus(uebersicht)

        return uebersicht
