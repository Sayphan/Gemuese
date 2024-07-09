from Data import DataProvider
from jinja2 import Template
from shutil import copy2
from folders import getResultFolder, getFileFromSource, getFileFromResult

def main():
    menuProvider = DataProvider()
    try:
        allItems = menuProvider.collectMenues()
        kw = menuProvider.getKW()
        start = menuProvider.getWeekStart()
        end = menuProvider.getWeekEnd()

        # lese das template als utf-8 codiert ein
        with open(getFileFromSource('mittagstemplate.html.jinja'), encoding='utf-8') as f:
            tmpl = Template(f.read())

        # fülle das template mit allen Daten
        html_string = tmpl.render(KW=kw, Start=start, Ende=end, items=allItems.allMenues)

        # speicher das template ab
        with open(getFileFromResult('Output.html'), "wb") as text_file:
            text_file.write(html_string.encode('utf-8')) # muss encode sein, da jinja intern als unicode arbeitet

        # kopiere css/js
        for file in [ getFileFromSource("mittagsuebersicht.css"), getFileFromSource("mittagsuebersicht.js")]:
            copy2(file, getResultFolder())

    except Exception as Ex:
        print(Ex)

if __name__ == "__main__":
    main()
