# Η μορφή κειμένου για τη μεταγραφή

Κάθε σειρά του βιβλίου γράφεται σε δύο γραμμές: πρώτα οι χαρακτήρες, μετά οι συλλαβές με `>` μπροστά. Χωρίζονται με κενά και είναι ίσοι σε πλήθος. Έλεγχος και παραγωγή:

```
python keimeno2byzx.py metagrafi.txt
python keimeno2byzx.py metagrafi.txt "Έξοδος.byzx"
```

Το πρώτο μόνο ελέγχει. Το δεύτερο γράφει και το αρχείο, ακόμη κι αν έμειναν παρατηρήσεις, γι' αυτό διάβασέ τες.

## Παράδειγμα

```
@τίτλος Τῇ ΙΕ΄ Δεκεμβρίου. Τοῦ ἁγίου Ἐλευθερίου
@κομμάτι Ἀπολυτίκιον. Πρὸς τὸν Συνάναρχον Λόγον
@ήχος 5010 Quick
@αρχή Κε
I O O I A P.kb A A
> Ι^ ε ρε ων πο δη ρει κα
```

## Εντολές

| Εντολή | Τι κάνει |
|---|---|
| `@τίτλος …`, `@κομμάτι …`, `@σημείωση …` | κόκκινος τίτλος, υπότιτλος, μικρή σημείωση σε παρένθεση |
| `@ήχος ΑΡΙΘΜΟΣ [Quick ή Quicker]` | αρχική μαρτυρία από τον πίνακα ήχων παρακάτω, με προαιρετική χρονική αγωγή |
| `@αρχή Πα` | ο φθόγγος από όπου μετριούνται οι φωνές. `Νη΄` για την πάνω επταφωνία, `Δι,` για την κάτω |
| `// …` | σχόλιο που αγνοείται |

## Συλλαβές

- `-` ο χαρακτήρας συνεχίζει την προηγούμενη συλλαβή (μέλισμα).
- `Ι^` ή `Ι^ε` αρχίγραμμα. Αρχίζει και νέα σειρά.
- `_` κενό μέσα στην ίδια συλλαβή.

## Σημάδια χωρίς συλλαβή

- `V` βαρεία πριν από τον επόμενο χαρακτήρα.
- `VD` βαρεία με απλή (παύση), `X` σταυρός, `BR` αναπνοή, `END` τέλος κομματιού (δεν γράφει τίποτα).
- `T=Quick` χρονική αγωγή μέσα στο μέλος, `RUB=το_τρίτον` κόκκινη οδηγία.
- `M=Π` μαρτυρία που τυπώνει το βιβλίο (Ν Π Β Γ Δ Κ Ζ). Εδώ γίνεται ο έλεγχος των φωνών. Με φθορά: `M=Δ.fSΔ`.
- `M=Δ!` χειροκίνητη μαρτυρία, όταν το βιβλίο εννοεί κάτι που οι φωνές δεν βγάζουν. Δεν ελέγχεται.

## Χαρακτήρες

