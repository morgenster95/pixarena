---
name: gladiator-sprites
description: Tvorba spritů a animací gladiátorů pro SAND AND BLOOD (PixelLab): základní postava, oblékací systém (vrstvy), zbraně a štíty jako sockety na ruce, animace, ceny a chyby, které jsme už opravovali. Načti VŽDY před generováním čehokoli v PixelLabu pro tuhle hru a před skládáním postavy ve hře.
---

# Gladiátoři: sprity a animace (SAND AND BLOOD)

Ověřeno 18. 12. 2026 v repu `pixarena` (`art/gladiator/`, `tools/`). Generace v PixelLabu jsou omezené (účet sdílí repo `fronta`): před každou dávkou řekni uživateli cenu a ukaž náhled, žádné smyčky „zkus znovu“, každé odeslání zapiš do `art/pixellab/ledger.jsonl`. Klíč je síťové tajemství prostředí (api.pixellab.ai), nikdy ho nevypisuj. Volání: `python3 /home/user/fronta/tools/pixellab.py` (modul `call(tool, args)`; v cloudu proxy doplní klíč). Stahuj jen přes `https://api.pixellab.ai/mcp/characters/<id>/download|outfit` a `.../mcp/images/<job_id>/download`; `backblaze.pixellab.ai` proxy blokuje.

## Měřítko (PEVNĚ)
- Pohled **z boku**, 2 směry (`east`, `west`, west je kreslený, ne zrcadlený). Postava `create_character_pro_flash` s `n_directions=2`, `view="side"`, `template_id="mannequin"`.
- **Plátno 128×128**, tělo ~78 px (≈ 1,8 m, **1 px ≈ 2,3 cm**), s helmou s hřebenem 87 px. (Základ se tvoří na 96×96, plátno vyroste na 128 samo, když se dělá helma; `set_canvas_size` je zdarma, parametr je `asset_id`.) Všechny postavy a pomocné postavy musí mít stejné plátno, jinak `take_apart` odmítne.
- Rekvizity se kreslí rovnou v cílové velikosti, **nikdy se nezmenšují** (rozmaže mřížku). Skutečné rozměry v px: gladius 42 × 10, sica 43 × 9, pugio 28 × 9, scutum z boku 38 × 10 (zepředu 43 × 19), parma z boku 22 × 8, oválný štít z boku 38 × 12. Kopí ~85 px (potřebuje vlastní list).

## Základní postava
- `gladiator_base_m2` = holý trup, jen římská bederní rouška, holá hlava (vlasy jsou výbava, slot `hair`). Jak ho dělat: `create_character_pro_flash(description=..., width=96, height=96, n_directions=2, view="side", style_image={"url": <east.png první verze>})`. **Parametr `style_image` je objekt `{"url":...}` nebo `{"base64":...}`**, ne řetězec, a musí se vejít do plátna (96×96 styl na 96×96 plátno).
- **`paperdoll_base=true` přepíše popis na „plain white underwear (sleeveless top and briefs)“**: nepoužívej, když má být holý trup. Popiš trup a roušku sám a výbavu přidávej jako vrstvy.
- Ženy a další těla až po schválení (jiný základ = nová postava, nové vrstvy).

## Oblékací systém: co jde přes PixelLab a co ne
| Co | Jak | Výsledek |
|---|---|---|
| Helma, ramena, nánožníky, hrudník, pláště | `character_equipment make_item` (slot `head`, `shoulders`, `bottoms`, `top`, `back`, …), 6 gen. za kus | **Funguje.** Každý kus je samostatná vrstva na každém směru. Zkontroluj skládání: vrstvy přes sebe musí dát stejně jako `dressed/`. |
| Vrstva výbavy na animaci | `character_equipment dress_animation` (`animation_group_id`, `item_ids`); `estimate=true` předem | Helma na idle 0 gen. (hlava se nehýbe), ramena/nánožníky ~9 gen. za animaci a kus (2 směry). **Cena roste: kusy × animace.** |
| Meč a štít z `take_apart` (slot `held`) | `take_apart` z pomocné postavy se zbraní, 26 gen. | **NEPOUŽÍVAT.** Je to jedna vrstva „meč+štít“, meč NEsleduje ruku (visí u boku), štít je deformovaný. |
| Zbraně a štíty | **samostatné sprity + sockety v kódu** (viz níž) | **Funguje.** Nic se nedeformuje, výměna je zadarmo. |

Pravidlo: **brnění = vrstvy z PixelLabu, držené věci = sockety v kódu.** Ruční oprava vrstev je v pořádku (pixel-perfect), AI překreslení ne.

