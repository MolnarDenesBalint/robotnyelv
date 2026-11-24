
import re
from dataclasses import dataclass

from hibak import RobotHiba, LEXIKALIS

KULCSSZAVAK = {
    "pálya", "start", "fal", "cél",
    "legyen", "ismételd", "amíg", "ha", "különben", "kiír",
    "szabad", "és", "vagy", "nem",
    "fel", "le", "balra", "jobbra", "ugrik",
}

ALIASOK = {
    "palya": "pálya", "cel": "cél", "ismetled": "ismételd", "amig": "amíg",
    "kulonben": "különben", "kiir": "kiír", "es": "és",
}


@dataclass
class Token:
    fajta: str
    ertek: object
    sor: int
    oszlop: int
    szoveg: str = ""


MINTA = re.compile(r'''
    (?P<MEGJEGYZES> \# [^\n]* )
  | (?P<SZOKOZ>     \s+ )
  | (?P<SZOVEG>     " [^"\n]* " )
  | (?P<LEZARATLAN> " [^"\n]* )
  | (?P<SZAM>       [0-9] \w* )
  | (?P<AZON>       [^\W\d] \w* )
  | (?P<OPERATOR>   == | != | <= | >= | [-+*/%<>=(){}] )
  | (?P<ISMERETLEN> . )
''', re.VERBOSE | re.DOTALL)


def tokenize(forras):
    tokenek = []
    pos = 0
    sor = 1
    sor_kezdet = 0  # az aktuális sor elso karaktere
    while pos < len(forras):
        m = MINTA.match(forras, pos)
        fajta, szoveg = m.lastgroup, m.group()
        oszlop = pos - sor_kezdet + 1

        if fajta == "SZOKOZ":
            ujsorok = szoveg.count("\n")
            if ujsorok:
                sor += ujsorok
                sor_kezdet = pos + szoveg.rfind("\n") + 1
        elif fajta == "MEGJEGYZES":
            pass
        elif fajta == "SZAM":
            if not re.fullmatch("[0-9]+", szoveg):
                raise RobotHiba(LEXIKALIS, f"érvénytelen szám vagy azonosító: '{szoveg}'", sor, oszlop)
            tokenek.append(Token("SZAM", int(szoveg), sor, oszlop, szoveg))
        elif fajta == "AZON":
            kanonikus = ALIASOK.get(szoveg, szoveg)
            if kanonikus in KULCSSZAVAK:
                tokenek.append(Token(kanonikus, kanonikus, sor, oszlop, szoveg))
            else:
                tokenek.append(Token("AZON", szoveg, sor, oszlop, szoveg))
        elif fajta == "SZOVEG":
            tokenek.append(Token("SZOVEG", szoveg[1:-1], sor, oszlop, szoveg))
        elif fajta == "LEZARATLAN":
            raise RobotHiba(LEXIKALIS, "lezáratlan szöveg (hiányzik a záró idézőjel)", sor, oszlop)
        elif fajta == "OPERATOR":
            tokenek.append(Token(szoveg, szoveg, sor, oszlop, szoveg))
        else:
            raise RobotHiba(LEXIKALIS, f"ismeretlen karakter: {szoveg!r}", sor, oszlop)
        pos = m.end()

    tokenek.append(Token("VEGE", None, sor, pos - sor_kezdet + 1, ""))
    return tokenek
