from .BaseMenuLoader import BaseMenuLoader
from typing import override


class MelexisMenuLoader(BaseMenuLoader):
    def __init__(self, kw: str):
        super().__init__(kw, "Melexis")

    @override
    def _getProperties(self) -> tuple[str, list[str]]:
        ''' Gibt die Eigenschaften für die Kantine zurück'''
        url = 'https://www.essecke-erfurt.de/mittagsverpflegung/essecke-melexis/'

        # Melexis nutzt kein KW sondern zählt die Wochen manuell hoch ???
        kw = format(int(self._kw) - 1, '02d')
        searchterms = [f'Speiseplan+{kw}', '.pdf']

        return (url, searchterms)
