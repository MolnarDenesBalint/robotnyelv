# Tesztelési jegyzőkönyv

Minden teszthez: bemenet, elvárt eredmény (kézzel számolva), tényleges eredmény.
Összesítés: **45/45** teszt megfelelt.


## H01 – egyszerű mozgás (helyes)

Bemenet:

```
pálya 5 5
jobbra 3
le 2
```

- Elvárt: `poz=(3,2); lépés=5; kimenet=[]; cél=nincs`
- Tényleges: `poz=(3,2); lépés=5; kimenet=[]; cél=nincs`
- Eredmény: **MEGFELELT**

## H02 – opcionális lépésszám (alapértelmezés: 1) (helyes)

Bemenet:

```
pálya 4 4
jobbra
le
jobbra
```

- Elvárt: `poz=(2,1); lépés=3; kimenet=[]; cél=nincs`
- Tényleges: `poz=(2,1); lépés=3; kimenet=[]; cél=nincs`
- Eredmény: **MEGFELELT**

## H03 – változók és kifejezések (helyes)

Bemenet:

```
pálya 10 10
legyen a = 2
legyen b = a * 3 + 1
jobbra b
le (b - a) / 2
kiír b
```

- Elvárt: `poz=(7,2); lépés=9; kimenet=['7']; cél=nincs`
- Tényleges: `poz=(7,2); lépés=9; kimenet=['7']; cél=nincs`
- Eredmény: **MEGFELELT**

## H04 – egymásba ágyazott ismétlés (helyes)

Bemenet:

```
pálya 6 6
start 1 1
ismételd 2 {
  ismételd 2 { jobbra }
  le
}
```

- Elvárt: `poz=(5,3); lépés=6; kimenet=[]; cél=nincs`
- Tényleges: `poz=(5,3); lépés=6; kimenet=[]; cél=nincs`
- Eredmény: **MEGFELELT**

## H05 – négyzet bejárása, visszatér a célba (helyes)

Bemenet:

```
pálya 5 5
start 1 1
cél 1 1
ismételd 2 {
  jobbra 2
  le 2
  balra 2
  fel 2
}
```

- Elvárt: `poz=(1,1); lépés=16; kimenet=[]; cél=elérve`
- Tényleges: `poz=(1,1); lépés=16; kimenet=[]; cél=elérve`
- Eredmény: **MEGFELELT**

## H06 – ha / különben ha / különben lánc (helyes)

Bemenet:

```
pálya 5 5
legyen x = 3
ha x > 2 {
  jobbra 2
} különben {
  le 2
}
ha x < 2 { jobbra } különben ha x == 3 { le 4 } különben { fel }
```

- Elvárt: `poz=(2,4); lépés=6; kimenet=[]; cél=nincs`
- Tényleges: `poz=(2,4); lépés=6; kimenet=[]; cél=nincs`
- Eredmény: **MEGFELELT**

## H07 – amíg ciklus és értékadás (helyes)

Bemenet:

```
pálya 8 3
legyen i = 0
amíg i < 5 {
  jobbra
  i = i + 1
}
kiír i
```

- Elvárt: `poz=(5,0); lépés=5; kimenet=['5']; cél=nincs`
- Tényleges: `poz=(5,0); lépés=5; kimenet=['5']; cél=nincs`
- Eredmény: **MEGFELELT**

## H08 – labirintus: fal kikerülése 'szabad' érzékelővel (helyes)

Bemenet:

```
pálya 8 5
start 0 2
cél 7 2
fal 3 0 3 3
amíg poz_x < 7 {
  ha szabad jobbra {
    jobbra
  } különben {
    amíg nem szabad jobbra { le }
    jobbra 2
    amíg poz_y > 2 { fel }
  }
}
```

- Elvárt: `poz=(7,2); lépés=11; kimenet=[]; cél=elérve`
- Tényleges: `poz=(7,2); lépés=11; kimenet=[]; cél=elérve`
- Eredmény: **MEGFELELT**

## H09 – spirál (ismétlés + változó + beágyazás) (helyes)

Bemenet:

