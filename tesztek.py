
import sys

from hibak import RobotHiba
from robot import feldolgoz


def P(*sorok):
    return "\n".join(sorok)


HELYES, LEX, SZINT, SZEM, FUT = "helyes", "lexikális", "szintaktikai", "szemantikai", "futási"


TESZTEK = [
    # ---------------------------------------------------------------- helyes
    ("H01", HELYES, "egyszerű mozgás",
     P("pálya 5 5", "jobbra 3", "le 2"),
     "poz=(3,2); lépés=5; kimenet=[]; cél=nincs"),
    ("H02", HELYES, "opcionális lépésszám (alapértelmezés: 1)",
     P("pálya 4 4", "jobbra", "le", "jobbra"),
     "poz=(2,1); lépés=3; kimenet=[]; cél=nincs"),
    ("H03", HELYES, "változók és kifejezések",
     P("pálya 10 10", "legyen a = 2", "legyen b = a * 3 + 1", "jobbra b", "le (b - a) / 2", "kiír b"),
     "poz=(7,2); lépés=9; kimenet=['7']; cél=nincs"),
    ("H04", HELYES, "egymásba ágyazott ismétlés",
     P("pálya 6 6", "start 1 1", "ismételd 2 {", "  ismételd 2 { jobbra }", "  le", "}"),
     "poz=(5,3); lépés=6; kimenet=[]; cél=nincs"),
    ("H05", HELYES, "négyzet bejárása, visszatér a célba",
     P("pálya 5 5", "start 1 1", "cél 1 1", "ismételd 2 {", "  jobbra 2", "  le 2", "  balra 2", "  fel 2", "}"),
     "poz=(1,1); lépés=16; kimenet=[]; cél=elérve"),
    ("H06", HELYES, "ha / különben ha / különben lánc",
     P("pálya 5 5", "legyen x = 3", "ha x > 2 {", "  jobbra 2", "} különben {", "  le 2", "}",
       "ha x < 2 { jobbra } különben ha x == 3 { le 4 } különben { fel }"),
     "poz=(2,4); lépés=6; kimenet=[]; cél=nincs"),
    ("H07", HELYES, "amíg ciklus és értékadás",
     P("pálya 8 3", "legyen i = 0", "amíg i < 5 {", "  jobbra", "  i = i + 1", "}", "kiír i"),
     "poz=(5,0); lépés=5; kimenet=['5']; cél=nincs"),
    ("H08", HELYES, "labirintus: fal kikerülése 'szabad' érzékelővel",
     P("pálya 8 5", "start 0 2", "cél 7 2", "fal 3 0 3 3",
       "amíg poz_x < 7 {", "  ha szabad jobbra {", "    jobbra", "  } különben {",
       "    amíg nem szabad jobbra { le }", "    jobbra 2", "    amíg poz_y > 2 { fel }", "  }", "}"),
     "poz=(7,2); lépés=11; kimenet=[]; cél=elérve"),
    ("H09", HELYES, "spirál (ismétlés + változó + beágyazás)",
     P("pálya 13 13", "start 6 6", "cél 0 0", "legyen n = 2", "ismételd 3 {", "  jobbra n", "  le n",
       "  n = n + 2", "  balra n", "  fel n", "  n = n + 2", "}", "kiír n"),
     "poz=(0,0); lépés=84; kimenet=['14']; cél=elérve"),
    ("H10", HELYES, "szöveg kiírása, és / vagy / nem",
     P("pálya 6 6", "legyen a = 4", 'ha a > 1 és a < 10 { kiír "közepes" }',
       'ha a == 4 vagy a == 5 { kiír "négy vagy öt" }', 'ha nem a == 4 { kiír "nem négy" }', "jobbra a"),
     "poz=(4,0); lépés=4; kimenet=['közepes', 'négy vagy öt']; cél=nincs"),
    ("H11", HELYES, "hatókör: a blokkban deklarált változó elfedi a külsőt",
     P("pálya 8 2", "legyen n = 1", "ismételd 2 {", "  legyen n = 3", "  jobbra n", "}", "jobbra n"),
     "poz=(7,0); lépés=7; kimenet=[]; cél=nincs"),
    ("H12", HELYES, "határeset: 1×1 pálya, 0 lépés, 0 ismétlés",
     P("pálya 1 1", "jobbra 0", "ismételd 0 { jobbra }"),
     "poz=(0,0); lépés=0; kimenet=[]; cél=nincs"),
    ("H13", HELYES, "megjegyzések, üres sorok, ékezet nélküli kulcsszavak",
     P("# fejléc", "palya 3 3   # alias", "start 2 2", "kiir 42 # ok", "", "balra 2", "fel"),
     "poz=(0,1); lépés=3; kimenet=['42']; cél=nincs"),
    ("H14", HELYES, "egyoperandusú mínusz és maradékos osztás",
     P("pálya 6 6", "jobbra -(2 - 4)", "le 7 % 4", "kiír -5 + 3"),
     "poz=(2,3); lépés=5; kimenet=['-2']; cél=nincs"),

    # ------------------------------------------------------------- lexikalis hibas
    ("L01", LEX, "ismeretlen karakter (@)",
     P("pálya 4 4", "jobbra @"), "Lexikális hiba @2:8"),
    ("L02", LEX, "lezáratlan szöveg",
     P("pálya 4 4", 'kiír "szia'), "Lexikális hiba @2:6"),
    ("L03", LEX, "érvénytelen szám (12ab)",
     P("pálya 5 5", "jobbra 12ab"), "Lexikális hiba @2:8"),
    ("L04", LEX, "tizedes pont (a nyelv csak egész számot ismer)",
     P("pálya 5 5", "jobbra 3.5"), "Lexikális hiba @2:9"),
    ("L05", LEX, "hiba megjegyzések és üres sorok után (sorszámolás)",
     P("# megjegyzés", "pálya 5 5", "", "jobbra 1", "le $"), "Lexikális hiba @5:4"),

    # ---------------------------------------------------------- szintaktikai hibas
    ("S01", SZINT, "hiányzik a 'pálya' a program elejéről",
     P("jobbra 2"), "Szintaktikai hiba @1:1"),
    ("S02", SZINT, "lezáratlan blokk (hiányzó })",
     P("pálya 5 5", "ismételd 2 {", "  jobbra"), "Szintaktikai hiba @3:9"),
    ("S03", SZINT, "a feltétel után hiányzik a blokk",
     P("pálya 5 5", "legyen x = 2", "ha x > 1 jobbra"), "Szintaktikai hiba @3:10"),
    ("S04", SZINT, "'=' használata '==' helyett a feltételben",
     P("pálya 5 5", "legyen x = 1", "ha x = 1 { jobbra }"), "Szintaktikai hiba @3:6"),
    ("S05", SZINT, "hiányzó kifejezés az értékadás után",
     P("pálya 5 5", "legyen a =", "jobbra"), "Szintaktikai hiba @3:1"),
    ("S06", SZINT, "hiányzó záró zárójel",
     P("pálya 5 5", "jobbra (1 + 2", "le"), "Szintaktikai hiba @3:1"),
    ("S07", SZINT, "felesleges lezáró }",
     P("pálya 5 5", "jobbra 1", "}"), "Szintaktikai hiba @3:1"),
    ("S08", SZINT, "'fal' beállítás az utasítások után",
     P("pálya 5 5", "jobbra 1", "fal 2 2"), "Szintaktikai hiba @3:1"),
    ("S09", SZINT, "az 'ismételd' után hiányzik az ismétlésszám",
     P("pálya 5 5", "ismételd { jobbra }"), "Szintaktikai hiba @2:10"),
    ("S10", SZINT, "'==' értékadásként",
     P("pálya 5 5", "legyen a = 1", "a == 3"), "Szintaktikai hiba @3:3"),
    ("S11", SZINT, "hiányzó pályamagasság",
     P("pálya 5", "jobbra"), "Szintaktikai hiba @2:1"),
    ("S12", SZINT, "'szabad' irány nélkül",
     P("pálya 5 5", "ha szabad { jobbra }"), "Szintaktikai hiba @2:11"),

    # ------------------------------------------------------------ szemantikai hibas
    ("M01", SZEM, "nem deklarált változó használata",
     P("pálya 5 5", "jobbra x"), "Szemantikai hiba @2:8"),
    ("M02", SZEM, "változó újradeklarálása ugyanabban a blokkban",
     P("pálya 5 5", "legyen a = 1", "legyen a = 2"), "Szemantikai hiba @3:1"),
    ("M03", SZEM, "értékadás nem deklarált változónak",
     P("pálya 5 5", "b = 3"), "Szemantikai hiba @2:1"),
    ("M04", SZEM, "fal a pályán kívül",
     P("pálya 4 4", "fal 5 1"), "Szemantikai hiba @2:1"),
    ("M05", SZEM, "a start falra esik",
     P("pálya 5 5", "start 2 2", "fal 2 1 2 3"), "Szemantikai hiba @2:1"),
    ("M06", SZEM, "csak olvasható változó (poz_x) módosítása",
     P("pálya 5 5", "poz_x = 3"), "Szemantikai hiba @2:1"),
    ("M07", SZEM, "nullával osztás (konstans osztó)",
     P("pálya 5 5", "legyen a = 4 / 0"), "Szemantikai hiba @2:14"),
    ("M08", SZEM, "a blokkban deklarált változó a blokkon kívül nem látszik",
     P("pálya 5 5", "ismételd 2 { legyen k = 1 }", "jobbra k"), "Szemantikai hiba @3:8"),
    ("M09", SZEM, "átlós fal",
     P("pálya 5 5", "fal 0 0 2 2"), "Szemantikai hiba @2:1"),

    # ----------------------------------------------------------------- futasi hibas
    ("F01", FUT, "a robot kilépne a pályáról",
     P("pálya 3 3", "jobbra 5"), "Futási hiba @2:1"),
    ("F02", FUT, "a robot falba ütközik",
     P("pálya 5 5", "fal 2 0", "jobbra 3"), "Futási hiba @3:1"),
    ("F03", FUT, "nullával osztás futás közben (változó osztó)",
     P("pálya 5 5", "legyen n = 0", "jobbra 4 / n"), "Futási hiba @3:10"),
    ("F04", FUT, "végtelen ciklus (művelet-korlát)",
     P("pálya 5 5", "amíg 1 == 1 { }"), "Futási hiba @2:1"),
    ("F05", FUT, "negatív lépésszám",
     P("pálya 5 5", "legyen n = 0 - 2", "jobbra n"), "Futási hiba @3:1"),
]


