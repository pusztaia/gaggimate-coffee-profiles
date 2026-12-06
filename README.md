# Coffee Profiles V2 – Bluetooth Scale Edition

GaggiMate Pro JSON profilok grafikus előnézettel.

**Jelenlegi verzió:** V2 – Bluetooth Scale Edition (BOOKOO Themis Ultra aktív)

A JSON profilokat a GaggiMate Web UI-ban lehet importálni: **Profiles → Import**.

---

## Setup

- **Machine:** Gaggia Classic Pro 2025 + GaggiMate Pro
- **Grinder:** DF64V Gen 2
- **Burrs:** SSP Sweet Lab Espresso V3
- **Basket:** IMS B682TH24.5M
- **Puck screen:** IMS E&B Lab puck diffuser screen, Ø 2.4 mm, 253 holes (DS58.5)
- **RPM:** 1200 baseline
- **Grinder scale:** 0–90, egész jelölések
- **Scale:** BOOKOO Themis Ultra (Bluetooth, aktív)
- **Stop mód:** beverage weight (V2 profilok) / időalapú (V1 profilok)

---

## Aktív profilok – V1 (Time Based)

| Kávé | Profil | JSON | Recept |
|---|---|---|---|
| Impresso - Kenya Wangera | Stable Start 38s 94.5C | [`wangera-manual-v2.json`](profiles/wangera/wangera-manual-v2.json) | [`wangera-recipe.md`](profiles/wangera/wangera-recipe.md) |
| Impresso - Burundi Mubuga | Melon Currant 38s | [`burundi-mubuga-manual.json`](profiles/burundi-mubuga/burundi-mubuga-manual.json) | [`burundi-mubuga-recipe.md`](profiles/burundi-mubuga/burundi-mubuga-recipe.md) |
| Impresso - Colombia Manos Juntas | Jam Mango 39s | [`colombia-manos-juntas-manual.json`](profiles/colombia-manos-juntas/colombia-manos-juntas-manual.json) | [`colombia-manos-juntas-recipe.md`](profiles/colombia-manos-juntas/colombia-manos-juntas-recipe.md) |
| Impresso - Kenya Kirinyaga PB | Tea Rose 37s | [`kirinyaga-manual.json`](profiles/kirinyaga/kirinyaga-manual.json) | [`kirinyaga-recipe.md`](profiles/kirinyaga/kirinyaga-recipe.md) |
| 28 - Finca el Recreo Caturron | Flavor 42s | [`caturron-manual.json`](profiles/twenty-eight-caturron/caturron-manual.json) | [`twenty-eight-caturron-recipe.md`](profiles/twenty-eight-caturron/twenty-eight-caturron-recipe.md) |
| Impresso - El Salvador Ochupse | Grape Rose 31s 93C | [`el-salvador-ochupse-manual.json`](profiles/el-salvador-ochupse/el-salvador-ochupse-manual.json) | [`el-salvador-ochupse-recipe.md`](profiles/el-salvador-ochupse/el-salvador-ochupse-recipe.md) |

---

## Aktív profilok – V2 (Bluetooth Scale Edition)