```
pálya 13 13
start 6 6
cél 0 0
legyen n = 2
ismételd 3 {
  jobbra n
  le n
  n = n + 2
  balra n
  fel n
  n = n + 2
}
kiír n
```

- Elvárt: `poz=(0,0); lépés=84; kimenet=['14']; cél=elérve`
- Tényleges: `poz=(0,0); lépés=84; kimenet=['14']; cél=elérve`
- Eredmény: **MEGFELELT**

## H10 – szöveg kiírása, és / vagy / nem (helyes)

Bemenet:

```
pálya 6 6
legyen a = 4
ha a > 1 és a < 10 { kiír "közepes" }
ha a == 4 vagy a == 5 { kiír "négy vagy öt" }
ha nem a == 4 { kiír "nem négy" }
jobbra a
```

- Elvárt: `poz=(4,0); lépés=4; kimenet=['közepes', 'négy vagy öt']; cél=nincs`
- Tényleges: `poz=(4,0); lépés=4; kimenet=['közepes', 'négy vagy öt']; cél=nincs`
- Eredmény: **MEGFELELT**

## H11 – hatókör: a blokkban deklarált változó elfedi a külsőt (helyes)

Bemenet:

```
pálya 8 2
legyen n = 1
ismételd 2 {
  legyen n = 3
  jobbra n
}
jobbra n
```

- Elvárt: `poz=(7,0); lépés=7; kimenet=[]; cél=nincs`
- Tényleges: `poz=(7,0); lépés=7; kimenet=[]; cél=nincs`
- Eredmény: **MEGFELELT**

## H12 – határeset: 1×1 pálya, 0 lépés, 0 ismétlés (helyes)

Bemenet:

```
pálya 1 1
jobbra 0
ismételd 0 { jobbra }
```

- Elvárt: `poz=(0,0); lépés=0; kimenet=[]; cél=nincs`
- Tényleges: `poz=(0,0); lépés=0; kimenet=[]; cél=nincs`
- Eredmény: **MEGFELELT**

## H13 – megjegyzések, üres sorok, ékezet nélküli kulcsszavak (helyes)

Bemenet:

```
# fejléc
palya 3 3   # alias
start 2 2
kiir 42 # ok

balra 2
fel
```

- Elvárt: `poz=(0,1); lépés=3; kimenet=['42']; cél=nincs`
- Tényleges: `poz=(0,1); lépés=3; kimenet=['42']; cél=nincs`
- Eredmény: **MEGFELELT**

## H14 – egyoperandusú mínusz és maradékos osztás (helyes)

Bemenet:

```
pálya 6 6
jobbra -(2 - 4)
le 7 % 4
kiír -5 + 3
```

- Elvárt: `poz=(2,3); lépés=5; kimenet=['-2']; cél=nincs`
- Tényleges: `poz=(2,3); lépés=5; kimenet=['-2']; cél=nincs`
- Eredmény: **MEGFELELT**

## L01 – ismeretlen karakter (@) (lexikális)

Bemenet:

```
pálya 4 4
jobbra @
```

- Elvárt: `Lexikális hiba @2:8`
- Tényleges: `Lexikális hiba @2:8`
- Hibaüzenet: Lexikális hiba (2. sor, 8. oszlop): ismeretlen karakter: '@'
- Eredmény: **MEGFELELT**

## L02 – lezáratlan szöveg (lexikális)

Bemenet:

```
pálya 4 4
kiír "szia
```

- Elvárt: `Lexikális hiba @2:6`
- Tényleges: `Lexikális hiba @2:6`
- Hibaüzenet: Lexikális hiba (2. sor, 6. oszlop): lezáratlan szöveg (hiányzik a záró idézőjel)
- Eredmény: **MEGFELELT**

## L03 – érvénytelen szám (12ab) (lexikális)

Bemenet:

```
pálya 5 5
jobbra 12ab
```

- Elvárt: `Lexikális hiba @2:8`
- Tényleges: `Lexikális hiba @2:8`
- Hibaüzenet: Lexikális hiba (2. sor, 8. oszlop): érvénytelen szám vagy azonosító: '12ab'
- Eredmény: **MEGFELELT**

## L04 – tizedes pont (a nyelv csak egész számot ismer) (lexikális)

