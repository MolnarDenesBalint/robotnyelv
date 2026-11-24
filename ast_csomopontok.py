
from dataclasses import dataclass, field, fields
from typing import Optional


@dataclass
class Csomopont:
    sor: int = field(default=0, kw_only=True)
    oszlop: int = field(default=0, kw_only=True)


# ---- program -------------------------------------------------
@dataclass
class Program(Csomopont):
    palya: "Palya"
    beallitasok: list      # Start / Fal / Cel csomópontok
    torzs: "Blokk"


@dataclass
class Palya(Csomopont):
    szelesseg: int
    magassag: int


@dataclass
class Fal(Csomopont):
    x1: int
    y1: int
    x2: int
    y2: int


@dataclass
class Start(Csomopont):
    x: int
    y: int


@dataclass
class Cel(Csomopont):
    x: int
    y: int


# ---- utasitasok -------------------------------------------------------------
@dataclass
class Blokk(Csomopont):
    utasitasok: list


@dataclass
class Deklaracio(Csomopont):
    nev: str
    ertek: Csomopont


@dataclass
class Ertekadas(Csomopont):
    nev: str
    ertek: Csomopont


@dataclass
class Mozgas(Csomopont):
    irany: str
    lepes: Optional[Csomopont]   # opcionális: hiányában 1 lépés


@dataclass
class Ismetles(Csomopont):
    db: Csomopont
    torzs: Blokk


@dataclass
class Amig(Csomopont):
    feltetel: Csomopont
    torzs: Blokk


@dataclass
class Elagazas(Csomopont):
    feltetel: Csomopont
    akkor: Blokk
    kulonben: Optional[Blokk]    # opcionális


@dataclass
class Kiiras(Csomopont):
    ertek: Csomopont
@dataclass
class Ugras(Csomopont):
    x: Csomopont
    y: Csomopont


# ---- kifejezesek ------------------------------------------------------------
@dataclass
class Szam(Csomopont):
    ertek: int


@dataclass
class Szoveg(Csomopont):
    ertek: str


@dataclass
class Valtozo(Csomopont):
    nev: str


@dataclass
class Binaris(Csomopont):
    muvelet: str
    bal: Csomopont
    jobb: Csomopont


@dataclass
class Negalas(Csomopont):
    kif: Csomopont


# ---- feltetelek -------------------------------------------------------------
@dataclass
class Osszehasonlitas(Csomopont):
    rel: str
    bal: Csomopont
    jobb: Csomopont


@dataclass
class Szabad(Csomopont):
    irany: str


@dataclass
class Logikai(Csomopont):
    muvelet: str     # "és" / "vagy"
    bal: Csomopont
    jobb: Csomopont


@dataclass
class Nem(Csomopont):
    feltetel: Csomopont


# ---- a fa kirajzolása -------------------------------------------
def _gyerekek(csp):
    lista = []
    for f in fields(csp):
        v = getattr(csp, f.name)
        if isinstance(v, Csomopont):
            lista.append((f.name, v))
        elif isinstance(v, list):
            for i, e in enumerate(v):
                lista.append((f"{f.name}[{i}]", e))
    return lista


def _cimke(csp):
    skalarok = []
    for f in fields(csp):
        if f.name in ("sor", "oszlop"):
            continue
        v = getattr(csp, f.name)
        if not isinstance(v, (Csomopont, list)) and v is not None:
            skalarok.append(f"{f.name}={v!r}")
    nev = type(csp).__name__
    return f"{nev}({', '.join(skalarok)})" if skalarok else nev


def fa_szoveg(csp):
    sorok = []

    def rajz(c, nev, elojel, utolso, gyoker):
        if gyoker:
            sorok.append(_cimke(c))
            uj = ""
        else:
            sorok.append(elojel + ("└── " if utolso else "├── ") + (nev + ": " if nev else "") + _cimke(c))
            uj = elojel + ("    " if utolso else "│   ")
        gy = _gyerekek(c)
        for i, (n, g) in enumerate(gy):
            rajz(g, n, uj, i == len(gy) - 1, False)

    rajz(csp, "", "", True, True)
    return "\n".join(sorok)