| Kávé | V2 JSON | Target Yield | Safety Timeout |
|---|---|---:|---:|
| Impresso - Kenya Wangera | [`wangera-scale-v2.json`](profiles/wangera/wangera-scale-v2.json) | 42.0 g | 45 s |
| Impresso - Kenya Wangera (94.0 C) | [`wangera-scale-v1.json`](profiles/wangera/wangera-scale-v1.json) | 42.0 g | 45 s |
| Impresso - Burundi Mubuga | [`burundi-mubuga-scale-v4-fruity.json`](profiles/burundi-mubuga/burundi-mubuga-scale-v4-fruity.json) | 42.5 g | 64 s |
| Impresso - Colombia Manos Juntas | [`colombia-manos-juntas-scale.json`](profiles/colombia-manos-juntas/colombia-manos-juntas-scale.json) | 43.0 g | 47 s |
| Impresso - Kenya Kirinyaga PB | [`kirinyaga-scale.json`](profiles/kirinyaga/kirinyaga-scale.json) | 43.0 g | 45 s |
| 28 - Finca el Recreo Caturron | [`caturron-scale.json`](profiles/twenty-eight-caturron/caturron-scale.json) | 42.0 g | 50 s |
| Impresso - El Salvador Ochupse | [`el-salvador-ochupse-scale.json`](profiles/el-salvador-ochupse/el-salvador-ochupse-scale.json) | 41.0 g | 45 s |
| Impresso - Honduras Las Calaveras | [`honduras-las-calaveras-scale.json`](profiles/honduras-las-calaveras/honduras-las-calaveras-scale.json) | 39.0 g | 33 s |
| Bagira - Costa Rica Finca San Calletano | [`costa-rica-san-calletano-40s-scale-v1.json`](profiles/bagira-costa-rica-finca-san-calletano/costa-rica-san-calletano-40s-scale-v1.json) | 42.0 g | 40 s |
| Bagira - Ethiopia Halo Beriti | [`ethiopia-halo-beriti-39s-scale-v2.json`](profiles/bagira-halo-beriti/ethiopia-halo-beriti-39s-scale-v2.json) | 43.5 g | 39 s |
| Bagira - Kenya Kainamui AA | [`kenya-kii-aa-40s-scale-v1.json`](profiles/bagira-kenya-kainamui-aa/kenya-kii-aa-40s-scale-v1.json) | 43.0 g | 40 s |

### Saját helyi változatok (BenchMate generátor, gépi mentés)

A BenchMate generátorával készült, illetve a gépről 2026-12-05-én mentett profilok, a kávé saját mappájában, a többi változat mellett. A *gépen* jelölésű a gépen futó példány.

| Kávé | Változat | JSON | Dózis | Stop súly | Safety Timeout |
|---|---|---|---:|---:|---:|
| Bagira - Costa Rica Finca San Calletano | Modern Sweet · 18 g | [`costa-rica-san-calletano-modern-sweet-18g.json`](profiles/bagira-costa-rica-finca-san-calletano/costa-rica-san-calletano-modern-sweet-18g.json) | 18 g | 36.5 g | 48 s |
| Bagira - Costa Rica Finca San Calletano | Modern Sweet · 19 g | [`costa-rica-san-calletano-modern-sweet-19g.json`](profiles/bagira-costa-rica-finca-san-calletano/costa-rica-san-calletano-modern-sweet-19g.json) | 19 g | 38.6 g | 48 s |
| Bagira - Ethiopia Halo Beriti | Bloom & Decline · 19 g | [`ethiopia-halo-beriti-bloom-decline-19g.json`](profiles/bagira-halo-beriti/ethiopia-halo-beriti-bloom-decline-19g.json) | 19 g | 40.7 g | 57 s |
| Bagira - Ethiopia Halo Beriti | Scale V2 · őrlés 12 | [`ethiopia-halo-beriti-grind12-v2.json`](profiles/bagira-halo-beriti/ethiopia-halo-beriti-grind12-v2.json) | 19 g | 42.0 g | 54 s |
| Bagira - Kenya Kainamui AA | Bloom & Decline · 20 g / 44 g | [`kenya-kainamui-aa-bloom-decline-20g-44g.json`](profiles/bagira-kenya-kainamui-aa/kenya-kainamui-aa-bloom-decline-20g-44g.json) | 20 g | 42.5 g | 55 s |
| Bagira - Kenya Kainamui AA | Bloom & Decline · gépen | [`kenya-kainamui-aa-bloom-decline.json`](profiles/bagira-kenya-kainamui-aa/kenya-kainamui-aa-bloom-decline.json) | 20 g | 42.5 g | 58 s |
| Impresso - El Salvador Ochupse | Scale V3 · 18,5 g / 41 g | [`el-salvador-ochupse-93c-v3-18-5g.json`](profiles/el-salvador-ochupse/el-salvador-ochupse-93c-v3-18-5g.json) | 18.5 g | 41.0 g | 50 s |
| Impresso - El Salvador Ochupse | Modern Sweet · 19 g | [`el-salvador-ochupse-modern-sweet-19g.json`](profiles/el-salvador-ochupse/el-salvador-ochupse-modern-sweet-19g.json) | 19 g | 43.0 g | 43 s |
| Impresso - Honduras Las Calaveras | Modern Sweet · 19 g | [`honduras-las-calaveras-modern-sweet-19g.json`](profiles/honduras-las-calaveras/honduras-las-calaveras-modern-sweet-19g.json) | 19 g | 38.6 g | 44 s |
| Impresso - Honduras Las Calaveras | Modern Sweet · gépen | [`honduras-las-calaveras-modern-sweet-machine.json`](profiles/honduras-las-calaveras/honduras-las-calaveras-modern-sweet-machine.json) | 19 g | 38.6 g | 44 s |
| Impresso - Kenya Kirinyaga PB | Bloom & Decline · 18 g | [`kirinyaga-bloom-decline-18g.json`](profiles/kirinyaga/kirinyaga-bloom-decline-18g.json) | 18 g | 38.1 g | 56 s |
| Impresso - Kenya Kirinyaga PB | Bloom & Decline · 19 g | [`kirinyaga-bloom-decline-19g.json`](profiles/kirinyaga/kirinyaga-bloom-decline-19g.json) | 19 g | 44.1 g | 55 s |