| Κωδικός | Όνομα στο Neanes | Φωνές |
|---|---|---|
| `I` | Ison | +0 |
| `O` | Oligon | +1 |
| `P` | Petasti | +1 |
| `Kk` | Kentemata | +1 |
| `A` | Apostrophos | -1 |
| `E` | Elaphron | -2 |
| `H` | Hyporoe | -2 |
| `HAM` | Hamili | -4 |
| `EA` | ElaphronPlusApostrophos | -3 |
| `RE` | RunningElaphron | -2 |
| `IA` | IsonPlusApostrophos | -1 |
| `HE` | HamiliPlusElaphron | -6 |
| `HEA` | HamiliPlusElaphronPlusApostrophos | -7 |
| `HaA` | HamiliPlusApostrophos | -5 |
| `OK` | OligonPlusKentemata | +2 |
| `KO` | KentemataPlusOligon | +2 |
| `OIK` | OligonPlusIsonPlusKentemata | +1 |
| `OAK` | OligonPlusApostrophosPlusKentemata | +0 |
| `OEK` | OligonPlusElaphronPlusKentemata | -1 |
| `OHK` | OligonPlusHyporoePlusKentemata | -1 |
| `ORK` | OligonPlusRunningElaphronPlusKentemata | -1 |
| `OEAK` | OligonPlusElaphronPlusApostrophosPlusKentemata | -2 |
| `OHaK` | OligonPlusHamiliPlusKentemata | -3 |
| `OI` | OligonPlusIson | +0 |
| `OA` | OligonPlusApostrophos | -1 |
| `OE` | OligonPlusElaphron | -2 |
| `Ob` | OligonPlusKentimaBelow | +2 |
| `Ok` | OligonPlusKentima | +2 |
| `Oa` | OligonPlusKentimaAbove | +3 |
| `OMK` | OligonKentimaMiddleKentimata | +3 |
| `OHr` | OligonPlusHypsiliRight | +4 |
| `OHl` | OligonPlusHypsiliLeft | +5 |
| `OHh` | OligonPlusHypsiliPlusKentimaHorizontal | +6 |
| `OHv` | OligonPlusHypsiliPlusKentimaVertical | +7 |
| `OHH` | OligonPlusDoubleHypsili | +8 |
| `OKHH` | OligonKentimataDoubleYpsili | +9 |
| `OHKr` | OligonPlusKentemataPlusHypsiliRight | +5 |
| `OHKl` | OligonPlusKentemataPlusHypsiliLeft | +6 |
| `PI` | PetastiWithIson | +0 |
| `PO` | PetastiPlusOligon | +2 |
| `PK` | PetastiPlusKentimaAbove | +3 |
| `PHr` | PetastiPlusHypsiliRight | +4 |
| `PHl` | PetastiPlusHypsiliLeft | +5 |
| `PHh` | PetastiPlusHypsiliPlusKentimaHorizontal | +6 |
| `PHv` | PetastiPlusHypsiliPlusKentimaVertical | +7 |
| `PHH` | PetastiPlusDoubleHypsili | +8 |
| `PA` | PetastiPlusApostrophos | -1 |
| `PE` | PetastiPlusElaphron | -2 |
| `PH` | PetastiPlusHyporoe | -2 |
| `PRE` | PetastiPlusRunningElaphron | -2 |
| `PEA` | PetastiPlusElaphronPlusApostrophos | -3 |

## Σημάδια πάνω στον χαρακτήρα

Μπαίνουν με τελεία: `O.g`, `P.kb.fΔ`. Κλάσμα μαζί με διπλή γράφεται ως τριπλή.

| Κωδικός | Όνομα στο Neanes |
|---|---|
| `k` | Klasma_Top |
| `kb` | Klasma_Bottom |
| `d1` | Hapli |
| `d2` | Dipli |
| `d3` | Tripli |
| `d4` | Tetrapli |
| `g` | Gorgon_Top |
| `gb` | Gorgon_Bottom |
| `gr` | GorgonDottedRight |
| `gl` | GorgonDottedLeft |
| `dg` | Digorgon |
| `tg` | Trigorgon |
| `ar` | Argon |
| `hem` | Hemiolion |
| `g2` | GorgonSecondary |
| `an` | Antikenoma |
| `ps` | Psifiston |
| `het` | HeteronConnecting |
| `hm` | Homalon |
| `hmc` | HomalonConnecting |
| `sh` | Sharp_2_Left |
| `fl` | Flat_2_Right |
| `yf` | YfenAbove |
| `bar` | MeasureBarRight |

`nΔ`, `nΠ` κ.λπ. είναι το μικρό κόκκινο γράμμα του φθόγγου πάνω από χαρακτήρα.

## Φθορές

| Κωδικός | Όνομα στο Neanes |
|---|---|
| `fΠ` | DiatonicPa |
| `fΒ` | DiatonicVou |
| `fΓ` | DiatonicGa |
| `fΔ` | DiatonicThi |
| `fΚ` | DiatonicKe |
| `fΖ` | DiatonicZo |
| `fΝ` | DiatonicNiHigh |
| `fΝl` | DiatonicNiLow |
| `fSΔ` | SoftChromaticThi |
| `fSΠ` | SoftChromaticPa |
| `fHΠ` | HardChromaticPa |
| `fHΔ` | HardChromaticThi |
| `fE` | Enharmonic |
| `fZ` | Zygos |
| `fGF` | GeneralFlat |
| `fGS` | GeneralSharp |

