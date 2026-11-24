"""Grafikus felület (tkinter) a robotvezérlő mininyelvhez.

Indítás (a robotnyelv mappában, a többi .py fájl mellett):
    python3 gui.py
    python3 gui.py peldak/labirintus.rn

Bal oldalt a program szerkesztője, jobb oldalt a pálya, alul a kimenet,
a tokenek és az AST. A robot lépésről lépésre végigmegy a pályán.
Gyorsbillentyűk: F5 futtatás, F10 léptetés, Ctrl+O megnyitás, Ctrl+S mentés.
"""
import math
import os
import re
import sys
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk, filedialog, messagebox, font as tkfont

from ast_csomopontok import fa_szoveg
from elemzo import elemez
from hibak import RobotHiba, FUTASI, hiba_kiir
from interpreter import Interpreter, IRANY
from lexer import tokenize, KULCSSZAVAK, ALIASOK
from szemantika import ellenoriz

MAPPA = os.path.dirname(os.path.abspath(__file__))
PELDAK = os.path.join(MAPPA, "peldak")

ALAP_PROGRAM = """# Írd ide a programot, majd nyomd meg az F5-öt
pálya 8 5
start 0 2
cél 7 2
fal 3 0 3 3

amíg poz_x < 7 {
  ha szabad jobbra { jobbra }
  különben {
    amíg nem szabad jobbra { le }
    jobbra 2
    amíg poz_y > 2 { fel }
  }
}
"""

SZIN = dict(
    ures="#ffffff", racs="#cfd8dc", fal="#37474f", ut="#bbdefb",
    start="#c8e6c9", cel="#ffe082", vonal="#1976d2", robot="#e53935",
    szoveg="#546e7a", hiba="#c62828",
)

# lépésköz (ms) a sebességcsúszka 1..7 állásaihoz
SEBESSEGEK = [1000, 500, 250, 120, 60, 25, 5]


