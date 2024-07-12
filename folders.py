from os import path, makedirs


def getCurrentFolder(value: str = __file__) -> str:
    '''Pfad zum File: Default ist dieses File'''
    return path.dirname(path.abspath(value))


def getFileFromSource(fileName: str) -> str:
    '''Pfad zum der übergebenen Datei im Source-Ordner.'''
    return path.join(getCurrentFolder(), 'Source', fileName)


def getPublicFolder() -> str:
    '''Pfad zum Result-Ordner. Erstellt diesen wenn nötig.'''
    resultPath = path.join(getCurrentFolder(), 'public')
    if not path.exists(resultPath):
        makedirs(resultPath)

    return resultPath


def getFileFromPublic(fileName: str) -> str:
    '''Pfad zum der übergebenen Datei im Source-Ordner.'''
    return path.join(getPublicFolder(), fileName)