Bemenet:

```
pálya 5 5
jobbra 3.5
```

- Elvárt: `Lexikális hiba @2:9`
- Tényleges: `Lexikális hiba @2:9`
- Hibaüzenet: Lexikális hiba (2. sor, 9. oszlop): ismeretlen karakter: '.'
- Eredmény: **MEGFELELT**

## L05 – hiba megjegyzések és üres sorok után (sorszámolás) (lexikális)

Bemenet:

```
# megjegyzés
pálya 5 5

jobbra 1
le $
```

- Elvárt: `Lexikális hiba @5:4`
- Tényleges: `Lexikális hiba @5:4`
- Hibaüzenet: Lexikális hiba (5. sor, 4. oszlop): ismeretlen karakter: '$'
- Eredmény: **MEGFELELT**

## S01 – hiányzik a 'pálya' a program elejéről (szintaktikai)

Bemenet:

```
jobbra 2
```

- Elvárt: `Szintaktikai hiba @1:1`
- Tényleges: `Szintaktikai hiba @1:1`
- Hibaüzenet: Szintaktikai hiba (1. sor, 1. oszlop): a program elején 'pálya' utasítás várt, de 'jobbra' kulcsszó érkezett
- Eredmény: **MEGFELELT**

## S02 – lezáratlan blokk (hiányzó }) (szintaktikai)

Bemenet:

```
pálya 5 5
ismételd 2 {
  jobbra
```

- Elvárt: `Szintaktikai hiba @3:9`
- Tényleges: `Szintaktikai hiba @3:9`
- Hibaüzenet: Szintaktikai hiba (3. sor, 9. oszlop): '}' (a blokk lezárása) várt, de a program vége érkezett
- Eredmény: **MEGFELELT**

## S03 – a feltétel után hiányzik a blokk (szintaktikai)

Bemenet:

```
pálya 5 5
legyen x = 2
ha x > 1 jobbra
```

- Elvárt: `Szintaktikai hiba @3:10`
- Tényleges: `Szintaktikai hiba @3:10`
- Hibaüzenet: Szintaktikai hiba (3. sor, 10. oszlop): '{' várt, de 'jobbra' kulcsszó érkezett
- Eredmény: **MEGFELELT**

## S04 – '=' használata '==' helyett a feltételben (szintaktikai)

Bemenet:

```
pálya 5 5
legyen x = 1
ha x = 1 { jobbra }
```

- Elvárt: `Szintaktikai hiba @3:6`
- Tényleges: `Szintaktikai hiba @3:6`
- Hibaüzenet: Szintaktikai hiba (3. sor, 6. oszlop): összehasonlító operátor (==, !=, <, <=, >, >=) várt, de '=' jel érkezett
- Eredmény: **MEGFELELT**

## S05 – hiányzó kifejezés az értékadás után (szintaktikai)

Bemenet:

```
pálya 5 5
legyen a =
jobbra
```

- Elvárt: `Szintaktikai hiba @3:1`
- Tényleges: `Szintaktikai hiba @3:1`
- Hibaüzenet: Szintaktikai hiba (3. sor, 1. oszlop): kifejezés (szám, változó vagy zárójeles kifejezés) várt, de 'jobbra' kulcsszó érkezett
- Eredmény: **MEGFELELT**

## S06 – hiányzó záró zárójel (szintaktikai)

Bemenet:

```
pálya 5 5
jobbra (1 + 2
le
```

- Elvárt: `Szintaktikai hiba @3:1`
- Tényleges: `Szintaktikai hiba @3:1`
- Hibaüzenet: Szintaktikai hiba (3. sor, 1. oszlop): ')' várt, de 'le' kulcsszó érkezett
- Eredmény: **MEGFELELT**

## S07 – felesleges lezáró } (szintaktikai)

Bemenet:

```
pálya 5 5
jobbra 1
}
```

- Elvárt: `Szintaktikai hiba @3:1`
- Tényleges: `Szintaktikai hiba @3:1`
- Hibaüzenet: Szintaktikai hiba (3. sor, 1. oszlop): utasítás várt, de '}' jel érkezett
- Eredmény: **MEGFELELT**

