# Dropper „Studna“ – jak je hra postavená

**Princip (inspirace Downwell):** Hráč padá do nekonečné kulaté studny a kouká dolů.
Pod ním se průběžně generují nové kusy studny s náhodnými překážkami. Kusy, které už
přeletěl, mizí v mlze nad ním a smažou se. Když se dotkne **červené skály**, hra začne znovu.
Vlevo nahoře se ukazuje **hloubka v metrech** (to je skóre).
Ovládání: **WASD** = posun do stran během pádu, myš = rozhlížení (jen dolů).

Hlavní a jediná mapa: **Content/Dropper/Maps/Lvl_Well** (výchozí mapa projektu).

---

## Assety

| Co                  | Kde                                                                     | Odkud                                 |
| ------------------- | ----------------------------------------------------------------------- | ------------------------------------- |
| Textury kamenné zdi | `Dropper/Textures/T_StoneWall_*`                                        | Poly Haven „Stacked Stone Wall“ (CC0) |
| Textury skály       | `Dropper/Textures/T_DarkRock_*`                                         | Poly Haven „Dark Rock“ (CC0)          |
| Materiál            | `Dropper/Materials/M_Stone` + instance `MI_WellWall`, `MI_RockObstacle` | vlastní                               |
| Kus studny (tubus)  | `Dropper/Meshes/SM_WellSection`                                         | vygenerováno skriptem                 |
| Tvary překážek      | `Dropper/Meshes/SM_Ledge`, `SM_Beam`, `SM_Block`                        | vygenerováno skriptem                 |

Zdrojové soubory jsou ve složce `dropper/SourceArt` (obrázky JPG, modely OBJ a Python
skripty `make_well_section.py` / `make_obstacles.py`, kterými se modely vyrobily).

**SM_WellSection** = dutý válec: vnitřní průměr **15 m**, zeď 1 m, výška **10 m**.
Pivot (bod 0,0,0) je uprostřed horního okraje, takže kusy jdou snadno skládat pod sebe.
Kolize: _Collision Complexity = Use Complex Collision As Simple_ (hráč narazí do stěny, ale může padat uvnitř).

**M_Stone** (materiál): Texture Coordinate × `Tiling` → 3 textury (barva, normal, ARM).
Barva × `Tint` → Base Color, ARM: R → Ambient Occlusion, G → Roughness, B → Metallic,
`Glow` → Emissive (červená záře skal). Two Sided = zapnuto.

---

## Blueprinty (`Dropper/Blueprints`)

### BP_WellGenerator – generátor studny (je položený v mapě)

Proměnné: `NextZ` (float, 0) = kde začne další kus, `SectionHeight` (1000), `SpawnAhead` (6000 = 60 m dopředu).

```
Event BeginPlay
   → Set Terminal Velocity (Target = Get Physics Volume(DefaultSceneRoot), 1200)
     = maximální rychlost pádu 12 m/s, aby se dalo uhýbat

Event Tick
   → Get Player Pawn → Is Valid?
        → Print String "Hloubka: X m"  (Key = Hloubka, Duration 0 → přepisuje se)
        → Branch:  NextZ > (výška hráče − SpawnAhead) ?
             True → Spawn Actor BP_WellSection  na (0, 0, NextZ)
                  → Set NextZ = NextZ − SectionHeight
```

= generátor pořád hlídá, aby pod hráčem bylo aspoň 60 m studny. Každý snímek přidá max. 1 kus.

### BP_WellSection – jeden 10m kus studny

Komponenty: `Wall` (Static Mesh = SM_WellSection).
Class Defaults: **Initial Life Span = 12** → kus se sám smaže po 12 s (to už je dávno nad hráčem v mlze).

```
Event BeginPlay
   → Branch: moje Z < −1500 ?   (první dva kusy nahoře jsou bez překážek)
        True → Make Transform
                  Location = (0, 0, moje Z + Random Float −850…−150)
                  Rotation = Yaw = Random Float 0…360
             → Switch on Int (Random Integer 0…2)
                  0 → Spawn Actor BP_Obstacle_Ledge
                  1 → Spawn Actor BP_Obstacle_Beam
                  2 → Spawn Actor BP_Obstacle_Block
```

Trik: všechny tvary překážek mají pivot **v ose studny**. Stačí je tedy postavit doprostřed
a náhodně otočit – samy se objeví na náhodném místě. Žádná složitá matematika.

### BP_Obstacle_Ledge / _Beam / _Block – překážky

Tři stejné Blueprinty, liší se jen tvarem (Static Mesh):

- **Ledge** = římsa trčící ze zdi (5 × 3 m)
- **Beam** = trám přes celou studnu (1,5 m široký)
- **Block** = balvan v půlce cesty mezi středem a zdí

Kolize `OverlapAllDynamic`, Initial Life Span = 12.

```
On Component Begin Overlap (Mesh)
   → Cast To BP_FirstPersonCharacter
        → Print String "Narazil jsi! Zkus to znovu."
        → Open Level (by Name) = Get Current Level Name   (restart)
```

---

## Úpravy postavy a kamery

**BP_FirstPersonCharacter** – přidané komponenty:

- `WellFog` (Exponential Height Fog) – mlha letí s hráčem, proto je vidět jen asi 25–30 m
  nahoru i dolů. Fog Density 0.25, Height Falloff 0.001 (= skoro stejně hustá všude),
  barva tmavě modrošedá.
- `Lamp` (Point Light) – lampa kousek pod hráčem, 20 cd, dosah 35 m.
- `FirstPersonMesh` (ruce) – Hidden In Game = zapnuto (při pohledu dolů překážely).
- Character Movement: Air Control 1, Gravity Scale 0.6 (už z minula).

**BP_FirstPersonCameraManager** – View Pitch Min −89, View Pitch Max −70 → hráč kouká pořád dolů.

**Lvl_Well** – smazané původní světlo slunce, mraky a mlha, Sky Light ztlumené na 0.3.

---

## Co můžeš snadno měnit

- Obtížnost: `SpawnAhead`, počet/typy překážek ve Switch, Terminal Velocity (1200).
- Viditelnost: `WellFog` → Fog Density (menší = vidíš dál).
- Barvy: `MI_RockObstacle` → Tint / Glow, `MI_WellWall` → Tint.
- Nový typ překážky: duplikuj `BP_Obstacle_Block`, změň mesh a přidej další větev do Switch v `BP_WellSection`.