# --------------------------------------------------------------------------
#  Szimuláció (a grafikus felülettől független rész)
# --------------------------------------------------------------------------
class FelvevoInterpreter(Interpreter):
    """Az eredeti interpreter, ami minden mezőnyi lépést fel is jegyez.

    felvetel elemei: (sor, x, y, kiírt_sorok_száma, mozgás_e)
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.felvetel = []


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
            self.felvetel.append((c.sor, nx, ny, len(self.kimenet), True))

    def vegrehajt_Ugras(self, c):
        super().vegrehajt_Ugras(c)
        self.felvetel.append((c.sor, self.x, self.y, len(self.kimenet), True))

    def vegrehajt_Kiiras(self, c):
        super().vegrehajt_Kiiras(c)
        self.felvetel.append((c.sor, self.x, self.y, len(self.kimenet), False))


@dataclass
class Futas:
    tokenek: list = None
    fa: object = None
    terv: object = None
    interp: object = None
    eredmeny: object = None
    hiba: object = None


def lefuttat(forras):
    """Teljes feldolgozás; a hibát nem dobja tovább, hanem a Futas.hiba-ban adja vissza."""
    f = Futas()
    try:
        f.tokenek = tokenize(forras)
        f.fa = elemez(f.tokenek)
        f.terv = ellenoriz(f.fa)
        f.interp = FelvevoInterpreter(f.fa, f.terv)
        f.eredmeny = f.interp.futtat()
    except RobotHiba as h:
        f.hiba = h
    return f


# --------------------------------------------------------------------------
#  Grafikus felület
# --------------------------------------------------------------------------
SZAVAK = set(KULCSSZAVAK) | set(ALIASOK) | {"poz_x", "poz_y"}
SZINEZO = re.compile(
    r'(?P<megj>#[^\n]*)|(?P<szoveg>"[^"\n]*"?)|(?P<szam>\b[0-9]+\b)|(?P<szo>[^\W\d]\w*)'
)


class App:
    def __init__(self, root, fajl=None):
        self.root = root
        self.fajlnev = None
        self.mentett = ""
        self.futas = None
        self.terv = None
        self.forras = ""
        self.forditva = False      # a szerkesztő tartalmát már feldolgoztuk
        self.kesz = False          # az animáció a végére ért
        self.animal = False
        self.idozito = None
        self.elo_id = None
        self.idx = 0
        self.poz = (0, 0)
        self.bejart = set()
        self.vonal = []
        self.lepes_db = 0

        root.title("Robotvezérlő nyelv – szimulátor")
        root.geometry("1200x740")
        root.minsize(900, 560)

        csalad = tkfont.nametofont("TkDefaultFont").actual("family")
        self.mono = tkfont.nametofont("TkFixedFont").copy()
        self.mono.configure(size=11)
        self.f_kozepes = tkfont.Font(family=csalad, size=12)

        self._felulet()
        self._billentyuk()
        root.protocol("WM_DELETE_WINDOW", self._bezar)

        if fajl:
            self._betolt(fajl)
        elif os.path.exists(os.path.join(PELDAK, "labirintus.rn")):
            self._betolt(os.path.join(PELDAK, "labirintus.rn"))
        else:
            self._szoveget_beallit(ALAP_PROGRAM)
            self._fordit()

    # ---- felépítés ---------------------------------------------------------
    def _felulet(self):
        root = self.root

        eszk = ttk.Frame(root, padding=(6, 6, 6, 2))
        eszk.pack(side="top", fill="x")
        ttk.Button(eszk, text="Megnyitás…", command=self.megnyit).pack(side="left")
        ttk.Button(eszk, text="Mentés…", command=self.ment).pack(side="left", padx=(4, 0))

        ttk.Label(eszk, text="  Példa:").pack(side="left")
        peldak = []
        if os.path.isdir(PELDAK):
            peldak = sorted(f for f in os.listdir(PELDAK) if f.endswith(".rn"))
        self.pelda_cb = ttk.Combobox(eszk, values=peldak, state="readonly", width=20)
        self.pelda_cb.pack(side="left", padx=(2, 12))
        self.pelda_cb.bind("<<ComboboxSelected>>", self._pelda_valasztva)

        ttk.Button(eszk, text="▶ Futtatás (F5)", command=self.futtat).pack(side="left")
        ttk.Button(eszk, text="⏭ Léptetés (F10)", command=self.lepes).pack(side="left", padx=(4, 0))
        self.szunet_gomb = ttk.Button(eszk, text="⏸ Szünet", command=self.szunet_valt)
        self.szunet_gomb.pack(side="left", padx=(4, 0))
        ttk.Button(eszk, text="⟲ Alaphelyzet", command=self.alaphelyzet).pack(side="left", padx=(4, 12))

        ttk.Label(eszk, text="Lassú").pack(side="left")
        self.sebesseg = tk.DoubleVar(value=4)
        ttk.Scale(eszk, from_=1, to=7, variable=self.sebesseg, length=140).pack(side="left", padx=4)
        ttk.Label(eszk, text="Gyors").pack(side="left")

        fo = ttk.PanedWindow(root, orient="vertical")
        fo.pack(side="top", fill="both", expand=True, padx=6, pady=4)
        felso = ttk.PanedWindow(fo, orient="horizontal")
        fo.add(felso, weight=4)

        # -- szerkesztő
        bal = ttk.Frame(felso)
        felso.add(bal, weight=1)
        bal.rowconfigure(0, weight=1)
        bal.columnconfigure(1, weight=1)

        self.gutter = tk.Text(bal, width=4, padx=4, takefocus=0, wrap="none", font=self.mono,
                              background="#eceff1", foreground="#78909c", relief="flat",
                              state="disabled", cursor="arrow")
        self.gutter.tag_configure("jobb", justify="right")
        self.gutter.grid(row=0, column=0, sticky="ns")
        for esemeny in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.gutter.bind(esemeny, lambda e: "break")

        self.szerk = tk.Text(bal, wrap="none", undo=True, font=self.mono, padx=6, pady=4,
                             width=48, height=18)
        self.szerk.grid(row=0, column=1, sticky="nsew")
        self.sav = ttk.Scrollbar(bal, orient="vertical", command=self._gorget)
        self.sav.grid(row=0, column=2, sticky="ns")
        self.szerk.configure(yscrollcommand=self._gorgetes)
        vsav = ttk.Scrollbar(bal, orient="horizontal", command=self.szerk.xview)
        vsav.grid(row=1, column=0, columnspan=3, sticky="ew")
        self.szerk.configure(xscrollcommand=vsav.set)

        self.szerk.tag_configure("kulcs", foreground="#1565c0", font=self._felkover())
        self.szerk.tag_configure("megj", foreground="#2e7d32")
        self.szerk.tag_configure("szam", foreground="#ef6c00")
        self.szerk.tag_configure("szoveg", foreground="#8d6e63")
        self.szerk.tag_configure("aktiv", background="#fff59d")
        self.szerk.tag_configure("hiba", background="#ffcdd2")
        self.szerk.tag_raise("aktiv")
        self.szerk.tag_raise("hiba")
        self.szerk.bind("<<Modified>>", self._modositva)

        self.hiba_szoveg = tk.StringVar(value="")
        self.hiba_cimke = tk.Label(bal, textvariable=self.hiba_szoveg, fg=SZIN["hiba"],
                                   anchor="w", justify="left", wraplength=480)
        self.hiba_cimke.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(2, 0))
        bal.bind("<Configure>", lambda e: self.hiba_cimke.configure(wraplength=max(200, e.width - 12)))

        # -- pálya
        jobb = ttk.Frame(felso)
        felso.add(jobb, weight=1)
        jobb.rowconfigure(0, weight=1)
        jobb.columnconfigure(0, weight=1)
        self.vaszon = tk.Canvas(jobb, width=520, height=400, background="white",
                                highlightthickness=1, highlightbackground=SZIN["racs"])
        self.vaszon.grid(row=0, column=0, sticky="nsew")
        self.vaszon.bind("<Configure>", self._rajzol)
        self.allapot = tk.StringVar(value="")
        ttk.Label(jobb, textvariable=self.allapot, padding=(2, 4)).grid(row=1, column=0, sticky="ew")

        # -- alsó fülek
        self.fulek = ttk.Notebook(fo)
        fo.add(self.fulek, weight=1)
        self.kimenet = self._szoveg_ful("Kimenet")
        self.token_ful = self._szoveg_ful("Tokenek")
        self.ast_ful = self._szoveg_ful("AST")

        self._rajzol()

    def _felkover(self):
        f = self.mono.copy()
        f.configure(weight="bold")
        self._felkover_font = f   # hivatkozás, hogy ne törlődjön
        return f

    def _szoveg_ful(self, cim):
        keret = ttk.Frame(self.fulek)
        t = tk.Text(keret, wrap="none", height=9, font=self.mono, state="disabled",
                    background="#fafafa", padx=6, pady=4)
        sav = ttk.Scrollbar(keret, orient="vertical", command=t.yview)
        t.configure(yscrollcommand=sav.set)
        sav.pack(side="right", fill="y")
        t.pack(side="left", fill="both", expand=True)
        self.fulek.add(keret, text=cim)
        return t

    def _billentyuk(self):
        r = self.root
        r.bind("<F5>", lambda e: self.futtat())
        r.bind("<F10>", lambda e: self.lepes())
        for seq, fn in (("<Control-o>", self.megnyit), ("<Control-s>", self.ment)):
            # a Text osztály saját Ctrl+O kötését ("break") le kell győzni
            self.szerk.bind(seq, lambda e, fn=fn: (fn(), "break")[1])
            r.bind(seq, lambda e, fn=fn: fn())
        self.szerk.bind("<Tab>", lambda e: (self.szerk.insert("insert", "  "), "break")[1])

    # ---- szerkesztő ----------------------------------------------------------
    def _gorget(self, *args):
        self.szerk.yview(*args)
        self.gutter.yview_moveto(self.szerk.yview()[0])

    def _gorgetes(self, elso, utolso):
        self.sav.set(elso, utolso)
        self.gutter.yview_moveto(elso)

    def _modositva(self, _e=None):
        if not self.szerk.edit_modified():
            return
        self.szerk.edit_modified(False)
        self.forditva = False
        self.kesz = False
        self._leallit()
        self._sorszamok()
        self._szinez()
        self._cim_frissit()
        if self.elo_id is not None:
            self.root.after_cancel(self.elo_id)
        self.elo_id = self.root.after(600, self._elo_ellenorzes)

    def _elo_ellenorzes(self):
        """Gépelés közben: szintaxis-ellenőrzés és a pálya előnézete (animáció nélkül)."""
        self.elo_id = None
        if not self.animal:
            self._fordit()

    def _sorszamok(self):
        n = int(self.szerk.index("end-1c").split(".")[0])
        self.gutter.configure(state="normal")
        self.gutter.delete("1.0", "end")
        self.gutter.insert("1.0", "\n".join(str(i) for i in range(1, n + 1)), "jobb")
        self.gutter.configure(state="disabled")
        self.gutter.yview_moveto(self.szerk.yview()[0])

    def _szinez(self):
        for tag in ("kulcs", "megj", "szam", "szoveg"):
            self.szerk.tag_remove(tag, "1.0", "end")
        szoveg = self.szerk.get("1.0", "end-1c")
        for m in SZINEZO.finditer(szoveg):
            fajta = m.lastgroup
            if fajta == "szo":
                if m.group() not in SZAVAK:
                    continue
                fajta = "kulcs"
            self.szerk.tag_add(fajta, f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def _szoveget_beallit(self, szoveg):
        self.szerk.delete("1.0", "end")
        self.szerk.insert("1.0", szoveg)
        self.szerk.edit_reset()
        self.szerk.edit_modified(False)
        self.mentett = szoveg
        self._sorszamok()
        self._szinez()
        self._cim_frissit()

    def _cim_frissit(self):
        nev = os.path.basename(self.fajlnev) if self.fajlnev else "névtelen"
        valtozott = self.szerk.get("1.0", "end-1c") != self.mentett
        self.root.title(f"Robotvezérlő nyelv – {nev}{' *' if valtozott else ''}")

    # ---- fájlok --------------------------------------------------------------
    def _nem_mentett_ok(self):
        if self.szerk.get("1.0", "end-1c") == self.mentett:
            return True
        return messagebox.askyesno("Nem mentett változás",
                                   "A jelenlegi program módosult. Eldobod a változásokat?")

    def _betolt(self, ut):
        try:
            with open(ut, encoding="utf-8") as f:
                szoveg = f.read()
        except OSError as e:
            messagebox.showerror("Hiba", f"Nem sikerült megnyitni:\n{e}")
            return
        self.fajlnev = ut
        self._leallit()
        self._szoveget_beallit(szoveg)
        self._fordit()

    def megnyit(self):
        if not self._nem_mentett_ok():
            return
        ut = filedialog.askopenfilename(
            title="Program megnyitása", initialdir=PELDAK if os.path.isdir(PELDAK) else MAPPA,
            filetypes=[("Robot program", "*.rn"), ("Minden fájl", "*.*")])
        if ut:
            self._betolt(ut)

    def _pelda_valasztva(self, _e=None):
        nev = self.pelda_cb.get()
        if nev and self._nem_mentett_ok():
            self._betolt(os.path.join(PELDAK, nev))

    def ment(self):
        ut = filedialog.asksaveasfilename(
            title="Program mentése", defaultextension=".rn",
            initialfile=os.path.basename(self.fajlnev) if self.fajlnev else "program.rn",
            filetypes=[("Robot program", "*.rn"), ("Minden fájl", "*.*")])
        if not ut:
            return
        szoveg = self.szerk.get("1.0", "end-1c")
        try:
            with open(ut, "w", encoding="utf-8") as f:
                f.write(szoveg)
        except OSError as e:
            messagebox.showerror("Hiba", f"Nem sikerült menteni:\n{e}")
            return
        self.fajlnev = ut
        self.mentett = szoveg
        self._cim_frissit()

    # ---- feldolgozás ---------------------------------------------------------
    @staticmethod
    def _beir(widget, szoveg):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", szoveg)
        widget.configure(state="disabled")

    def _hiba_torol(self):
        self.szerk.tag_remove("hiba", "1.0", "end")
        self.hiba_szoveg.set("")

    def _hiba_mutat(self, h, forras, ful_valtas=False):
        self.hiba_szoveg.set(str(h))
        if 1 <= h.sor <= int(self.szerk.index("end-1c").split(".")[0]):
            self.szerk.tag_add("hiba", f"{h.sor}.0", f"{h.sor}.0 lineend")
            self.szerk.see(f"{h.sor}.0")
        if ful_valtas:
            self.fulek.select(0)

    def _fordit(self, explicit=False):
        """Feldolgozza a szerkesztő tartalmát. Igaz, ha van pálya (futási hiba esetén is)."""
        self._leallit()
        self.forras = self.szerk.get("1.0", "end-1c")
        self.futas = f = lefuttat(self.forras)
        self.forditva = True
        self.kesz = False
        self._hiba_torol()

        self._beir(self.token_ful, "\n".join(
            f"{t.sor:>3}:{t.oszlop:<3} {t.fajta:<10} {t.szoveg}" for t in f.tokenek) if f.tokenek else "—")
        self._beir(self.ast_ful, fa_szoveg(f.fa) if f.fa is not None else "—")

        if f.terv is None:
            self.terv = None
            self._beir(self.kimenet, hiba_kiir(f.hiba, self.forras))
            self._hiba_mutat(f.hiba, self.forras, ful_valtas=explicit)
            self.allapot.set("")
            self._rajzol()
            return False

        self.terv = f.terv
        self._alap()
        return True

    def _alap(self):
        """A robot a kezdőmezőre áll, az eddigi útvonal törlődik."""
        t = self.terv
        self.idx = 0
        self.kesz = False
        self.poz = t.start
        self.bejart = {t.start}
        self.vonal = [t.start]
        self.lepes_db = 0
        self.szerk.tag_remove("aktiv", "1.0", "end")
        self._beir(self.kimenet, "")
        self._allapot_frissit()
        self._gomb_frissit()
        self._rajzol()

    # ---- futtatás ------------------------------------------------------------
    def futtat(self):
        if self._fordit(explicit=True):
            self.animal = True
            self._gomb_frissit()
            self._tick()

    def lepes(self):
        if not self.forditva or self.kesz:
            if not self._fordit(explicit=True):
                return
        self._leallit()
        self._elorelep()

    def szunet_valt(self):
        if self.animal:
            self._leallit()
        elif self.forditva and not self.kesz and self.terv is not None:
            self.animal = True
            self._gomb_frissit()
            self._tick()

    def alaphelyzet(self):
        self._leallit()
        if self.forditva and self.terv is not None:
            self._alap()
        else:
            self._fordit(explicit=True)

    def _kesleltetes(self):
        szint = int(round(self.sebesseg.get()))
        return SEBESSEGEK[min(max(szint, 1), len(SEBESSEGEK)) - 1]

    def _tick(self):
        self.idozito = None
        if not self.animal:
            return
        if self._elorelep():
            self.idozito = self.root.after(self._kesleltetes(), self._tick)
        else:
            self._leallit()

    def _leallit(self):
        if self.idozito is not None:
            self.root.after_cancel(self.idozito)
            self.idozito = None
        self.animal = False
        self._gomb_frissit()

    def _gomb_frissit(self):
        szunetel = (not self.animal) and self.forditva and not self.kesz and self.idx > 0
        self.szunet_gomb.configure(text="▶ Folytatás" if szunetel else "⏸ Szünet")

    def _elorelep(self):
        """Egy felvett esemény megjelenítése. Igaz, ha még lesz következő."""
        ev = self.futas.interp.felvetel
        if self.idx >= len(ev):
            self._vege()
            return False
        sor, x, y, db, mozgas = ev[self.idx]
        self.idx += 1
        if mozgas:
            self.poz = (x, y)
            self.bejart.add(self.poz)
            self.vonal.append(self.poz)
            self.lepes_db += 1
        self.szerk.tag_remove("aktiv", "1.0", "end")
        self.szerk.tag_add("aktiv", f"{sor}.0", f"{sor}.0 lineend")
        self.szerk.see(f"{sor}.0")
        self._beir(self.kimenet, "\n".join(self.futas.interp.kimenet[:db]))
        self._allapot_frissit()
        self._rajzol()
        if self.idx >= len(ev):
            self._vege()
            return False
        return True

    def _vege(self):
        f = self.futas
        self.kesz = True
        self.szerk.tag_remove("aktiv", "1.0", "end")
        sorok = list(f.interp.kimenet)
        elozo = "\n".join(sorok) + ("\n\n" if sorok else "")
        if f.hiba is not None:                       # futási hiba
            self._beir(self.kimenet, elozo + hiba_kiir(f.hiba, self.forras))
            self._hiba_mutat(f.hiba, self.forras, ful_valtas=True)
            self.allapot.set(f"Futási hiba – lépések: {self.lepes_db}")
        else:
            e = f.eredmeny
            x, y = e.poz
            self._beir(self.kimenet, elozo + f"Kész. Végpozíció: ({x},{y}), lépések: {e.lepesek}, cél: {e.cel}")
            self._allapot_frissit(vege=True)
            if sorok:
                self.fulek.select(0)
        self._gomb_frissit()
        self._rajzol()

    def _allapot_frissit(self, vege=False):
        t = self.terv
        x, y = self.poz
        szoveg = f"Pozíció: ({x}, {y})    Lépések: {self.lepes_db}"
        if t is not None and t.cel is not None:
            if vege:
                szoveg += "    Cél: " + ("elérve ✓" if self.poz == t.cel else "nem elérve ✗")
            else:
                szoveg += f"    Cél: ({t.cel[0]}, {t.cel[1]})"
        self.allapot.set(szoveg)

    # ---- rajzolás --------------------------------------------------------------
    def _rajzol(self, _e=None):
        c = self.vaszon
        c.delete("all")
        w = max(c.winfo_width(), 60)
        h = max(c.winfo_height(), 60)
        t = self.terv
        if t is None:
            c.create_text(w / 2, h / 2, fill=SZIN["szoveg"], justify="center", font=self.f_kozepes,
                          text="Nincs megjeleníthető pálya.\nJavítsd a programot (lásd a hibaüzenetet),\nvagy nyomd meg az F5-öt.")
            return

        marg = 28
        cs = max(4.0, min((w - 2 * marg) / t.szel, (h - 2 * marg) / t.mag))
        ox = (w - cs * t.szel) / 2
        oy = (h - cs * t.mag) / 2

        def cella(p):
            return (ox + p[0] * cs, oy + p[1] * cs, ox + (p[0] + 1) * cs, oy + (p[1] + 1) * cs)

        def kozep(p):
            return ox + (p[0] + 0.5) * cs, oy + (p[1] + 0.5) * cs

        c.create_rectangle(ox, oy, ox + cs * t.szel, oy + cs * t.mag, fill=SZIN["ures"], outline="")
        for p in self.bejart:
            c.create_rectangle(*cella(p), fill=SZIN["ut"], outline="")
        c.create_rectangle(*cella(t.start), fill=SZIN["start"], outline="")
        if t.cel is not None:
            c.create_rectangle(*cella(t.cel), fill=SZIN["cel"], outline="")
        for p in t.falak:
            c.create_rectangle(*cella(p), fill=SZIN["fal"], outline="")

        for i in range(t.szel + 1):
            c.create_line(ox + i * cs, oy, ox + i * cs, oy + t.mag * cs, fill=SZIN["racs"])
        for j in range(t.mag + 1):
            c.create_line(ox, oy + j * cs, ox + t.szel * cs, oy + j * cs, fill=SZIN["racs"])

        kicsi = max(7, min(11, int(cs * 0.4)))
        if cs >= 14:
            kozt = max(1, math.ceil(24 / cs))
            for i in range(0, t.szel, kozt):
                c.create_text(ox + (i + 0.5) * cs, oy - 11, text=str(i), fill=SZIN["szoveg"],
                              font=(self.f_kozepes.actual("family"), kicsi))
            for j in range(0, t.mag, kozt):
                c.create_text(ox - 11, oy + (j + 0.5) * cs, text=str(j), fill=SZIN["szoveg"],
                              font=(self.f_kozepes.actual("family"), kicsi))

        nagy = (self.f_kozepes.actual("family"), max(7, int(cs * 0.38)), "bold")
        if cs >= 14:
            c.create_text(*kozep(t.start), text="S", fill="#2e7d32", font=nagy)
            if t.cel is not None:
                c.create_text(*kozep(t.cel), text="C", fill="#e65100", font=nagy)

        if len(self.vonal) >= 2:
            pontok = []
            for p in self.vonal:
                pontok.extend(kozep(p))
            c.create_line(*pontok, fill=SZIN["vonal"], width=max(2, cs / 10),
                          capstyle="round", joinstyle="round")

        r = cs * 0.33
        rx, ry = kozep(self.poz)
        c.create_oval(rx - r, ry - r, rx + r, ry + r, fill=SZIN["robot"], outline="white",
                      width=max(1, cs / 20))
        if cs >= 18:
            c.create_text(rx, ry, text="R", fill="white", font=nagy)

    # ---- kilépés ---------------------------------------------------------------
    def _bezar(self):
        self._leallit()
        if self.elo_id is not None:
            self.root.after_cancel(self.elo_id)
        self.root.destroy()


def main():
    fajl = sys.argv[1] if len(sys.argv) > 1 else None
    root = tk.Tk()
    App(root, fajl)
    root.mainloop()


if __name__ == "__main__":
    main()
