from .BaseMenuLoader import BaseMenuLoader
from typing import override


class SportklinikMenuLoader(BaseMenuLoader):
    def __init__(self, kw: str):
        super().__init__(kw, "Sportklinik")

    @override
    def _getProperties(self) -> tuple[str, list[str]]:
        ''' Gibt die Eigenschaften für die Kantine zurück'''
        url = 'https://sportklinik-erfurt.de/klinik/'
        searchterms = ['Kw', f'-{self.kw}', '.pdf']

        return (url, searchterms)
