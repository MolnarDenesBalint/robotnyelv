
from dataclasses import dataclass

from ast_csomopontok import (
    Blokk, Deklaracio, Ertekadas, Mozgas, Ismetles, Amig, Elagazas, Kiiras,
    Szam, Szoveg, Valtozo, Binaris, Negalas, Osszehasonlitas, Szabad, Logikai, Nem,
)
from hibak import RobotHiba, SZEMANTIKAI

OLVASHATO = ("poz_x", "poz_y")
MAX_MERET = 60


@dataclass
class Palyaterv:
    szel: int
    mag: int
    falak: set
    start: tuple
    cel: object


class Ellenor:
    def __init__(self, program):
        self.program = program
        self.hatokorok = []

    def hiba(self, csp, uzenet):
        raise RobotHiba(SZEMANTIKAI, uzenet, csp.sor, csp.oszlop)

    def ellenoriz(self):
        p = self.program.palya
        w, h = p.szelesseg, p.magassag
        if not (1 <= w <= MAX_MERET and 1 <= h <= MAX_MERET):
            self.hiba(p, f"a pálya mérete 1 és {MAX_MERET} közötti lehet, itt: {w}×{h}")

        def benn(x, y):
            return 0 <= x < w and 0 <= y < h

        def kint_hiba(csp, x, y):
            self.hiba(csp, f"a ({x},{y}) mező a {w}×{h} méretű pályán kívül van")

        falak, start, cel = set(), None, None
        start_csp = cel_csp = None
        for b in self.program.beallitasok:
            nev = type(b).__name__
            if nev == "Start":
                if start is not None:
                    self.hiba(b, "több 'start' is van, csak egy lehet")
                if not benn(b.x, b.y):
                    kint_hiba(b, b.x, b.y)
                start, start_csp = (b.x, b.y), b
            elif nev == "Cel":
                if cel is not None:
                    self.hiba(b, "több 'cél' is van, csak egy lehet")
                if not benn(b.x, b.y):
                    kint_hiba(b, b.x, b.y)
                cel, cel_csp = (b.x, b.y), b
            else:  # Fal
                for (x, y) in ((b.x1, b.y1), (b.x2, b.y2)):
                    if not benn(x, y):
                        kint_hiba(b, x, y)
                if b.x1 != b.x2 and b.y1 != b.y2:
                    self.hiba(b, "a fal csak vízszintes vagy függőleges szakasz lehet")
                for x in range(min(b.x1, b.x2), max(b.x1, b.x2) + 1):
                    for y in range(min(b.y1, b.y2), max(b.y1, b.y2) + 1):
                        falak.add((x, y))

        if start is None:
            start, start_csp = (0, 0), p
        if start in falak:
            self.hiba(start_csp, f"a kezdőmező {start} falra esik")
        if cel is not None and cel in falak:
            self.hiba(cel_csp, f"a célmező {cel} falra esik")

        self.hatokorok = [set()]
        self.lat(self.program.torzs)
        return Palyaterv(w, h, falak, start, cel)


    def lat(self, csp):
        getattr(self, "lat_" + type(csp).__name__)(csp)

    def deklaralt(self, nev):
        return nev in OLVASHATO or any(nev in h for h in self.hatokorok)

    def lat_Blokk(self, c):
        self.hatokorok.append(set())
        for u in c.utasitasok:
            self.lat(u)
        self.hatokorok.pop()

    def lat_Deklaracio(self, c):
        self.lat(c.ertek)
        if c.nev in OLVASHATO:
            self.hiba(c, f"'{c.nev}' beépített név, nem deklarálható újra")
        if c.nev in self.hatokorok[-1]:
            self.hiba(c, f"'{c.nev}' már deklarálva van ebben a blokkban")
        self.hatokorok[-1].add(c.nev)

    def lat_Ertekadas(self, c):
        if c.nev in OLVASHATO:
            self.hiba(c, f"'{c.nev}' csak olvasható, nem kaphat értéket")
        if not self.deklaralt(c.nev):
            self.hiba(c, f"nem deklarált változó: '{c.nev}'")
        self.lat(c.ertek)

    def lat_Mozgas(self, c):
        if c.lepes is not None:
            self.lat(c.lepes)

    def lat_Ismetles(self, c):
        self.lat(c.db)
        self.lat(c.torzs)

    def lat_Amig(self, c):
        self.lat(c.feltetel)
        self.lat(c.torzs)

    def lat_Elagazas(self, c):
        self.lat(c.feltetel)
        self.lat(c.akkor)
        if c.kulonben is not None:
            self.lat(c.kulonben)

    def lat_Ugras(self, c):
        self.lat(c.x)
        self.lat(c.y)


    def lat_Kiiras(self, c):
        self.lat(c.ertek)

    def lat_Szam(self, c):
        pass

    def lat_Szoveg(self, c):
        pass

    def lat_Szabad(self, c):
        pass

    def lat_Valtozo(self, c):
        if not self.deklaralt(c.nev):
            self.hiba(c, f"nem deklarált változó: '{c.nev}'")

    def lat_Binaris(self, c):
        self.lat(c.bal)
        self.lat(c.jobb)
        if c.muvelet in ("/", "%") and isinstance(c.jobb, Szam) and c.jobb.ertek == 0:
            self.hiba(c, "nullával való osztás")

    def lat_Negalas(self, c):
        self.lat(c.kif)

    def lat_Osszehasonlitas(self, c):
        self.lat(c.bal)
        self.lat(c.jobb)

    def lat_Logikai(self, c):
        self.lat(c.bal)
        self.lat(c.jobb)

    def lat_Nem(self, c):
        self.lat(c.feltetel)


def ellenoriz(program):
    return Ellenor(program).ellenoriz()
