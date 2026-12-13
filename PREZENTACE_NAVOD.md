# Dropper – Kompletní průvodce pro prezentaci v Unreal Engine 5.8

Tento tahák tě provede celým projektem **Dropper** od základního ovládání Unreal Editoru až po 5minutový scénář prezentace, se kterým učiteli jasně vysvětlíš herní mechaniky i Blueprinty.

> **Důležitý fakt pro učitele:** Hra **`dropper`** je **100% postavená v Blueprintech** (vizuálním skriptování v Unreal Engine). Neobsahuje žádný C++ kód – všechno se dá otevřít, rozkliknout a ukázat přímo v editoru.

---

## 1. Jak se zorientovat v Unreal Engine UI (první pomoc)

Když otevřeš projekt `dropper.uproject`, vidíš 4 hlavní okna:

| Kde v okně                     | Název                                | K čemu slouží                                                                                            |
| ------------------------------ | ------------------------------------ | -------------------------------------------------------------------------------------------------------- |
| **Uprostřed**                  | **Viewport**                         | Náhled aktuální mapy (`Lvl_Menu` nebo `Lvl_Well`). Můžeš se tu rozhlížet pravým tlačítkem myši + `WASD`. |
| **Nahoře (zelená šipka)**      | **Play (Alt + P)**                   | Spustí hru přímo v editoru. **Esc** hru ukončí a vrátí tě do editoru.                                    |
| **Dole (nebo `Ctrl + Space`)** | **Content Browser / Content Drawer** | Průzkumník všech souborů hry (mapy, Blueprinty, UI widgety, materiály, zvuky).                           |
| **Vpravo nahoře**              | **Outliner**                         | Seznam objektů aktuálně umístěných v otevřené mapě (světla, kamera, `BP_WellGenerator`...).              |
| **Vpravo dole**                | **Details**                          | Nastavení vlastností právě vybraného objektu nebo komponenty.                                            |

### Jak se vyznat uvnitř Blueprintu (po dvojkliku na libovolný `BP_*`)

Když dvakrát klikneš na jakýkoli Blueprint (např. `BP_GemPickup`), otevře se Blueprint Editor se 3 hlavními záložkami uprostřed nahoře:

1. **Viewport** – jak objekt vypadá ve 3D (např. fialový krystal, světlo, kolizní koule).
2. **Construction Script** – skript, který se spustí **při vytvoření** objektu nebo změně jeho nastavení v editoru.
3. **Event Graph** – hlavní logika hry! Všechny Blueprinty jsem vyčistil a srovnal **zleva doprava**, řetězce pod sebou, takže žádný uzel neleží přes jiný.
   - **Pohyb v grafu:** drž **pravé tlačítko myši** a táhni, kolečkem myši přibližuj/oddaluj.
   - **Levý panel (`My Blueprint`):**
     - **Functions** – pomocné funkce, do kterých je logika přehledně rozdělená (dvojklikem je otevřeš jako samostatnou záložku).
     - **Variables** – proměnné seskupené do logických kategorií (např. `Gunboots`, `Upgrades`, `Krystaly`, `AI & Laser`, `GameState`).
   - **Tlačítko `Compile` (vlevo nahoře):** zkontroluje a přeloží Blueprint (zelená fajfka = 0 chyb).
   - **Klávesa `C`:** pokud budeš chtít kdykoli přidat barevný rámeček (Comment Box), označ myší skupinu nodů a zmáčkni **`C`**.

---

## 2. Kde co v projektu najdeš (přesné složky)

Všechno hlavní je ve složce **`Content/Dropper/`** (a postava hráče v **`Content/FirstPerson/Blueprints/`**):

### Mapy (`Content/Dropper/Maps/`)

- **`Lvl_Menu`** – výchozí mapa s 3D pozadím a hlavním menu (tady hru spusť před učitelem přes `Alt + P`).
- **`Lvl_Well`** – hlavní hrací mapa (nekonečná šachta), obsahuje položený **`BP_WellGenerator`**.

### Herní Blueprinty (`Content/Dropper/Blueprints/`)