## S08 – 'fal' beállítás az utasítások után (szintaktikai)

Bemenet:

```
pálya 5 5
jobbra 1
fal 2 2
```

- Elvárt: `Szintaktikai hiba @3:1`
- Tényleges: `Szintaktikai hiba @3:1`
- Hibaüzenet: Szintaktikai hiba (3. sor, 1. oszlop): a 'fal' beállítás csak a program elején, az utasítások előtt állhat
- Eredmény: **MEGFELELT**

## S09 – az 'ismételd' után hiányzik az ismétlésszám (szintaktikai)

Bemenet:

```
pálya 5 5
ismételd { jobbra }
```

- Elvárt: `Szintaktikai hiba @2:10`
- Tényleges: `Szintaktikai hiba @2:10`
- Hibaüzenet: Szintaktikai hiba (2. sor, 10. oszlop): kifejezés (szám, változó vagy zárójeles kifejezés) várt, de '{' jel érkezett
- Eredmény: **MEGFELELT**

## S10 – '==' értékadásként (szintaktikai)

Bemenet:

```
pálya 5 5
legyen a = 1
a == 3
```

- Elvárt: `Szintaktikai hiba @3:3`
- Tényleges: `Szintaktikai hiba @3:3`
- Hibaüzenet: Szintaktikai hiba (3. sor, 3. oszlop): '=' várt, de '==' jel érkezett
- Eredmény: **MEGFELELT**

## S11 – hiányzó pályamagasság (szintaktikai)

Bemenet:

```
pálya 5
jobbra
```

- Elvárt: `Szintaktikai hiba @2:1`
- Tényleges: `Szintaktikai hiba @2:1`
- Hibaüzenet: Szintaktikai hiba (2. sor, 1. oszlop): magasság (szám) várt, de 'jobbra' kulcsszó érkezett
- Eredmény: **MEGFELELT**

## S12 – 'szabad' irány nélkül (szintaktikai)

Bemenet:

```
pálya 5 5
ha szabad { jobbra }
```

- Elvárt: `Szintaktikai hiba @2:11`
- Tényleges: `Szintaktikai hiba @2:11`
- Hibaüzenet: Szintaktikai hiba (2. sor, 11. oszlop): irány (fel, le, balra vagy jobbra) várt, de '{' jel érkezett
- Eredmény: **MEGFELELT**

## M01 – nem deklarált változó használata (szemantikai)

Bemenet:

```
pálya 5 5
jobbra x
```

- Elvárt: `Szemantikai hiba @2:8`
- Tényleges: `Szemantikai hiba @2:8`
- Hibaüzenet: Szemantikai hiba (2. sor, 8. oszlop): nem deklarált változó: 'x'
- Eredmény: **MEGFELELT**

## M02 – változó újradeklarálása ugyanabban a blokkban (szemantikai)

Bemenet:

```
pálya 5 5
legyen a = 1
legyen a = 2
```

- Elvárt: `Szemantikai hiba @3:1`
- Tényleges: `Szemantikai hiba @3:1`
- Hibaüzenet: Szemantikai hiba (3. sor, 1. oszlop): 'a' már deklarálva van ebben a blokkban
- Eredmény: **MEGFELELT**

## M03 – értékadás nem deklarált változónak (szemantikai)

Bemenet:

```
pálya 5 5
b = 3
```

- Elvárt: `Szemantikai hiba @2:1`
- Tényleges: `Szemantikai hiba @2:1`
- Hibaüzenet: Szemantikai hiba (2. sor, 1. oszlop): nem deklarált változó: 'b'
- Eredmény: **MEGFELELT**

## M04 – fal a pályán kívül (szemantikai)

Bemenet:

```
pálya 4 4
fal 5 1
```

- Elvárt: `Szemantikai hiba @2:1`
- Tényleges: `Szemantikai hiba @2:1`
- Hibaüzenet: Szemantikai hiba (2. sor, 1. oszlop): a (5,1) mező a 4×4 méretű pályán kívül van
- Eredmény: **MEGFELELT**

## M05 – a start falra esik (szemantikai)

Bemenet:

```
pálya 5 5
start 2 2
fal 2 1 2 3
```

- Elvárt: `Szemantikai hiba @2:1`
- Tényleges: `Szemantikai hiba @2:1`
- Hibaüzenet: Szemantikai hiba (2. sor, 1. oszlop): a kezdőmező (2, 2) falra esik
- Eredmény: **MEGFELELT**

## M06 – csak olvasható változó (poz_x) módosítása (szemantikai)

Bemenet:

```
pálya 5 5
poz_x = 3
```

- Elvárt: `Szemantikai hiba @2:1`
- Tényleges: `Szemantikai hiba @2:1`
- Hibaüzenet: Szemantikai hiba (2. sor, 1. oszlop): 'poz_x' csak olvasható, nem kaphat értéket
- Eredmény: **MEGFELELT**

## M07 – nullával osztás (konstans osztó) (szemantikai)

Bemenet:

```
pálya 5 5
legyen a = 4 / 0
```

- Elvárt: `Szemantikai hiba @2:14`
- Tényleges: `Szemantikai hiba @2:14`
- Hibaüzenet: Szemantikai hiba (2. sor, 14. oszlop): nullával való osztás
- Eredmény: **MEGFELELT**

## M08 – a blokkban deklarált változó a blokkon kívül nem látszik (szemantikai)

Bemenet:

```
pálya 5 5
ismételd 2 { legyen k = 1 }
jobbra k
```

- Elvárt: `Szemantikai hiba @3:8`
- Tényleges: `Szemantikai hiba @3:8`
- Hibaüzenet: Szemantikai hiba (3. sor, 8. oszlop): nem deklarált változó: 'k'
- Eredmény: **MEGFELELT**

## M09 – átlós fal (szemantikai)

Bemenet:

```
pálya 5 5
fal 0 0 2 2
```

- Elvárt: `Szemantikai hiba @2:1`
- Tényleges: `Szemantikai hiba @2:1`
- Hibaüzenet: Szemantikai hiba (2. sor, 1. oszlop): a fal csak vízszintes vagy függőleges szakasz lehet
- Eredmény: **MEGFELELT**

## F01 – a robot kilépne a pályáról (futási)

Bemenet:

```
pálya 3 3
jobbra 5
```

- Elvárt: `Futási hiba @2:1`
- Tényleges: `Futási hiba @2:1`
- Hibaüzenet: Futási hiba (2. sor, 1. oszlop): a robot kilépne a pályáról a (3,0) mezőre
- Eredmény: **MEGFELELT**

## F02 – a robot falba ütközik (futási)

Bemenet:

```
pálya 5 5
fal 2 0
jobbra 3
```

- Elvárt: `Futási hiba @3:1`
- Tényleges: `Futási hiba @3:1`
- Hibaüzenet: Futási hiba (3. sor, 1. oszlop): a robot falba ütközött a (2,0) mezőn
- Eredmény: **MEGFELELT**

## F03 – nullával osztás futás közben (változó osztó) (futási)

Bemenet:

```
pálya 5 5
legyen n = 0
jobbra 4 / n
```

- Elvárt: `Futási hiba @3:10`
- Tényleges: `Futási hiba @3:10`
- Hibaüzenet: Futási hiba (3. sor, 10. oszlop): nullával való osztás
- Eredmény: **MEGFELELT**

## F04 – végtelen ciklus (művelet-korlát) (futási)

Bemenet:

```
pálya 5 5
amíg 1 == 1 { }
```

- Elvárt: `Futási hiba @2:1`
- Tényleges: `Futási hiba @2:1`
- Hibaüzenet: Futási hiba (2. sor, 1. oszlop): túl sok művelet (20000) – valószínűleg végtelen ciklus
- Eredmény: **MEGFELELT**

## F05 – negatív lépésszám (futási)

Bemenet:

```
pálya 5 5
legyen n = 0 - 2
jobbra n
```

- Elvárt: `Futási hiba @3:1`
- Tényleges: `Futási hiba @3:1`
- Hibaüzenet: Futási hiba (3. sor, 1. oszlop): a lépésszám nem lehet negatív (-2)
- Eredmény: **MEGFELELT**