## Animace
- **Vždy na NAHÉM těle**, nikdy s věcí v ruce a **bez slov „sword“ v popisu** (první pokus se slovy „sword slash“ vykreslil meč přímo do ruky a ten se pak nedal sundat). Do `action_description` piš „EMPTY HANDS, nothing held in either hand“.
- **Vlastní pohyb = `mode="skeleton-v3"` s `poses`** (3 gen. za směr, čistý výsledek). Formát póz (volání bez `poses` vrátí návod zdarma): `frame` 1–8, `pelvis`, `hips`, `chest`, `lean:[dopředu,vpravo]`, `right_hand/left_hand:[vpravo,dopředu,nahoru]` (zlomky boxu od pánve), `right_elbow`, `left_foot/right_foot:[vpravo,dopředu,zdvih]`. Ruka mimo dosah se sama opraví (výpis „adjusted to fit“). První snímek krok od klidu, poslední zpět do klidu; smrt/pád končí v poslední póze.
- Šablonové klipy (`walking-8-frames`, `falling-back-death`, `taking-punch`, `running-8-frames`, `fight-stance-idle-8-frames`) stojí 3 gen. za směr a jsou pěstní/boxerské: pro chůzi, běh, zásah a pád jsou dobré, pro útok zbraní ne.
- `pixminimax` (1 gen. za směr) vykreslil „švihnutí“ jako efekt přímo v těle: pro výbavu nepoužívat.
- Jeden směr na volání, pak `animation_group_id` pro druhý směr (`mirror_animation` je zdarma, ale west je kreslený, takže ho nepoužívej bez kontroly).
- **Zbraň určuje animaci:** meč+štít, kopí, trojzubec+síť, sekera mají KAŽDÁ vlastní sadu animací (idle, chůze, útok, blok, zásah, pád). Kopí v dlouhém výpadu nesedí na animaci meče.

## Sockety: zbraně a štíty (`tools/attach.py`)
- Zbraň a štít jsou **samostatné PNG** (`art/gladiator/weapons/`, `shields/`), tvořené po archech: `create_image_pro_flash` **96×96 = 5 gen. za 6 kusů** (buňky 32×48, 3×2), `style_image` = základní postava 96×96 (base64), popis „strict grid of 3 columns and 2 rows, each … exactly 32 pixels wide and 48 pixels tall, transparent background“. Rozstříhat `tools/cut_sheet.py`.
- **Štít vždy z boku** (hrana, ~8–12 px široký) nebo ze ¾ (~14 px); zepředu zakrývá celý trup (chyba z 18. 12.). Hrany bojové pózy = bokem, blok = ¾.
- **Zbraň musí být V ruce:** otáčí se kolem rukojeti (`grip` ve spritu) a **přes ni se z těla vrací pěst** (`fist_r` kolem zápěstí), takže pěst drží rukojeť. Meč pouze nad rukou nevypadá jako držený.
- Data: `sockets.json` = na každý snímek `r:[x,y,úhel]` (pravá ruka, zbraň; úhel od svislice, + dopředu) a `l:[x,y]` (levá ruka, štít). Zatím se čtou ručně z mřížky (`strike_grid.png`: snímek 4× s osami po 10 px); **TODO: zjišťovat automaticky** (poloha ruky z póz nebo z barvy pěsti). Úhel meče vždy vyhodnotit proti směru předloktí.
- **Kontrola poloh (18. 12., chyba „meč je mimo ruku“):** po zapsání poloh vždy vykresli snímky 5× s kroužky na zapsaných rukou (viz skript v `art/gladiator/strike_hands_check.png`) a porovnej s pěstí v obraze. Držadlo (`grip`) je **střed rukojeti**, ne záštita: gladius `grip=[5,35]` (rukojeť leží zhruba y 33–38 z 42 px); záštita musí být těsně před pěstí. Meč a štít: **zbraň VŽDY nad štítem** (štít je ve snímcích, kde nese i druhá paže, posunutý ke hrudi, aby nezakrýval pěst se zbraní). Pěst za rukojetí vrací `tools/attach.py` (`fist_r`).
- Pořadí vrstev zdola: tělo → nánožníky → rouška/trup → štít (přes předloktí) → zbraň → pěst přes zbraň → ramena → helma. Vždy otestovat na každé animaci a OBA směry (u west jsou souřadnice zrcadlené kolem středu plátna, štít se přehodí).
- Náhled: `python3 tools/attach.py <snímky bare> <sockets.json> <zbraň.png> <štít.png> <out.png>`.

## Ceny (18. 12. 2026, 2 směry, 8 snímků)
postava 96×96 = 7 · kus výbavy = 6 · šablonová animace = 6 · vlastní skeleton-v3 = 6 (3 za směr) · arch 6 rekvizit = 5 · výbava na animaci 0–9 za kus · `recolour` = 0 (barevné varianty zdarma!) · `take_apart` = 26 (nepoužívat).
Odhad na plnou hru: 8 animací × 6 = 48 + 10 kusů brnění × 6 = 60 + oblečení na animace (10 × 8 × ~5) = 400 + zbraně (10 archů × 5) = 50. Barevné varianty brnění přes `recolour`.

## Kontrola před nasazením
1. Skládání vrstev = `dressed/`; 2. všech 8 snímků, oba směry, vrstvy v pořádku (žádný výpad mimo plátno, helma se hřebenem se vejde); 3. zbraň vypadá v ruce, štít z boku; 4. nic se nezměnilo v měřítku (tělo 78 px); 5. barevné duchy a průhlednost: žádné poloprůhledné pixely; 6. zapsáno do ledgeru a do `docs/`.
