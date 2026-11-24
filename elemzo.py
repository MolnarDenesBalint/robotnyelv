"""
A grammatika (EBNF):

  program        = palya { beallitas } { utasitas } ;
  palya          = "pálya" SZAM SZAM ;
  beallitas      = start | fal | cel ;
  start          = "start" SZAM SZAM ;
  fal            = "fal" SZAM SZAM [ SZAM SZAM ] ;
  cel            = "cél" SZAM SZAM ;

  utasitas       = deklaracio | ertekadas | mozgas | ismetles
                 | amig | elagazas | kiiras ;
  deklaracio     = "legyen" AZON "=" kif ;
  ertekadas      = AZON "=" kif ;
  mozgas         = irany [ kif ] ;
  ismetles       = "ismételd" kif blokk ;
  amig           = "amíg" feltetel blokk ;
  elagazas       = "ha" feltetel blokk [ "különben" ( elagazas | blokk ) ] ;
  kiiras         = "kiír" ( SZOVEG | kif ) ;
  blokk          = "{" { utasitas } "}" ;
  irany          = "fel" | "le" | "balra" | "jobbra" ;

  feltetel       = es_feltetel { "vagy" es_feltetel } ;
  es_feltetel    = nem_feltetel { "és" nem_feltetel } ;
  nem_feltetel   = "nem" nem_feltetel | "szabad" irany | kif relacio kif ;
  relacio        = "==" | "!=" | "<" | "<=" | ">" | ">=" ;

  kif            = tag { ( "+" | "-" ) tag } ;
  tag            = tenyezo { ( "*" | "/" | "%" ) tenyezo } ;
  tenyezo        = SZAM | AZON | "(" kif ")" | "-" tenyezo ;

[] - OPCIONALIS
"""
from ast_csomopontok import (
    Program, Palya, Fal, Start, Cel, Blokk, Deklaracio, Ertekadas, Mozgas, Ismetles,
    Amig, Elagazas, Kiiras, Szam, Szoveg, Valtozo, Binaris, Negalas,
    Osszehasonlitas, Szabad, Logikai, Nem, Ugras
)
from hibak import RobotHiba, SZINTAKTIKAI
from lexer import tokenize

IRANYOK = ("fel", "le", "balra", "jobbra")
RELACIOK = ("==", "!=", "<", "<=", ">", ">=")


def leiras(t):

    if t.fajta == "VEGE":
        return "a program vége"
    if t.fajta == "SZAM":
        return f"szám ({t.szoveg})"
    if t.fajta == "AZON":
        return f"azonosító ({t.szoveg})"
    if t.fajta == "SZOVEG":
        return f"szöveg ({t.szoveg})"
    if t.fajta.isalpha():
        return f"'{t.szoveg}' kulcsszó"
    return f"'{t.szoveg}' jel"


