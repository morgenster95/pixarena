# SAND AND BLOOD (repo `pixarena`): návrh

Gladiátorská hra přes Instagram, sestra her PIXKICKER (`morgenster95/matchday`) a MUD AND IRON (`morgenster95/fronta`).
Z PIXKICKERu bereme infrastrukturu (claim, smyčka, obchod, deník, přehrávač), z klasických flashových gladiátorek (série Swords and Sandals) mechaniku souboje, statů a výbavy.
**Z her Swords and Sandals nic nekopírujeme doslova:** žádné jejich postavy, názvy, texty ani grafika. Přebíráme jen herní principy (staty, stamina, výbava, přízeň davu).
V pixelovém písmu nikdy „&“, piš AND.

## Rozhodnuto (uživatel 17. 12. 2026)
- **Jméno: SAND AND BLOOD** (písek a krev; repo zůstává `pixarena`).
- **Skutečný Řím** (skutečná města a gladiátorské školy, bez fantasy). Žádná kalendářní data, jen Day N.
- **Hráč proti hráči.** Každý den ideálně jeden souboj pro každého aktivního gladiátora.
- **Zranění:** poražený je další den na pauze (lazaret), pak se vrací.
- **Smrt:** gladiátor může v aréně padnout. Hráč dostane nového gladiátora a ten se zapíše do **rodu (house)**, stejně jako ve Frontě (`heir`): deník rodu pokračuje, nový gladiátor začíná od nuly.
- Hra anglicky (publikum USA/UK), kód a dokumenty česky.

## Základní smyčka
1. **Claim** komentářem pod postem (jméno ludu nebo města, jinak se vylosuje). Převzetí kódem `ARENA-XXXX` přes Google jako v PIXKICKERu.
2. **Denní program** (UTC): ráno rozpis a losování párů, souboje v průběhu odpoledne, večerní vydání (výsledky, zlato, deníky, zranění, smrti, noviny).
3. **Zlato** za souboj, výhru, přízeň davu. Zlato se utrácí na webu: staty, výbava, vzhled.
4. **Deník rodu:** jeden zápis denně, šablony jako `story.json` ve Frontě.

## Gladiátor (staty podle principů hry Swords and Sandals)
| Stat | Co dělá |
|---|---|
| Strength | síla zásahů |
| Agility | tempo útoků, úhyby |
| Dexterity | přesnost, šance na zásah a kritiku |
| Endurance | stamina (kolik akcí vydrží) |
| Vitality | životy |
| Charisma | přízeň davu: bonus ke zlatu, šance na milost při porážce |
- Rozsah 1–99 (start kolem 10–15), cena bodu roste s úrovní (`upgradeCost` jako v PIXKICKERu).
- **Typ gladiátora** (třída) se pozná podle výbavy a stylu boje, ne podle pevné volby: velká zbraň a těžký pancíř = murmillo, trojzubec a síť = retiarius, rychlý lehký = thraex. Skutečné římské názvy.
- Nový gladiátor: jméno z IG, vzhled panáčka (barva kůže, vlasy, sandály), startovní staty podle tréninku.

## Souboj (upřesněno 17. 12.: NENÍ tahový, hráč do něj nezasahuje)
- Souboj se **odehraje sám** v reálném čase (jako zápas ve PIXKICKERu): výsledek určují **staty, výbava a zvolený styl boje**. Hráč jen předem nastaví gladiátora.
- Deterministický podle seedu: web, bot a video přehrají stejný souboj. Souboj se spočítá předem jako seznam událostí (výpad, zásah, blok, úhyb, únava, pád) a přehrávač ho vykreslí.
- **Styl boje** si hráč vybere na webu (kdykoli mimo zamčený souboj), například: útočný, obranný, vyvážený, šetřící síly (vyčká a udeří na konci), divoký (vysoké riziko), showman (hraje pro dav). Styl mění, jak často gladiátor útočí, kolik staminy utrácí, jak riskuje a kolik přízně dostane.
- Vliv statů a výbavy: zbraň určuje dosah, rychlost a sílu, štít a pancíř snižují zranění, váha snižuje staminu a rychlost, Dexterity šanci na zásah a kritiku, Agility úhyby a tempo, Endurance vydrží do konce, Vitality životy.
- Souboj má strop délky (remíza se rozhodne přízní davu). Konec: životy na 0 nebo vzdání (styl „šetřící“ se může vzdát pod prahem, ušetří smrt za cenu slávy).
- Kalibrace `sim/balance.mjs`: rozdíl 10 bodů ≈ 65 %, 20 ≈ 80 %, slabší má vždy šanci; ověřit i vyváženost stylů (žádný styl nesmí vyhrávat vždy, kámen-nůžky-papír: útočný > šetřící > obranný > útočný, jen mírně).

## Výbava a obchod
- Zbraně (meč, kopí, trojzubec, sekera, kladivo, dýka), štíty, helmy, pancíř, rukavice, ochrana nohou, boty. Každá věc má profil (síla, rychlost, dosah, cena staminy, váha), požadavky na staty a cenu.
- Váha snižuje staminu a agility. Pancíř snižuje zranění, ale zpomaluje.
- Výbava se opotřebovává (výdrž) a opravuje se u kováře. Při smrti padlého výbava nepřechází na nástupce.
- **Kosmetika** je zvlášť a bez vlivu na boj: barvy, plášť, hřeben helmy, tetování, zbarvení štítu.
- Patroni (Patreon): jen kosmetika (stužka, zlatá helma, pes, zpráva na tabuli v Koloseu), nikdy bonus v boji.

