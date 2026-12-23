# Quiz review

The "Check your understanding" quiz makes fill-the-gap questions from the passage, without AI or internet.
Code: `app/services/quiz_service.py`. Tests: `tests/test_quiz.py`. Passages: `tests/data/quiz_passages*.json`.

## What was wrong

The first version was run on 10 English and 10 Kiswahili passages. Main problems:

- Gaps in unimportant words ("become", "result", "together").
- Wrong choices that could not fit the sentence ("Many _____ moved": *became*, *built*).
- Giveaways: only one choice with a capital letter, or "an _____" ruling out the others.
- Two forms of one word as choices (*tomato* and *tomatoes*).
- (Found while rewriting) A long document was very slow, so documents over 150 sentences are now sampled.

## What changed

- Gaps are mostly nouns, names and years; wrong choices are the same kind of word.
- Swahili verbs starting with *hu-* are also used, only against other *hu-* verbs.
- The excluded-word lists are longer in both languages.
- Titles and list numbers are left out of questions.
- A question may have three choices instead of four when the passage has no other fair choice.

## Automatic check, before and after

Counts questions with a visible giveaway (capital letters, a/an, two forms of one word) or an excluded common word.

| Passages | Language | Before | After |
|---|---|---|---|
| 10 used while improving | English | 25 of 30 | 0 of 29 |
| 10 used while improving | Kiswahili | 15 of 30 | 0 of 27 |
| 5 new | English | 5 of 15 | 0 of 15 |
| 4 new | Kiswahili | 8 of 12 | 0 of 12 |

The new passages were first tried after the main rules were written; three small fixes followed.

**This does not mean every question is good.** The new code was written to avoid exactly these problems, and
meaning cannot be checked automatically. A person still has to read the questions.

## Known limits

- More than one choice can sometimes make sense ("Arteries carry blood away from the _____": *heart* or *body*).
- It checks recall of the wording, not deep understanding.
- There is no grammar library, only simple rules. Short stories and dense academic text give the weakest questions.
- Wrong years are made up near the real year; all other choices come from the passage.
- The test passages and questions were drafted with AI help. The Kiswahili has **not** been checked by a fluent speaker.

## Kiswahili questions to check

For a fluent speaker: write OK, or what is wrong (grammar, unclear, more than one right answer, too easy).
The right answer is in **bold**.

### Sayansi: mzunguko wa maji

Jua hupasha joto maji ya mito, maziwa na bahari. Maji hayo hugeuka kuwa mvuke na kupanda angani. Mvuke hupoa na kuwa matone madogo sana. Matone hayo huungana na kutengeneza mawingu. Matone yakiwa mazito, huanguka kama mvua.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 1 | \_\_\_\_\_ hayo hugeuka kuwa mvuke na kupanda angani. | Bahari, Mito, **Maji**, Maziwa | |
| 2 | Matone hayo \_\_\_\_\_ na kutengeneza mawingu. | hugeuka, huanguka, **huungana**, hupasha | |
| 3 | Matone yakiwa mazito, \_\_\_\_\_ kama mvua. | **huanguka**, huungana, hupasha, hugeuka | |

### Biolojia: moyo

Moyo ni msuli unaosukuma damu mwilini. Damu hubeba oksijeni kutoka kwenye mapafu hadi viungo vyote. Mishipa mikubwa hupeleka damu mbali na moyo. Mazoezi ya mara kwa mara huimarisha moyo. Uvutaji wa sigara huharibu mapafu na moyo.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 4 | \_\_\_\_\_ ni msuli unaosukuma damu mwilini. | Mapafu, Uvutaji, Sigara, **Moyo** | |
| 5 | Damu hubeba oksijeni kutoka kwenye \_\_\_\_\_ hadi viungo vyote. | uvutaji, **mapafu**, mazoezi, sigara | |
| 6 | \_\_\_\_\_ ya mara kwa mara huimarisha moyo. | Mapafu, **Mazoezi**, Uvutaji, Sigara | |

### Historia: Kenya

Kenya ilipata uhuru tarehe 12 Desemba 1963. Jomo Kenyatta alikuwa waziri mkuu wa kwanza na baadaye rais wa kwanza. Serikali mpya ilijenga shule na hospitali nchini kote. Familia nyingi zilihamia Nairobi kutafuta kazi. Mji huo ulikua haraka katika miaka iliyofuata.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 7 | Kenya ilipata uhuru tarehe 12 Desemba \_\_\_\_\_. | 1954, 1974, **1963**, 1958 | |