- **`BP_WellGenerator`** – sleduje pozici hráče a průběžně pod ním spawnuje 10m kusy šachty (`BP_WellSection`) a každých ~95–180 m bezpečnou zónu (`BP_SafeZone`). Také dynamicky zvyšuje maximální rychlost pádu s hloubkou.
- **`BP_WellSection`** – jeden 10metrový prstenec šachty. Na `BeginPlay` (od -25 m hlouběji) s 60% šancí spawnuje fialový krystal (`SpawnGemCrystal`) a od -55 m náhodnou překážku (`SpawnRandomObstacle`). Nad hráčem se sám ničí, aby nezabíral paměť.
- **`BP_GemPickup`** – náš nový sběratelný **fialový krystal** (`SM_GemCrystal` + svítící `M_GemCrystal` + fialové `PointLight`). Při dotyku s hráčem zavolá `CollectGem(1)`.
- **`BP_Obstacle_Drone`** – nejpokročilejší nepřítel: hlídkuje, sleduje hráče, má 3-stavovou laserovou AI (`CanEngagePlayer`, `UpdateHoverAndPatrol`, `UpdateLaserAttack`), střílí plazmové střely (`BP_DroneProjectile`), dá se zničit střelbou nebo skokem na hlavu (_stomp_), čímž spustí `OnDroneDestroyed` (8-bit zvuk + částice + krystal).
- **`BP_Obstacle_Fan`**, **`BP_Obstacle_Beam`**, **`BP_Obstacle_Block`** – mechanické překážky (točící se turbína, ocelový trám, pancéřovaný blok). Sdílejí přehlednou funkci `HandleMeshOverlap`.
- **`BP_PlayerProjectile`** & **`BP_DroneProjectile`** – střely hráče (od bot) a dronů. Střela hráče používá `SphereTraceByChannel` pro přesnou detekci zásahu drona.
- **`BP_SafeZone`** – zpomalovací hologramový kruh rozdělený do 4 barevných kvadrantů. Vybere 4 náhodné upgrady z 12, zobrazí jejich ikonu, název i český popis efektu (`SetupQuadrant`) a při průletu aplikuje vybraný upgrade.
- **`BP_DropperGameMode`** – řídí start hry, spawnuje `WBP_HUD`, přepíná 8-bit hudbu mezi šachtou a SafeZone (`EnterSafeZone` / `ExitSafeZone`), řeší smrt (`PlayerDied`) a ukládá rekordy (`SaveAndShowGameOver`).
- **`BP_DropperSave`** – SaveGame objekt ukládající `BestDepth`, `LastDepth`, `GamesPlayed`, `TotalDepth`, `LastGems`, `LastScore`, `BestScore`.

### Postava hráče (`Content/FirstPerson/Blueprints/`)

- **`BP_FirstPersonCharacter`** – ovládání ve vzduchu (**WASD** + myš), **Gunboots** (střelba botami dolů s rekoilem), funkce `CollectGem` (+1 náboj za každý krystal, za každých 10 krystalů +1 štít), `TryAbsorbHitWithShield` a `ApplyUpgrade` (všech 12 upgradů).

### UI Widgety (`Content/Dropper/UI/`)

- **`WBP_MainMenu`** – úvodní obrazovka se statistikami z `BP_DropperSave` a nápovědou ovládání.
- **`WBP_HUD`** – hloubka v metrech, rekord, náboje + pokrok krystalů (`0 / 10`), aktivní štít a hláška po sebrání upgradu.
- **`WBP_GameOver`** – obrazovka po smrti zobrazující dosaženou hloubku, bonusové body za krystaly (`+5 bodů` za krystal), celkové skóre a tlačítka `ZNOVU` / `MENU`.

### Materiály, 3D modely a 8-bit zvuky

- **`Content/Dropper/Meshes/SM_GemCrystal`** & **`Content/Dropper/Materials/M_GemCrystal`** – vlastní low-poly fazetovaný krystal a Fresnelův pulzující ametystový shader.
- **`Content/Dropper/Audio/SW_8bit_*`** – 10 nových 8-bit chiptune efektů a smyček hudby ve stylu _Downwell_.

---

## 3. Přehled všech 12 upgradů v SafeZone

Když proletíš SafeZone, čas se zpomalí (`0.55×`), přepne se klidná 8-bit hudba a podle toho, kterým ze 4 kvadrantů proletíš, získáš jeden z těchto upgradů:

