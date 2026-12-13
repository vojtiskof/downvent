# Downvent

Semestrální projekt do předmětu **KIT/TPH – Tvorba počítačových her (2026/27)** na FIM UHK.

**Downvent** je 3D vertikální arkáda z pohledu první osoby inspirovaná hrou _Downwell_, implementovaná v Unreal Engine 5.8 prostřednictvím Blueprintů.

## Autoři

- Vojtěch Honzíček
- Zdeněk Pešek
- Samuel Mader

## Popis a herní mechaniky

Hráč sestupuje volným pádem nekonečnou válcovou šachtou o vnitřním průměru 15 m a vyhýbá se procedurálně generovaným překážkám a nepřátelům v prostředí omezeném exponenciální mlhou.

- **Procedurální generování a správa paměti (`BP_WellGenerator`, `BP_WellSection`):** Šachta se průběžně generuje po 10m segmentech minimálně 60 m pod hráčem a segmenty vzdálené více než 60 m nad hráčem se automaticky odstraňují.
- **Gunboots (`BP_FirstPersonCharacter`, `BP_PlayerProjectile`):** Střelba ve směru pohledu kamery na středový zaměřovač uděluje postavě svislý zpětný ráz vzhůru, čímž umožňuje regulovat rychlost pádu a ničit nepřátele pod sebou.
- **Krystaly a energetický štít (`BP_GemPickup`):** Sebrané krystaly doplňují munici (+1 náboj), přičítají body ke konečnému skóre (`hloubka [m] + krystaly * 5`) a za každých 10 krystalů přidávají jeden ochranný štít (max. 3).
- **Překážky a AI drona (`BP_Obstacle_Drone`):** Statické i rotující překážky doplňují drony s třístavovým laserovým zaměřováním. Drona lze zničit střelbou nebo dopadem shora (_stomp_).
- **Bezpečná zóna a upgrady (`BP_SafeZone`):** V náhodných intervalech (95–180 m) se objevuje zóna se zpomalením času i pádu (`700 cm/s`), kde si hráč průletem jednoho ze čtyř kvadrantů vybírá náhodné vylepšení ze sady 12 upgradů.

## Ovládání

| Vstup                           | Akce                                                 |
| ------------------------------- | ---------------------------------------------------- |
| `W` / `A` / `S` / `D`           | Horizontální pohyb v šachtě během pádu               |
| Pohyb myší                      | Rozhlížení v dolní polosféře a míření zaměřovačem    |
| Levé tlačítko myši / `Mezerník` | Střelba z gunboots a svislé přibrzdění zpětným rázem |
| `Esc`                           | Ukončení relace v editoru                            |

## Struktura repozitáře

- `Config/` – konfigurace projektu, vstupů a enginu
- `Content/Dropper/` – mapy (`Lvl_Menu`, `Lvl_Well`), herní Blueprinty, materiály, modely, UI widgety (`WBP_*`) a 8-bit audio
- `Content/FirstPerson/` – Blueprint postavy hráče (`BP_FirstPersonCharacter`) a kamera
- `SourceArt/` – procedurální Python skripty pro generování geometrie (`Meshes/`) a 8-bit audia (`Audio/`), zdrojové CC0 textury a modely
- `Docs/` – projektová dokumentace (`Dropper_TPH_Dokumentace.pdf`, zdrojové HTML a náhledy)

## Spuštění projektu

1. Otevřete `dropper.uproject` v **Unreal Engine 5.8**.
2. Výchozí mapa projektu je `Content/Dropper/Maps/Lvl_Menu`.
3. Spusťte hru v editoru klávesovou zkratkou `Alt + P`.

## Dokumentace

Kompletní projektová dokumentace včetně schémat architektury, časového vyhodnocení a výsledků vzájemného testování je dostupná v souboru [`Docs/Dropper_TPH_Dokumentace.pdf`](Docs/Dropper_TPH_Dokumentace.pdf).

## Použité externí zdroje

- Textury zdi a skály: _Poly Haven_ (_Stacked Stone Wall_, _Dark Rock_, licence CC0)
- Doplňkové modely a barevné palety: _Kenney Factory Kit_ (CC0)
- Vlastní geometrie a 8-bit audio generované skripty v adresáři `SourceArt/`