### Hadithi

Amina aliamka mapema kwa sababu ilikuwa siku ya soko. Alimsaidia mama yake kubeba vikapu vya nyanya hadi barabarani. Basi dogo lilifika, lakini lilikuwa limejaa. Walisubiri chini ya mwembe mpaka basi lingine likaja. Kufikia saa sita mchana, nyanya zote zilikuwa zimeuzwa.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 8 | Amina aliamka mapema kwa sababu ilikuwa siku ya \_\_\_\_\_. | mwembe, vikapu, nyanya, **soko** | |
| 9 | Walisubiri chini ya \_\_\_\_\_ mpaka basi lingine likaja. | nyanya, **mwembe**, soko, vikapu | |
| 10 | Kufikia saa sita mchana, \_\_\_\_\_ zote zilikuwa zimeuzwa. | mwembe, **nyanya**, soko, vikapu | |

### Kompyuta

Mtandao wa kompyuta huunganisha vifaa ili viweze kubadilishana taarifa. Kila kifaa kina anwani inayosaidia taarifa kufika mahali sahihi. Nywila imara husaidia kulinda mtandao. Usimpe mtu yeyote nywila yako. Programu za usalama huzuia mashambulizi hatari.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 11 | Mtandao wa \_\_\_\_\_ huunganisha vifaa ili viweze kubadilishana taarifa. | usalama, **kompyuta**, programu | |
| 12 | Nywila imara husaidia kulinda \_\_\_\_\_. | **mtandao**, programu, usalama, kompyuta | |
| 13 | \_\_\_\_\_ za usalama huzuia mashambulizi hatari. | Kompyuta, Mtandao, **Programu** | |

### Maagizo ya afya

Nawa mikono kwa sabuni kabla ya kuandaa chakula. Usiache nyama iliyopikwa nje ya jokofu kwa zaidi ya saa mbili. Weka kuku mbichi mbali na mboga. Tumia kisu safi kwa kila aina ya chakula. Tupa chakula chochote chenye harufu mbaya.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 14 | Usiache nyama iliyopikwa nje ya \_\_\_\_\_ kwa zaidi ya saa mbili. | chakula, sabuni, mboga, **jokofu** | |
| 15 | Weka kuku mbichi mbali na \_\_\_\_\_. | jokofu, chakula, sabuni, **mboga** | |
| 16 | Tumia kisu safi kwa kila aina ya \_\_\_\_\_. | jokofu, mboga, **chakula**, sabuni | |

### Uchumi

Mfumuko wa bei ni kupanda kwa bei za bidhaa kwa muda mrefu. Bei zikipanda, fedha zilezile hununua bidhaa chache. Benki kuu inaweza kuongeza riba ili kupunguza mfumuko wa bei. Riba kubwa hufanya mikopo kuwa ghali. Kwa hiyo watu wengi hupunguza matumizi.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 17 | Bei zikipanda, fedha zilezile \_\_\_\_\_ bidhaa chache. | hupunguza, hufanya, **hununua** | |
| 18 | Riba kubwa \_\_\_\_\_ mikopo kuwa ghali. | hupunguza, hununua, **hufanya** | |
| 19 | Kwa hiyo watu wengi \_\_\_\_\_ matumizi. | **hupunguza**, hufanya, hununua | |

### Jiografia

Mlima Kilimanjaro ndio mlima mrefu zaidi barani Afrika. Mlima huo uko Tanzania, karibu na mpaka wa Kenya. Wakulima hulima kahawa na ndizi kwenye miteremko ya chini. Barafu iliyo karibu na kilele imepungua sana. Watalii wengi hupanda mlima huo kila mwaka.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 20 | \_\_\_\_\_ ndio mlima mrefu zaidi barani Afrika. | Tanzania, **Mlima Kilimanjaro**, Kenya | |
| 21 | Barafu iliyo karibu na \_\_\_\_\_ imepungua sana. | **kilele**, miteremko, ndizi | |

### Kilimo