---

## Általános (nem kávé-specifikus) profilok

| Profil | Leírás | JSON | Recept |
|---|---|---|---|
| 9 Bar Espresso | Klasszikus 9 baros baseline | [`profile-9bar.json`](profiles/9-bar/profile-9bar.json) | [`9-bar-recipe.md`](profiles/9-bar/9-bar-recipe.md) |
| Cremina lever machine | Sötét pörkölésű, testes, édes, leveres espresso | [`profile-lever.json`](profiles/cremina-lever/profile-lever.json) | [`cremina-lever-recipe.md`](profiles/cremina-lever/cremina-lever-recipe.md) |
| Damian's LM Leva | Modern specialty, világos-közepes pörköléshez | [`profile-lmleva.json`](profiles/damians-lm-leva/profile-lmleva.json) | [`damians-lm-leva-recipe.md`](profiles/damians-lm-leva/damians-lm-leva-recipe.md) |
| Adaptive v2 | Univerzális, adaptív preinfusion, light-to-medium pörköléshez | [`profile-adapt.json`](profiles/adaptive-v2/profile-adapt.json) | [`adaptive-v2-recipe.md`](profiles/adaptive-v2/adaptive-v2-recipe.md) |
| PID Calibration v2.1 | Utility, kávé nélkül: 10 perc tartás, szimulált lövések visszatöltéssel (24 perc) | [`pid-calibration-v2-1.json`](profiles/pid-calibration/pid-calibration-v2-1.json) | [`pid-calibration-recipe.md`](profiles/pid-calibration/pid-calibration-recipe.md) |

---

## Bluetooth Scale Edition

### Támogatott hardver

- **GaggiMate Pro** – espresso vezérlő Gaggia Classic Pro 2025 gépen
- **BOOKOO Themis Ultra** – Bluetooth espresso mérleg

### Bluetooth kapcsolat

A GaggiMate Pro a BOOKOO Themis Ultra mérleggel Bluetooth-on kommunikál. A párosítást a GaggiMate Web UI-ban kell elvégezni. Részletes leírás: [`bluetooth-scale-workflow.md`](docs/equipment/bluetooth-scale-workflow.md)

### Automatikus shot stop

A V2 profilok beverage weight alapján állítják meg a shotot:

1. A mérleg méri a csészébe folyó kávé súlyát (beverage weight)
2. Amikor eléri a profil `stop_at_g` értékét, a GaggiMate Pro leállítja a pumpát
3. Ha a Bluetooth kapcsolat megszakad, a safety timeout lép életbe

