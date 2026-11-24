"""Interpreter: az AST bejárásával közvetlenül végrehajtja a programot.

Minden csomóponttípushoz van egy vegrehajt_<Típus> (utasítások) vagy
ertek_<Típus> (kifejezések, feltételek) metódus; a vegrehajt / ertek a típus
nevéből kikeresi a megfelelőt (visitor-minta).
"""
from dataclasses import dataclass, field

from ast_csomopontok import Blokk
from hibak import RobotHiba, FUTASI

IRANY = {"jobbra": (1, 0), "balra": (-1, 0), "fel": (0, -1), "le": (0, 1)}


@dataclass
class Eredmeny:
    poz: tuple
    lepesek: int
    kimenet: list
    cel: str
    tabla: str
    naplo: list = field(default_factory=list)
    keretek: list = field(default_factory=list)

    def osszegzes(self):
        x, y = self.poz
        return f"poz=({x},{y}); lépés={self.lepesek}; kimenet={self.kimenet}; cél={self.cel}"


class Interpreter:
    def __init__(self, program, terv, nyom=False, keretek=False, muvelet_korlat=20000):
        self.program = program
        self.terv = terv
        self.x, self.y = terv.start
        self.bejart = {terv.start}
        self.kimenet = []
        self.lepesek = 0
        self.muveletek = 0
        self.korlat = muvelet_korlat
        self.kornyezet = [{}]
        self.nyom_be, self.keretek_be = nyom, keretek
        self.naplo, self.keretek = [], []

    # ---- segedek ------------------------------------------------------------
    def hiba(self, csp, uzenet):
        raise RobotHiba(FUTASI, uzenet, csp.sor, csp.oszlop)

    def tick(self, csp):
        self.muveletek += 1
        if self.muveletek > self.korlat:
            self.hiba(csp, f"túl sok művelet ({self.korlat}) – valószínűleg végtelen ciklus")

    def tabla_szoveg(self):
        t = self.terv
        sorok = ["+" + "-" * t.szel + "+"]
        for y in range(t.mag):
            s = ""
            for x in range(t.szel):
                p = (x, y)
                if p == (self.x, self.y):
                    s += "R"
                elif p == t.cel:
                    s += "C"
                elif p in t.falak:
                    s += "#"
                elif p == t.start:
                    s += "S"
                elif p in self.bejart:
                    s += "*"
                else:
                    s += "."
            sorok.append("|" + s + "|")
        sorok.append("+" + "-" * t.szel + "+")
        return "\n".join(sorok)

    # ---- futtatas -----------------------------------------------------------
    def futtat(self):
        self.vegrehajt(self.program.torzs)
        if self.terv.cel is None:
            cel = "nincs"
        else:
            cel = "elérve" if (self.x, self.y) == self.terv.cel else "nem elérve"
        return Eredmeny((self.x, self.y), self.lepesek, self.kimenet, cel,
                        self.tabla_szoveg(), self.naplo, self.keretek)

    def vegrehajt(self, csp):
        if not isinstance(csp, Blokk):
            self.tick(csp)
        getattr(self, "vegrehajt_" + type(csp).__name__)(csp)

    def ertek(self, csp):
        return getattr(self, "ertek_" + type(csp).__name__)(csp)

    # ---- utasitasok ---------------------------------------------------------
    def vegrehajt_Blokk(self, c):
        self.kornyezet.append({})
        try:
            for u in c.utasitasok:
                self.vegrehajt(u)
        finally:
            self.kornyezet.pop()

    def vegrehajt_Deklaracio(self, c):
        v = self.ertek(c.ertek)
        self.kornyezet[-1][c.nev] = v
        if self.nyom_be:
            self.naplo.append(f"{c.sor}. sor: {c.nev} = {v}")

    def vegrehajt_Ertekadas(self, c):
        v = self.ertek(c.ertek)
        for env in reversed(self.kornyezet):
            if c.nev in env:
                env[c.nev] = v
                break
        if self.nyom_be:
            self.naplo.append(f"{c.sor}. sor: {c.nev} = {v}")

    def vegrehajt_Mozgas(self, c):
        n = 1 if c.lepes is None else self.ertek(c.lepes)
        if n < 0:
            self.hiba(c, f"a lépésszám nem lehet negatív ({n})")
        dx, dy = IRANY[c.irany]
        t = self.terv
        for _ in range(n):
            nx, ny = self.x + dx, self.y + dy
            if not (0 <= nx < t.szel and 0 <= ny < t.mag):
                self.hiba(c, f"a robot kilépne a pályáról a ({nx},{ny}) mezőre")
            if (nx, ny) in t.falak:
                self.hiba(c, f"a robot falba ütközött a ({nx},{ny}) mezőn")
            self.x, self.y = nx, ny
            self.bejart.add((nx, ny))
            self.lepesek += 1
        if self.nyom_be:
            self.naplo.append(f"{c.sor}. sor: {c.irany} {n} → ({self.x},{self.y})")
        if self.keretek_be:
            self.keretek.append(f"{c.sor}. sor: {c.irany} {n}\n{self.tabla_szoveg()}")

    def vegrehajt_Ismetles(self, c):
        n = self.ertek(c.db)
        if n < 0:
            self.hiba(c, f"az ismétlések száma nem lehet negatív ({n})")
        for _ in range(n):
            self.tick(c)
            self.vegrehajt(c.torzs)

    def vegrehajt_Amig(self, c):
        while self.ertek(c.feltetel):
            self.tick(c)
            self.vegrehajt(c.torzs)

    def vegrehajt_Elagazas(self, c):
        v = self.ertek(c.feltetel)
        if self.nyom_be:
            self.naplo.append(f"{c.sor}. sor: ha → {'igaz' if v else 'hamis'}")
        if v:
            self.vegrehajt(c.akkor)
        elif c.kulonben is not None:
            self.vegrehajt(c.kulonben)

    def vegrehajt_Ugras(self, c):
        nx, ny = self.ertek(c.x), self.ertek(c.y)
        t = self.terv
        if not (0 <= nx < t.szel and 0 <= ny < t.mag):
            self.hiba(c, f"az ugrás célja ({nx},{ny}) a pályán kívül van")
        if (nx, ny) in t.falak:
            self.hiba(c, f"az ugrás célja ({nx},{ny}) fal")
        self.x, self.y = nx, ny
        self.bejart.add((nx, ny))

    def vegrehajt_Kiiras(self, c):
        self.kimenet.append(str(self.ertek(c.ertek)))

    # ---- kifejezesek és feltetelek -----------------------------------------
    def ertek_Szam(self, c):
        return c.ertek

    def ertek_Szoveg(self, c):
        return c.ertek

    def ertek_Valtozo(self, c):
        if c.nev == "poz_x":
            return self.x
        if c.nev == "poz_y":
            return self.y
        for env in reversed(self.kornyezet):
            if c.nev in env:
                return env[c.nev]
        self.hiba(c, f"nem deklarált változó: '{c.nev}'")   # a szemantikai ellenőrzés után nem fordulhat elő

    def ertek_Negalas(self, c):
        return -self.ertek(c.kif)

    def ertek_Binaris(self, c):
        a, b = self.ertek(c.bal), self.ertek(c.jobb)
        if c.muvelet == "+":
            return a + b
        if c.muvelet == "-":
            return a - b
        if c.muvelet == "*":
            return a * b
        if b == 0:
            self.hiba(c, "nullával való osztás")
        return a // b if c.muvelet == "/" else a % b

    def ertek_Osszehasonlitas(self, c):
        a, b = self.ertek(c.bal), self.ertek(c.jobb)
        return {"==": a == b, "!=": a != b, "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[c.rel]

    def ertek_Szabad(self, c):
        dx, dy = IRANY[c.irany]
        nx, ny = self.x + dx, self.y + dy
        t = self.terv
        return 0 <= nx < t.szel and 0 <= ny < t.mag and (nx, ny) not in t.falak

    def ertek_Logikai(self, c):
        if c.muvelet == "és":
            return self.ertek(c.bal) and self.ertek(c.jobb)
        return self.ertek(c.bal) or self.ertek(c.jobb)

    def ertek_Nem(self, c):
        return not self.ertek(c.feltetel)