| ID   | Název na hologramu | Popis na hologramu         | Co přesně dělá ve hře                                                                                                |
| ---- | ------------------ | -------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `0`  | **MULTI SHOT**     | `3x / 5x STRELY NARAZ`     | Zvýší úroveň zbraně (`WeaponType`): nejdřív 3 střely vedle sebe, podruhé 5 střel (další sebrání přidá `+2 MaxAmmo`). |
| `1`  | **OVERCLOCK**      | `+15% RYCHLOST STRELBY`    | Zrychlí kadenci gunboots (`FireCooldown × 0.85`, minimum `0.05 s`).                                                  |
| `2`  | **EXTRA AMMO**     | `+3 NABOJE DO BOT`         | Zvýší zásobník gunboots (`MaxAmmo + 3`) a hned dobije.                                                               |
| `3`  | **HOVER BOOST**    | `SILNEJSI ZPETNY RAZ`      | Zvýší zpětný ráz při výstřelu (`RecoilForce + 100`, max `480`), takže se udržíš déle ve vzduchu.                     |
| `4`  | **AIR CONTROL**    | `RYCHLEJSI UHYBANI`        | Zvýší ovladatelnost ve vzduchu (`AirControl + 0.15`, `MaxWalkSpeed + 120`).                                          |
| `5`  | **ENERGY SHIELD**  | `POHLTI 1 NARAZ`           | Přidá `+1` energetický štít (max 3). Při nárazu tě ochrání a dá `1.2 s` nesmrtelnosti.                               |
| `6`  | **AUTO REGEN**     | `NABOJE SE SAMY DOBIJI`    | Automaticky dobíjí 1 náboj během pádu (každý další level zrychluje dobíjení).                                        |
| `7`  | **HEAVY SLUG**     | `VETSI A RYCHLEJSI STRELY` | Zvětší dosah/poloměr střel (`BulletRadius + 18`) a jejich rychlost (`+400`).                                         |
| `8`  | **LOW GRAVITY**    | `-12% ZRYCHLENI PADU`      | Sníží gravitaci hráče (`BaseGravityScale × 0.88`, min `0.3`).                                                        |
| `9`  | **COMPACT**        | `MENSI HITBOX HRACE`       | Zmenší poloměr kolizní kapsle hráče o 12 % (snazší průlet úzkými mezerami).                                          |
| `10` | **EMP STOMP**      | `SKOK NA DRONA = VYBUCH`   | Když skočíš na drona shora, zničí i okolní drony a jejich střely v okruhu `600 + 350 × level` cm.                    |
| `11` | **AIR BRAKES**     | `-15% MAX RYCHLOST PADU`   | Sníží maximální pádovou rychlost (`TerminalVelMult × 0.85`, min `0.45`).                                             |

---

## 4. Scénář 5minutové prezentace na Áčko

Postupuj přesně takhle krok za krokem:

### Krok 1: Ukázka hotové hry (~1,5 minuty)

1. Měj otevřenou mapu **`Lvl_Menu`** (`Content/Dropper/Maps/Lvl_Menu`).
2. Zmáčkni **`Alt + P`** (Play) a klikni na **`HRÁT`**.
3. Během pádu ukaž učiteli:
   - **Pohled dolů & ovládání (`WASD`)**,
   - **Gunboots** (levé tlačítko myši / `Mezerník` – střelba dolů tě brzdí a ničí drony),
   - **Fialové krystaly** (sbírání dobíjí náboje a po 10 krystalech přidá ochranný štít),
   - **8-bit chiptune hudba & efekty** (inspirace hrou _Downwell_),
   - **SafeZone** (zpomalení času, přepnutí hudby, 4 přehledné upgrady s popisky),
   - **Game Over** s výpočtem skóre `hloubka + krystaly × 5` a ukládáním rekordu.
4. Zmáčkni **`Esc`** pro návrat do editoru.

### Krok 2: Procedurální generátor šachty (~1 minuta)

1. Zmáčkni **`Ctrl + Space`** (otevře Content Drawer) a jdi do `Content/Dropper/Blueprints`.
2. Otevři **`BP_WellGenerator`**:
   - Ukaž v `EventGraph` smyčku `While`, která hlídá `NextZ > PlayerZ - SpawnAhead` a dynamicky spawnuje `BP_WellSection` a každých ~95–180 m `BP_SafeZone`.
   - Zmiň, že hloubka zároveň zvyšuje `TerminalVelocity` (hra postupně zrychluje).