Mahindi huhitaji mvua ya kutosha na udongo wenye rutuba. Wakulima hupanda mbegu mwanzoni mwa msimu wa mvua. Magugu huondolewa ili mimea ipate virutubisho. Baada ya miezi michache, mahindi hukauka na huvunwa. Nafaka huhifadhiwa ghalani ili isiharibiwe na wadudu.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 22 | Mahindi huhitaji \_\_\_\_\_ ya kutosha na udongo wenye rutuba. | wadudu, **mvua**, msimu | |
| 23 | Magugu \_\_\_\_\_ ili mimea ipate virutubisho. | huhifadhiwa, huhitaji, **huondolewa**, huvunwa | |
| 24 | Nafaka huhifadhiwa ghalani ili isiharibiwe na \_\_\_\_\_. | **wadudu**, mvua, msimu | |

### Orodha fupi

Aina za miamba:
1. Miamba ya moto hutokea mawe yaliyoyeyuka yanapopoa.
2. Miamba ya mashapo hutokea tabaka za mchanga na matope zinapogandamizwa.
3. Miamba geu hutokea joto na shinikizo zinapobadilisha miamba mingine.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 25 | \_\_\_\_\_ ya moto hutokea mawe yaliyoyeyuka yanapopoa. | Mchanga, Matope, Mashapo, **Miamba** | |
| 26 | Miamba ya \_\_\_\_\_ hutokea tabaka za mchanga na matope zinapogandamizwa. | shinikizo, moto, **mashapo** | |
| 27 | Miamba geu hutokea joto na \_\_\_\_\_ zinapobadilisha miamba mingine. | mashapo, **shinikizo**, tabaka, mchanga | |

### Volkano

Volkano ni uwazi kwenye uso wa dunia. Mawe yaliyoyeyuka huitwa magma. Shinikizo likiongezeka, magma hupanda na kulipuka. Lava hupoa na kutengeneza ardhi mpya. Majivu ya volkano husafiri mbali kwa upepo.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 28 | \_\_\_\_\_ ni uwazi kwenye uso wa dunia. | **Volkano**, Majivu, Upepo | |
| 29 | Shinikizo likiongezeka, magma \_\_\_\_\_ na kulipuka. | huitwa, **hupanda**, husafiri | |
| 30 | Majivu ya volkano \_\_\_\_\_ mbali kwa upepo. | **husafiri**, huitwa, hupanda | |

### Wasifu

Wangari Maathai alizaliwa Nyeri mwaka 1940. Alisomea biolojia nchini Marekani na baadaye alifundisha katika Chuo Kikuu cha Nairobi. Mwaka 1977 alianzisha harakati za kupanda miti. Alishinda Tuzo ya Nobel ya Amani mwaka 2004.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 31 | Wangari Maathai alizaliwa Nyeri mwaka \_\_\_\_\_. | 1928, 1951, 1931, **1940** | |
| 32 | Mwaka \_\_\_\_\_ alianzisha harakati za kupanda miti. | 1965, **1977**, 1988, 1980 | |
| 33 | Alishinda Tuzo ya Nobel ya Amani mwaka \_\_\_\_\_. | 2008, 2000, **2004**, 1992 | |

### Hadithi 2

Juma alisikia sauti ya ajabu nyuma ya nyumba. Alichukua tochi na kutembea polepole hadi kwenye lango. Mbuzi mdogo alikuwa amekwama kwenye uzio. Aliinua waya taratibu, na mnyama akakimbia kwa mama yake.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 34 | Juma alisikia sauti ya ajabu nyuma ya \_\_\_\_\_. | mama, uzio, **nyumba**, mnyama | |
| 35 | Alichukua tochi na kutembea polepole hadi kwenye \_\_\_\_\_. | mnyama, uzio, **lango**, sauti | |
| 36 | Aliinua waya taratibu, na \_\_\_\_\_ akakimbia kwa mama yake. | **mnyama**, nyumba, sauti, uzio | |

### Mmeng'enyo

Chakula huingia mdomoni, ambapo meno hukivunja vipande vidogo. Tumbo huchanganya chakula na asidi. Virutubisho huingia kwenye damu kupitia kuta za utumbo mwembamba. Utumbo mpana huondoa maji kwenye taka.

| No. | Question | Choices | OK / problem |
|---|---|---|---|
| 37 | Tumbo huchanganya chakula na \_\_\_\_\_. | damu, taka, kuta, **asidi** | |
| 38 | Virutubisho \_\_\_\_\_ kwenye damu kupitia kuta za utumbo mwembamba. | hukivunja, huondoa, huchanganya, **huingia** | |
| 39 | Utumbo mpana huondoa maji kwenye \_\_\_\_\_. | kuta, damu, asidi, **taka** | |
