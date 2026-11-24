
import argparse
import sys

from ast_csomopontok import fa_szoveg
from elemzo import elemez
from hibak import RobotHiba, hiba_kiir
from interpreter import Interpreter
from lexer import tokenize
from szemantika import ellenoriz


def feldolgoz(forras, nyom=False, keretek=False):

    tokenek = tokenize(forras)
    ast = elemez(tokenek)
    terv = ellenoriz(ast)
    eredmeny = Interpreter(ast, terv, nyom=nyom, keretek=keretek).futtat()
    return tokenek, ast, eredmeny


def main():
    ap = argparse.ArgumentParser(description="Robotvezérlő mininyelv interpretere")
    ap.add_argument("fajl", help="a .rn forrásfájl")
    ap.add_argument("--tokenek", action="store_true", help="a tokenek listája")
    ap.add_argument("--ast", action="store_true", help="az absztrakt szintaxisfa")
    ap.add_argument("--nyom", action="store_true", help="a végrehajtás nyomkövetése")
    ap.add_argument("--keretek", action="store_true", help="a pálya kirajzolása minden mozgás után")
    arg = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    with open(arg.fajl, encoding="utf-8") as f:
        forras = f.read()

    try:
        tokenek, ast, e = feldolgoz(forras, nyom=arg.nyom, keretek=arg.keretek)
    except RobotHiba as h:
        print(hiba_kiir(h, forras), file=sys.stderr)
        sys.exit(1)

    if arg.tokenek:
        print("== Tokenek ==")
        for t in tokenek:
            print(f"{t.sor:>3}:{t.oszlop:<3} {t.fajta:<10} {t.szoveg}")
    if arg.ast:
        print("== AST ==")
        print(fa_szoveg(ast))
    if arg.nyom:
        print("== Nyomkövetés ==")
        print("\n".join(e.naplo))
    if arg.keretek:
        print("== Keretek ==")
        print("\n\n".join(e.keretek))
    if e.kimenet:
        print("== Kimenet ==")
        print("\n".join(e.kimenet))
    print("== Végállapot ==")
    print(e.tabla)
    print("R robot, S start, C cél, # fal, * bejárt mező")
    print(e.osszegzes())


if __name__ == "__main__":
    main()
