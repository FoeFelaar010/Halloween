# Kersthuisje lasersnijden (3 mm hout)

| In elkaar | Uit elkaar | Geverfd |
|---|---|---|
| ![in elkaar](huisje_in_elkaar.png) | ![uit elkaar](huisje_uit_elkaar.png) | ![geverfd](huisje_geverfd_kerst.png) |

**Maten:** 40 × 50 mm grondvlak (gevel 40 mm breed, zijkant 50 mm lang). De muren zijn 40 mm hoog en de nok zit 24 mm hoger, dus het huisje is in totaal ongeveer 64 mm hoog (onder de 65 mm).
Vier wanden en een zadeldak, geen vloer. Van binnen is het 34 × 44 mm, dus een LED-waxinelichtje (Ø 38 mm) past er niet onder. Neem een klein LED-lampje of mini-lichtje.

## Bestanden
| Bestand | Wat |
|---|---|
| `kersthuisje_1x.svg` | 1 huisje, 106 × 142 mm |
| `kersthuisje_plaat_600x400_15x.svg` | 15 huisjes op een plaat van 600 × 400 mm |
| `genereer_huisje.py` | maakt de bestanden opnieuw, met jouw houtdikte, kerf of plaatmaat |

Snijlijnen zijn rood (#FF0000) met een lijndikte van 0,1 mm. Alles is snijden, er wordt niets gegraveerd.

## Onderdelen (6 per huisje, maar 3 verschillende)
- **2× gevel** (voor/achter, met punt): elk heeft 2 lipjes bij de dakrand
- **2× zijwand** (vierkant)
- **2× dakdeel**: de twee delen zijn precies **hetzelfde**, dus leerlingen kunnen ze niet verwisselen

## Waarom het weinig hout kost
- Geen vloer en bijna geen overstek: 3 mm bij de dakgoot en 0 mm voor en achter (het dak sluit gelijk af met de gevel).
- Het dak staat op 45°. Daardoor staan de dakdelen haaks op elkaar en is de nok een gewone vingerverbinding. Je hebt dus geen extra nokbalk nodig.
- Op de plaat worden de gevels om en om gelegd (punt omhoog, punt omlaag), zodat ze in elkaars ruimte passen.
- Hout per huisje: ongeveer **108 cm²**.

## Bouwen (leerlingen)
1. Schuif een **zijwand** in een **gevel**. De vingers grijpen in elkaar.
2. Zet de tweede zijwand aan de andere kant.
3. Schuif de tweede gevel erop. Je hebt nu een kokertje van vier wanden.
4. Leg een **dakdeel** op de schuine kanten. De inkepingen bij de dakrand vallen over de lipjes van de gevels.
5. Leg het tweede dakdeel aan de andere kant. De vingers bij de nok schuiven in elkaar.
6. Zet het eventueel vast met een drupje houtlijm op de hoeken en de nok.

## Aanpassen voor jullie laser
Meet eerst het hout met een schuifmaat (3 mm triplex is vaak 2,8 tot 3,2 mm). Maak dan nieuwe bestanden:

```
python3 genereer_huisje.py --dikte 2.9 --kerf 0.15 --plaat 600x400
```

- `--kerf`: hoeveel de laser wegbrandt (standaard 0,1 mm). Zitten de vingers te los, maak de waarde groter. Gaan ze te stroef, maak hem kleiner.
- `--plaat 400x300`: zet zoveel mogelijk huisjes op die plaatmaat. Met `--aantal 8` kies je zelf hoeveel.
- `--wandhoogte`, `--breedte`, `--diepte`, `--dakoverstek`: andere maten.

Snij eerst **één** huisje als proef voordat je een hele plaat doet.