### Stop workflow összehasonlítás

| | V1 (Time Based) | V2 (Scale Edition) |
|---|---|---|
| Shot stop | Időalapú (38-42 s) | Beverage weight (gramm) |
| Mérleg | Manuális figyelés | Automatikus Bluetooth stop |
| Konzisztencia | Variábilis (flow-függő) | Reprodukálható hozam |
| Fallback | Nincs | Safety timeout (45-50 s) |

### V2 workflow

1. Mérleg bekapcsolás és kalibráció (tare)
2. GaggiMate Web UI: Bluetooth mérleg csatlakoztatás
3. V2 profil betöltése és importálása
4. Portafilter behelyezése, csésze a mérlegre
5. Shot indítása – a GaggiMate automatikusan megáll a céltömegnél

Részletes workflow: [`bluetooth-scale-workflow.md`](docs/equipment/bluetooth-scale-workflow.md)

### Firmware viselkedés (GaggiMate 1.9.0)

A `targets` tömb **fázis szintű** — minden phase-hez külön definiálható. A V2 profilok az extraction fázisba helyezik a `volumetric` target-et:

- A target minden 100 ms-ban kiértékelődik
- Ha a mért beverage weight eléri a beállított értéket, a fázis azonnal véget ér
- `pro` típusnál a `duration` mindig **hard cap** (safety fallback): ha a scale nem csatlakozik vagy a target nem tüzel, a duration zárja a fázist
- A `volumetric` target csak aktív Bluetooth scale + brew-by-weight mód esetén működik

---

## Grafikonok

A weboldal a profilgrafikonokat közvetlenül a JSON profilokból rajzolja ki, ezért PNG grafikonokat nem tárolunk a repóban.

Ha mégis kell egy kép (például megosztáshoz), a `tools/render_gaggimate_profiles.py` (matplotlib szükséges) helyben elkészíti a JSON mellé `{json-stem}-profile.png` néven:

```bash
python3 tools/render_gaggimate_profiles.py profiles/wangera/wangera-manual-v2.json
```

Az így készült PNG-ket a `.gitignore` kizárja, nem kerülnek commitba.

---

## Az index.html katalógusa

Az `index.html` nem tartalmaz kézzel írt profilkártyákat: minden kártyát a `profiles/catalog.json`-ból épít fel futásidőben. A katalógust a `tools/build_catalog.py` generálja a `profiles/*` mappák tartalmából:

```bash
python3 tools/build_catalog.py            # profiles/catalog.json frissítése
python3 tools/build_catalog.py --check    # csak ellenőrzés, hiba esetén exit 1
```

Ez commitkor automatikusan lefut egy git pre-commit hook-on keresztül (a hook maga nincs git alatt verziózva, friss klónozás után újra kell telepíteni):

```bash
cp tools/git-hooks/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
```

Így egy új kávé mappa hozzáadásakor elég a JSON/recipe/changelog fájlokat elhelyezni — az `index.html`-hez nem kell hozzányúlni.

---

## Könyvtárszerkezet

| Mappa | Tartalom |
|---|---|
| gyökér | a weboldal oldalai (`index.html`, `profile.html`, …), `manifest.json`, `sw.js`, `README.md`, `CHANGELOG.md` |
| [`profiles/`](profiles/) | kávénként egy mappa (JSON profilok, recept, changelog) + `catalog.json` |
| [`docs/`](docs/) | útmutatók téma szerint: `profiles/` (profilok), `brewing/` (főzés, daráló, víz), `equipment/` (gép, mérleg), `coffee/` (kávéismeret); angol változat a magyar mellett: `*.en.md` |
| [`knowledge/`](knowledge/) | espresso tudásbázis (angol, magyar: `knowledge/hu/`, mélyreferencia: `knowledge/reference/`) |
| [`assets/`](assets/) | a weboldal stílusai, szkriptjei, betűi és ikonjai |
| [`schema/`](schema/) | profil- és shot-séma, GaggiMate WebSocket API |
| [`shot-logs/`](shot-logs/) | shot logok letöltése és megjelenítése |
| [`templates/`](templates/) | sablonok új kávé dokumentálásához |
| [`tools/`](tools/) | katalógus, ellenőrzés (`validate_repo.py`, böngészőben `check_ui.py`), kézi PNG-renderelő |
| [`development/`](development/) | fejlesztési tervek és specifikációk |