def futtat(forras):

    try:
        _, _, e = feldolgoz(forras)
        return e.osszegzes(), ""
    except RobotHiba as h:
        return f"{h.kategoria} @{h.sor}:{h.oszlop}", str(h)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sorok_md = ["# Tesztelési jegyzőkönyv", "",
                "Minden teszthez: bemenet, elvárt eredmény (kézzel számolva), tényleges eredmény.", ""]
    jo = 0
    print(f"{'ID':<4} {'csoport':<13} {'eredmény':<8} leírás")
    for az, csoport, leiras, forras, elvart in TESZTEK:
        tenyleges, uzenet = futtat(forras)
        ok = tenyleges == elvart
        jo += ok
        print(f"{az:<4} {csoport:<13} {'OK' if ok else 'HIBA':<8} {leiras}")
        if not ok:
            print(f"      elvárt:    {elvart}\n      tényleges: {tenyleges}")
        sorok_md += [f"## {az} – {leiras} ({csoport})", "", "Bemenet:", "", "```", forras, "```", "",
                     f"- Elvárt: `{elvart}`", f"- Tényleges: `{tenyleges}`"]
        if uzenet:
            sorok_md.append(f"- Hibaüzenet: {uzenet}")
        sorok_md += [f"- Eredmény: **{'MEGFELELT' if ok else 'HIBA'}**", ""]
    osszes = len(TESZTEK)
    sorok_md.insert(3, f"Összesítés: **{jo}/{osszes}** teszt megfelelt.\n")
    with open("teszt_eredmenyek.md", "w", encoding="utf-8") as f:
        f.write("\n".join(sorok_md))
    print(f"\nÖsszesen: {jo}/{osszes} teszt megfelelt  (részletek: teszt_eredmenyek.md)")
    sys.exit(0 if jo == osszes else 1)


if __name__ == "__main__":
    main()
