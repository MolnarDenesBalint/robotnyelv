
LEXIKALIS = "Lexikális hiba"
SZINTAKTIKAI = "Szintaktikai hiba"
SZEMANTIKAI = "Szemantikai hiba"
FUTASI = "Futási hiba"


class RobotHiba(Exception):
    def __init__(self, kategoria, uzenet, sor, oszlop):
        super().__init__(uzenet)
        self.kategoria = kategoria
        self.uzenet = uzenet
        self.sor = sor
        self.oszlop = oszlop

    def __str__(self):
        return f"{self.kategoria} ({self.sor}. sor, {self.oszlop}. oszlop): {self.uzenet}"


def hiba_kiir(h, forras):
    sorok = forras.split("\n")
    szoveg = sorok[h.sor - 1].rstrip("\r") if 1 <= h.sor <= len(sorok) else ""
    cim = f"{h.sor:>4} | "
    return f"{h}\n{cim}{szoveg}\n{' ' * (len(cim) - 2)}| {' ' * (h.oszlop - 1)}^"
