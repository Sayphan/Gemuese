from Data import DataProvider
from jinja2 import Template
from shutil import copy2
from folders import getResultsFolder, getFileFromSource, getFileFromResults


def main():
    menuProvider = DataProvider()

    allItems = menuProvider.collectMenues()
    kw = menuProvider.getKW()
    start = menuProvider.getWeekStart()
    end = menuProvider.getWeekEnd()

    # lese das template als utf-8 codiert ein
    with open(getFileFromSource('mittagstemplate.html.jinja'),
              encoding='utf-8') as f:
        tmpl = Template(f.read())

    # fülle das template mit allen Daten
    htmlString = tmpl.render(KW=kw,
                             Start=start,
                             Ende=end,
                             items=allItems.allMenues)

    # speicher das template ab
    with open(getFileFromResults('mittagsuebersicht.html'), "wb") as text_file:
        # muss encode sein, da jinja intern als unicode arbeitet
        text_file.write(htmlString.encode('utf-8'))

    # kopiere css/js
    for file in [getFileFromSource("mittagsuebersicht.css"),
                 getFileFromSource("mittagsuebersicht.js")]:
        copy2(file, getResultsFolder())

    # prüfe ob es Fehler gab und gebe sie weiter
    if len(allItems.allErrors) > 0:
        raise Exception(f"Folgende Fehler sind aufgetreten:\n{"\n".join(allItems.allErrors)}")


if __name__ == "__main__":
    main()