## Přízeň davu (sláva)
- Styl boje dává přízeň: kombo, přesné zásahy, boj do posledního, milost soupeři. Nuda a útěk ji snižují.
- Přízeň = bonus ke zlatu a rozhoduje o **verdiktu davu** po porážce (viz Smrt).
- V přehrávači tribuny jásají, pískají a zvedají palce.

## Zranění, lazaret, smrt
- **Poražený** gladiátor je další den v lazaretu (nehraje) a pak se vrací. Hráč může lazaret urychlit zlatem (lékař).
- **Verdikt davu** po porážce: milost (zranění) nebo smrt. Šance na smrt je malá a záleží na přízni davu (Charisma, sláva), na tom, jak se poražený bil, a na seedu. Návrh: 8–15 % u průměrného, 3 % u oblíbence, 25 % u nenáviděného.
- **Smrt:** gladiátor padne, v Koloseu se objeví hrob. Hráč okamžitě dostane **nového gladiátora**, který se zapíše do **rodu** (`generation + 1`, deník rodu pokračuje, nový začíná od nuly, zlato a výbava se nepřenáší). Přenáší se jen kosmetika z Patreonu, medaile a odznaky rodu.
- Žádné čekání: hráč nikdy nezůstane bez postavy.

## Páry a AI
- Skuteční hráči se losují podle síly (nejbližší soupeř), aby souboj byl vyrovnaný, ale nikdy dvakrát za sebou stejný pár.
- Lichý hráč nebo malý počet hráčů: soupeř je **AI gladiátor ludu** (poněkud slabší než průměr světa, jako „setWorldLevel“ v PIXKICKERu), aby hráč vždy měl zápas.
- Gladiátor v lazaretu ten den nehraje a nemá soupeře.

## Koloseum místo televize (web, mapa)
- Mapa Kolosea: aréna s pískem uprostřed, tribuny, brány, ludus (výcvik), kovárna, lazaret, obchod, hřbitov.
- Hráči jsou na ní jako postavičky (ten, kdo má dnes souboj, stojí u brány, zraněný v lazaretu, mrtvý má hrob).
- Kliknutí na zápas otevře **přehrávač souboje** (zpětně i živě podle rozpisu). Výsledky se neprozradí před začátkem zápasu.
- Obrazovky: Arena (mapa a dnešní zápasy), Ranking (žebříček), Houses/Ludi (stránky škol), My gladiator (staty, styl boje, výbava, deník rodu), Claim.

## Ludi (analogie národů)
- Školy podle skutečných míst (Capua, Pompeje, Ravenna, Řím a další; seznam ověříme proti historii). Soupeření škol je vedlejší tabulka: body za výhry členů.
- Škola dává barvy, jméno a stránku. Při přihlášce se nerozpoznává země, ale škola nebo město z komentáře.

## Postup a turnaje
- **Žebříček** podle výher a slávy. Ligy od nováčka po šampiona (skupiny podle síly).
- **Turnaj** jednou týdně: pavouk, odměna a medaile.
- **Boss:** AI legenda s vlastním příběhem (kdo ho porazí, získá čestný titul).

## Z PIXKICKERu NEPŘEBÍRÁME (fotbal)
Pozice, sestavy, zóny a dráhy (`sim/play*.js`), střídání, rozpoznávání zemí a vlajek (`nations.js`), tabulka národů, góly a asistence, brankářské staty, triky a oslavy, 28minutové zápasy se zámkem sestavy, kluby a ligy (`clubs`, `clubleague`).

## Z PIXKICKERu PŘEBÍRÁME
`bot/` (poll, publish, ig), smyčku `tools/loop.sh` a `loop.yml`, stav po částech, Firestore pravidla a claim, obchod a objednávky (`engine/shop.js`), příkazy `commands.json`, patron perks, přehrávač (`proto/game.js` jako základ), výrobu videí (Release `media`, `__advance`), deploy a smoke test.

## Pořadí stavby
1. Kostra repa (infrastruktura z PIXKICKERu bez fotbalu).
2. `sim/duel.js` (souboj) a `sim/balance.mjs`.
3. `engine/game.js`: gladiátor, den, páry, zlato, zranění, smrt a rod.
4. `engine/shop.js`: výbava a kosmetika.
5. Přehrávač souboje v kódu (pixelový gladiátor, zbraně, štíty, písek).
6. Mapa Kolosea a web.
7. Bot, claim a první videa.

## Otevřené otázky
- Co se přenáší na nástupce kromě deníku rodu a medailí (nic dalšího? malý bonus za generaci?).
- Zlato a odměny: kolik denně, kolik za výhru, prohru, milost.
- Počet ludů na začátku a jejich jména.
- Zda mají hráči vidět souboj živě, nebo jen záznam po skončení.
- Doména, IG účet a Firebase projekt (až bude kostra).
