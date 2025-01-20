from .BaseMenuLoader import BaseMenuLoader
from typing import override


class MelexisMenuLoader(BaseMenuLoader):
    def __init__(self, kw: str):
        super().__init__(kw, "Melexis")

    @override
    def _getProperties(self) -> tuple[str, list[str]]:
        ''' Gibt die Eigenschaften für die Kantine zurück'''
        url = 'https://www.essecke-erfurt.de/mittagsverpflegung/essecke-melexis/'

        searchterms = [f'Speiseplan+{self.kw}', '.pdf']

        return (url, searchterms)