## Dokumentumok

| Fájl | Tartalom |
|---|---|
| [`bluetooth-scale-workflow.md`](docs/equipment/bluetooth-scale-workflow.md) | Párosítás, kalibráció, shot workflow, troubleshooting |
| [`brew-guidelines.md`](docs/brewing/brew-guidelines.md) | Dial-in, dózis, arány, hozam, shot értékelés |
| [`summary.md`](docs/profiles/summary.md) | Összes profil összefoglalója |
| [`file-naming.md`](docs/profiles/file-naming.md) | Fájlelnevezési konvenció |
| [`CHANGELOG.md`](CHANGELOG.md) | Projekt szintű változásnapló |
| [`speciality-kave-feldolgozasok.md`](docs/coffee/speciality-kave-feldolgozasok.md) | Kávé feldolgozási módszerek |
| [`setup.md`](docs/equipment/setup.md) | Gép és daráló beállítások |
| [`kaveviz-5l-epsom-bikarbonat.md`](docs/brewing/kaveviz-5l-epsom-bikarbonat.md) | Kávévíz recept 5 literes desztillált vízhez (Epsom-só + szódabikarbóna) |
| [`shot-logs/GaggiMate-Shot-Downloader-HOWTO.md`](shot-logs/GaggiMate-Shot-Downloader-HOWTO.md) | GaggiMate shot logok letöltése és grafikus megtekintése (`shot-viewer.html`) |

---

## Licenc és források

Ez a projekt a **Creative Commons Nevezd meg! – Nem kereskedelmi – Így add tovább 4.0 (CC BY-NC-SA 4.0)** licenc alatt áll, lásd a [`LICENSE`](LICENSE) fájlt. Másolható, módosítható és megosztható a szerző megnevezésével, nem kereskedelmi célra, azonos licenccel.
*(English: CC BY-NC-SA 4.0, see [`LICENSE`](LICENSE): share and adapt with attribution, non-commercially, under the same licence.)*

Miért ez a licenc: a profil-séma és a gép protokolljának leírása (`schema/`) a **GaggiMate firmware** ([jniebuhr/gaggimate](https://github.com/jniebuhr/gaggimate)) forrásából és sémáiból készült, a firmware pedig CC BY-NC-SA 4.0 alatt áll; az átdolgozás ugyanezt a licencet örökli. A GaggiMate név és a firmware a saját szerzőié, ez a projekt nem hivatalos, és nem a GaggiMate fejlesztőinek műve.

| Rész | Forrás / licenc |
|---|---|
| `schema/profile.json`, `schema/shot_history.json`, `schema/shot_notes.json`, `schema/websocket-api.yaml` | A GaggiMate firmware formátumai alapján, annak forráshivatkozásaival; CC BY-NC-SA 4.0 |
| `shot-logs/gaggimate_shots_to_json.py` | A firmware `.slog` formátuma (`src/display/models/shot_log_format.h`) alapján |
| `assets/fonts/` (Figtree, Newsreader) | SIL Open Font License 1.1, lásd [`LICENSE-Figtree.txt`](assets/fonts/LICENSE-Figtree.txt) és [`LICENSE-Newsreader.txt`](assets/fonts/LICENSE-Newsreader.txt) |
| Profilok, receptek, tudásbázis, oldal | Saját munka, CC BY-NC-SA 4.0 |

---

## GitHub megjegyzés

A Markdownban relatív képhivatkozásokat használunk. Minden fájlnév egyedi (tartalmazza a profil nevét), így GitHub-ra gond nélkül feltölthető.