3. Otevři **`BP_WellSection`**:
   - Ukaž funkci **`SpawnGemCrystal`** (60% šance na spawn krystalu v polárních souřadnicích) a **`SpawnRandomObstacle`** (překážky mají pivot v ose šachty, takže stačí náhodná rotace Yaw `0–360°`).
   - Ukaž v `EventTick`, že sekce 60 m nad hráčem se samy mažou (`DestroyActor`) → konstantní spotřeba paměti.

### Krok 3: Hráč, Gunboots a Upgrady (~1 minuta)

1. Otevři `Content/FirstPerson/Blueprints/BP_FirstPersonCharacter`.
2. Ukaž vlevo v panelu **My Blueprint** přehledné kategorie proměnných (`Gunboots`, `Upgrades`, `Krystaly`, `UI`).
3. Rozklikni funkce:
   - **`FireGunboots`** – spawnování projektilů dolů, multi-shot podle `WeaponType`, `LaunchCharacter` zpětný ráz směrem nahoru.
   - **`CollectGem`** – dobíjení nábojů a odměna `+1 Štít` každých 10 krystalů.
   - **`ApplyUpgrade`** – čistý `Switch on Int` pro všech 12 upgradů.

### Krok 4: AI Drona & Fialový Krystal (~1 minuta)

1. Otevři **`BP_Obstacle_Drone`**:
   - Vysvětli, že `EventGraph` je přehledně rozdělen do funkcí:
     - **`CanEngagePlayer`** (`LineTraceByChannel` hlídá viditelnost na hráče a neútočí skrz `BP_SafeZone`),
     - **`UpdateHoverAndPatrol`** (hlídkování nebo pronásledování hráče),
     - **`UpdateLaserAttack`** (3 stavy: `0` cooldown → `1` míření žlutým laserem → `2` zamknutí červeným laserem a výstřel `BP_DroneProjectile`),
     - **`HandleMeshOverlap`** (stomp shora vs. náraz do štítu / Game Over),
     - **`OnDroneDestroyed`** (Niagara částice + 8-bit zvuk + drop krystalu).
2. Otevři **`BP_GemPickup`** (záložka **Viewport**) a materiál **`M_GemCrystal`** (`Content/Dropper/Materials/`):
   - Ukaž vlastní 3D model fazetovaného krystalu (`SM_GemCrystal`) a v materiálu ukaž **Fresnel** okrajovou záři + **Time → Sine** pulzování v `Emissive Color`.

### Krok 5: UI a SaveGame (~30 sekund)

1. Otevři **`BP_DropperGameMode`** a funkci **`SaveAndShowGameOver`** – ukládání rekordů do `BP_DropperSave`.
2. Otevři **`Content/Dropper/UI/WBP_HUD`** – ukaž jak `EventTick` čte data z hráče a `UpdateStage2HUD` přepisuje texty štítu a toast notifikací.

---

## 5. Časté otázky učitele (a pohotové odpovědi)

- **„Proč se hra neseká, když je šachta nekonečná?“**
  _„Protože se pod hráčem spawnuje vždy jen 60 metrů dopředu a všechny segmenty, překážky i projektily, které jsou 60 metrů nad hráčem, se automaticky mažou (`DestroyActor`). V paměti je vždy jen pár desítek actorů.“_
- **„Jak funguje zaměřování dronů a proč na tebe nestřílí přes SafeZone?“**
  _„V `BP_Obstacle_Drone` funkce `CanEngagePlayer` nejprve zkontroluje, jestli mezi dronem a hráčem neleží `BP_SafeZone`, a pak pustí `LineTraceByChannel` na ověření přímé viditelnosti.“_
- **„Jak je řešený skok na hlavu drona (stomp) oproti kolizi z boku?“**
  _„Ve funkci `HandleMeshOverlap` kontroluju dvě podmínky: hráč musí padat dolů (`Velocity.Z < -50`) a být nad středem drona (`Player.Z > Drone.Z + 30`). Pak se odrazí nahoru a drona zničí místo toho, aby umřel.“_
- **„Odkud jsou modely, textury a zvuky?“**
  _„Modely šachty, překážek a fialového krystalu (`SM_GemCrystal`) jsou generované procedurálně vlastními Python skripty ve složce `SourceArt/Meshes`, 8-bit chiptune zvuky a hudba jsou syntetizované vlastním skriptem v `SourceArt/Audio` ve stylu Downwell, a zbytek textur je CC0 (Poly Haven / Kenney).“_