## Ήχοι

| Κωδικός | Ήχος | Κλίμακα | Φθόγγος | Πρότυπο Neanes |
|---|---|---|---|---|
| `100` | α΄ | διατονική | Πα | 100 |
| `101` | α΄ | διατονική | Κε | 101 |
| `1010` | α΄ | διατονική | Κε | 101 |
| `1011` | α΄ | διατονική | Κε | 101 |
| `103` | α΄ | μαλακή χρωματική | Κε | 103 |
| `104` | α΄ | διατονική | Πα | 104 |
| `200` | β΄ | μαλακή χρωματική | Δι | 200 |
| `201` | β΄ | μαλακή χρωματική | Βου | 201 |
| `202` | β΄ | σκληρή χρωματική | Πα | 202 |
| `203` | β΄ | σκληρή χρωματική | Βου | 203 |
| `300` | γ΄ | διατονική | Γα | 300 |
| `3001` | γ΄ | διατονική | Γα | 300 |
| `3003` | γ΄ | διατονική | Γα | 300 |
| `301` | γ΄ | διατονική | Γα | 301 |
| `3011` | γ΄ | διατονική | Γα | 301 |
| `3020` | γ΄ | διατονική | Γα | 302 |
| `3021` | γ΄ | διατονική | Πα | 302 |
| `400` | δ΄ | διατονική | Δι | 400 |
| `4003` | δ΄ | διατονική | Δι | 400 |
| `401` | δ΄ | μαλακή χρωματική | Δι | 401 |
| `402` | δ΄ | διατονική | Πα | 402 |
| `403` | δ΄ | διατονική | — | 403 |
| `404` | δ΄ | διατονική | Βου | 404 |
| `405` | δ΄ | σκληρή χρωματική | Δι | 405 |
| `500` | πλ. α΄ | διατονική | Πα | 500 |
| `5001` | πλ. α΄ | διατονική | Πα | 500 |
| `5002` | πλ. α΄ | διατονική | Πα | 500 |
| `501` | πλ. α΄ | διατονική | Κε | 501 |
| `5010` | πλ. α΄ | διατονική | Κε | 501 |
| `503` | πλ. α΄ | διατονική | Πα | 503 |
| `506` | πλ. α΄ | διατονική | Πα | 506 |
| `600` | πλ. β΄ | σκληρή χρωματική | Πα | 600 |
| `601` | πλ. β΄ | μαλακή χρωματική | Βου | 601 |
| `602` | πλ. β΄ | μαλακή χρωματική | Βου | 602 |
| `6020` | πλ. β΄ | μαλακή χρωματική | Δι | 602 |
| `603` | πλ. β΄ | σκληρή χρωματική | Πα | 603 |
| `6030` | πλ. β΄ | σκληρή χρωματική | Πα | 604 |
| `604` | πλ. β΄ | σκληρή χρωματική | Πα | 604 |
| `6D` | πλ. β΄ | σκληρή χρωματική | Δι | 600 |
| `6K` | πλ. β΄ | μαλακή χρωματική | Κε | 602 |
| `6N` | πλ. β΄ | μαλακή χρωματική | Νη | 602 |
| `700` | βαρύς | διατονική | Γα | 700 |
| `701` | βαρύς | διατονική | Ζω | 701 |
| `7020` | βαρύς | διατονική | Ζω | 701 |
| `7030` | βαρύς | διατονική | Ζω | 701 |
| `7031` | βαρύς | διατονική | Ζω | 701 |
| `800` | πλ. δ΄ | διατονική | Νη | 800 |
| `801` | πλ. δ΄ | διατονική | — | 801 |
| `8010` | πλ. δ΄ | διατονική | Γα | 801 |