class Elemzo:
    def __init__(self, tokenek):
        self.t = tokenek
        self.i = 0

    # ---- segedfuggvunyek ----------------------------------------------------
    def akt(self):
        return self.t[self.i]

    def elore(self, n=1):
        return self.t[min(self.i + n, len(self.t) - 1)]

    def hiba(self, mit, tok=None):
        tok = tok or self.akt()
        raise RobotHiba(SZINTAKTIKAI, f"{mit} várt, de {leiras(tok)} érkezett", tok.sor, tok.oszlop)

    def elvar(self, fajta, nev=None):
        if self.akt().fajta != fajta:
            self.hiba(nev or f"'{fajta}'")
        tok = self.akt()
        self.i += 1
        return tok

    def szam(self, mit):
        return self.elvar("SZAM", mit).ertek

    # ---- program és beallitasok --------------------------------------------
    def program(self):
        elso = self.akt()
        if elso.fajta != "pálya":
            self.hiba("a program elején 'pálya' utasítás")
        palya = self.palya()
        beall = []
        while self.akt().fajta in ("start", "fal", "cél"):
            beall.append({"start": self.start, "fal": self.fal, "cél": self.cel}[self.akt().fajta]())
        kezdet = self.akt()
        utasitasok = []
        while self.akt().fajta != "VEGE":
            utasitasok.append(self.utasitas())
        torzs = Blokk(utasitasok, sor=kezdet.sor, oszlop=kezdet.oszlop)
        return Program(palya, beall, torzs, sor=elso.sor, oszlop=elso.oszlop)

    def palya(self):
        tok = self.elvar("pálya")
        w = self.szam("szélesség (szám)")
        h = self.szam("magasság (szám)")
        return Palya(w, h, sor=tok.sor, oszlop=tok.oszlop)

    def start(self):
        tok = self.elvar("start")
        x = self.szam("x koordináta (szám)")
        y = self.szam("y koordináta (szám)")
        return Start(x, y, sor=tok.sor, oszlop=tok.oszlop)

    def cel(self):
        tok = self.elvar("cél")
        x = self.szam("x koordináta (szám)")
        y = self.szam("y koordináta (szám)")
        return Cel(x, y, sor=tok.sor, oszlop=tok.oszlop)

    def fal(self):
        tok = self.elvar("fal")
        x1 = self.szam("x koordináta (szám)")
        y1 = self.szam("y koordináta (szám)")
        x2, y2 = x1, y1                       # opcionalis masodik pont
        if self.akt().fajta == "SZAM":
            x2 = self.szam("x koordináta (szám)")
            y2 = self.szam("y koordináta (szám)")
        return Fal(x1, y1, x2, y2, sor=tok.sor, oszlop=tok.oszlop)

    # ---- utasitasok ---------------------------------------------------------
    def utasitas(self):
        tok = self.akt()
        k = tok.fajta
        if k == "legyen":
            self.i += 1
            nev = self.elvar("AZON", "változónév (azonosító)").ertek
            self.elvar("=")
            return Deklaracio(nev, self.kif(), sor=tok.sor, oszlop=tok.oszlop)
        if k == "AZON":
            self.i += 1
            self.elvar("=")
            return Ertekadas(tok.ertek , self.kif(), sor=tok.sor, oszlop=tok.oszlop)
        if k in IRANYOK:
            return self.mozgas()
        if k == "ismételd":
            self.i += 1
            db = self.kif()
            return Ismetles(db, self.blokk(), sor=tok.sor, oszlop=tok.oszlop)
        if k == "amíg":
            self.i += 1
            f = self.feltetel()
            return Amig(f, self.blokk(), sor=tok.sor, oszlop=tok.oszlop)
        if k == "ugrik":
            self.i += 1
            x = self.kif()
            y = self.kif()
            return Ugras(x, y, sor=tok.sor, oszlop=tok.oszlop)
        if k == "ha":
            return self.elagazas()
        if k == "kiír":
            self.i += 1
            if self.akt().fajta == "SZOVEG":
                s = self.akt()
                self.i += 1
                ertek = Szoveg(s.ertek, sor=s.sor, oszlop=s.oszlop)
            else:
                ertek = self.kif()
            return Kiiras(ertek, sor=tok.sor, oszlop=tok.oszlop)
        if k in ("pálya", "start", "fal", "cél"):
            raise RobotHiba(
                SZINTAKTIKAI,
                f"a '{tok.szoveg}' beállítás csak a program elején, az utasítások előtt állhat",
                tok.sor, tok.oszlop)
        self.hiba("utasítás")

    def mozgas(self):
        tok = self.akt()
        self.i += 1
        lepes = None
        a = self.akt()
        if a.fajta in ("SZAM", "(", "-") or (a.fajta == "AZON" and self.elore().fajta != "="):
            lepes = self.kif()
        return Mozgas(tok.fajta, lepes, sor=tok.sor, oszlop=tok.oszlop)

    def elagazas(self):
        tok = self.elvar("ha")
        f = self.feltetel()
        akkor = self.blokk()
        kulonben = None
        if self.akt().fajta == "különben":
            self.i += 1
            if self.akt().fajta == "ha":
                e = self.elagazas()
                kulonben = Blokk([e], sor=e.sor, oszlop=e.oszlop)
            else:
                kulonben = self.blokk()
        return Elagazas(f, akkor, kulonben, sor=tok.sor, oszlop=tok.oszlop)

    def blokk(self):
        nyito = self.elvar("{")
        lista = []
        while self.akt().fajta != "}":
            if self.akt().fajta == "VEGE":
                self.hiba("'}' (a blokk lezárása)")
            lista.append(self.utasitas())
        self.i += 1
        return Blokk(lista, sor=nyito.sor, oszlop=nyito.oszlop)

    def irany(self):
        if self.akt().fajta not in IRANYOK:
            self.hiba("irány (fel, le, balra vagy jobbra)")
        tok = self.akt()
        self.i += 1
        return tok.fajta

    # ---- feltetelek ---------------------------------------------------------
    def feltetel(self):
        bal = self.es_feltetel()
        while self.akt().fajta == "vagy":
            op = self.akt()
            self.i += 1
            bal = Logikai("vagy", bal, self.es_feltetel(), sor=op.sor, oszlop=op.oszlop)
        return bal

    def es_feltetel(self):
        bal = self.nem_feltetel()
        while self.akt().fajta == "és":
            op = self.akt()
            self.i += 1
            bal = Logikai("és", bal, self.nem_feltetel(), sor=op.sor, oszlop=op.oszlop)
        return bal

    def nem_feltetel(self):
        tok = self.akt()
        if tok.fajta == "nem":
            self.i += 1
            return Nem(self.nem_feltetel(), sor=tok.sor, oszlop=tok.oszlop)
        if tok.fajta == "szabad":
            self.i += 1
            return Szabad(self.irany(), sor=tok.sor, oszlop=tok.oszlop)
        bal = self.kif()
        rel = self.akt()
        if rel.fajta not in RELACIOK:
            self.hiba("összehasonlító operátor (==, !=, <, <=, >, >=)")
        self.i += 1
        return Osszehasonlitas(rel.fajta, bal, self.kif(), sor=rel.sor, oszlop=rel.oszlop)

    def kif(self):
        bal = self.tag()
        while self.akt().fajta in ("+", "-"):
            op = self.akt()
            self.i += 1
            bal = Binaris(op.fajta, bal, self.tag(), sor=op.sor, oszlop=op.oszlop)
        return bal

    def tag(self):
        bal = self.tenyezo()
        while self.akt().fajta in ("*", "/", "%"):
            op = self.akt()
            self.i += 1
            bal = Binaris(op.fajta, bal, self.tenyezo(), sor=op.sor, oszlop=op.oszlop)
        return bal

    def tenyezo(self):
        a = self.akt()
        if a.fajta == "SZAM":
            self.i += 1
            return Szam(a.ertek, sor=a.sor, oszlop=a.oszlop)
        if a.fajta == "AZON":
            self.i += 1
            return Valtozo(a.ertek, sor=a.sor, oszlop=a.oszlop)
        if a.fajta == "(":
            self.i += 1
            e = self.kif()
            self.elvar(")")
            return e
        if a.fajta == "-":
            self.i += 1
            return Negalas(self.tenyezo(), sor=a.sor, oszlop=a.oszlop)
        self.hiba("kifejezés (szám, változó vagy zárójeles kifejezés)")


def elemez(tokenek):
    return Elemzo(tokenek).program()


def elemez_forras(forras):
    return elemez(tokenize(forras))
