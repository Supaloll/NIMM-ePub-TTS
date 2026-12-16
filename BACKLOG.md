# BACKLOG — NIMM ePub

Backlog des améliorations à faire, notées au fil des sessions.
**Convention (voulue par Laurent) : on traite les items un par un, par
priorité, à raison d'une ou deux par session — jamais tout d'un coup.**

- Cocher `[x]` quand l'item est livré.
- Les détails techniques des items livrés sont documentés dans ARCHITECTURE.md.
- Depuis le **22/09/2026**, un item livré tient sur **une seule ligne** (titre +
  date) : ils sont rangés à la fin du fichier, section « ✅ Déjà livré », et les
  leçons qu'ils portaient sont gardées avec eux. **Ce qui reste à faire est donc
  toujours en haut**, dans les sections de priorité — c'est la liste de travail.

---

## 👉 REPRENDRE ICI (laissé le 08/12/2026 ; **mis à jour le 16/12/2026**)

> **🎧 « LECTEUR UNIQUE » — ✅ LIVRÉ le 16/12/2026** (la trace est dans « ✅ Déjà livré », en fin de fichier). Le détail de ce qui reste à l'oreille de Laurent est dans l'entrée du jour.

> **🗣️ « D'AUTRES VOIX » DANS LE LIVRE 45 (sans casting) : C'EST LE MOTEUR QWEN (constat du 16/12/2026, question de Laurent).** Le livre 45 (« Terrienne » ré-importé le 15/12 à 19 h 10, `cast_status = none`) est **vierge** : 0 attribution, 0 voix, multivoix et narrateur par chapitre éteints — l'API le confirme (`speakers = {}`, `voices = {}`), donc **la page demande bien la voix Arthur pour tout** (c'est ce que l'interface affiche). Ce qui change, c'est ce que le moteur rend : mesure sur les **541 phrases du chapitre 7** produites entre 21 h 03 et 21 h 11 avec cette voix — médiane **119 Hz** (extrait de référence : **121 Hz**), mais **51 phrases (≈ 9 %) entre 160 et 312 Hz**, un registre de voix de femme. Et ce sont **les répliques** : « – Punie ? » 209 Hz, « – Oui… » 264 Hz, « – En quoi ? » 218 Hz, « – Lorfalen ? » 312 Hz, « – Attendez ! » 257 Hz — la narration longue, elle, reste à 86-137 Hz. **Piste retenue** : les répliques sont **chacune seule dans leur paragraphe**, donc le **contexte glissant** de Qwen (qui ne s'ajoute que pour deux phrases du même paragraphe et de la même voix) ne leur est **jamais** envoyé — elles partent « à froid » ; c'est aussi ce qui explique que la narration, elle, tienne. Autres leviers possibles : `NIMM_QWENTTS_TEMPERATURE` (0,9 par défaut), ou une voix moins expressive. **Rien n'a été modifié** : à décider avec Laurent (étendre le contexte aux répliques est un changement de lecture, donc niveau 3). Outils jetables : `_diag_f0_cache_2100.py`, `_diag_f0_phrases_ch7.py`, `_diag_cache_chapitre7.py`, `_diag_voix_chapitre7.py`.

> **🚫 LE CONTEXTE NE RÈGLE PAS LA VOIX QUI CHANGE (mesures du 16/12/2026 au matin, idée de Laurent : un contexte glissant PAR PERSONNAGE).** L'idée — le contexte de A1 arrive sur A2, celui de B1 sur B2 — est **simple à coder** (un dictionnaire « dernière phrase par voix » dans `_buildPlaylist`, ~10 lignes) et garde son intérêt **pour la prosodie** (le personnage reprend son élan). **Mais la mesure ne la soutient pas comme remède au changement de voix** : la même phrase, même voix, redonne **96 Hz OU 279 Hz selon le tirage**, avec ou sans contexte (7 répliques rejouées 2 fois chacune, `_diag_contexte_derive.py`). Autrement dit c'est **le tirage du moteur qui est aléatoire** (graine -1, température 0,9), pas l'absence de contexte. **La température ne sauve pas non plus** : à 0,5 l'écart maxi-mini moyen reste de **80 Hz** (pointes à 232, 273, 282 Hz) ; à 0,3 le moteur rend des **silences** (3 essais vides sur « – Punie ? »). **En revanche, toutes les voix ne se valent pas** (même réplique, 3 tirages, `_diag_voix_stabilite.py`) : `homme_normal65465409` **145 / 144 / 146 Hz** (très stable), `Femme65465464` 174 / 161 / 160 ; `7601_7727_000062-0001` 101 / 101 / 128 ; **`Homme87976454321` (Arthur, la voix du livre 45) 157 / 159 / 120 — la plus instable** (et 311 Hz mesuré le 15/12 au soir) ; `fm_hugo` rend des **silences**. **Piste la plus simple : changer la voix du livre 45** (essayer `homme_normal65465409`). Rien n'est modifié : à décider par Laurent.

> **🔇 LES « PHRASES PAS LUES » : UN SILENCE GRAVÉ DANS LE CACHE (15/12/2026, retour d'écoute de Laurent : « – Non. Je connais pas. » et « – L’inspiration est là ? » ne s'entendent pas).** La chaîne, mesurée pièce par pièce : Qwen rend **parfois** une sortie vide (défaut connu) ; le service relance 2 fois et, si les 3 essais sont vides, renvoie **quand même un WAV silencieux** avec un 200 OK ; `synthesize_qwen` le prenait pour un audio valide et le **mettait en cache** ; la phrase restait muette **pour toujours**. Mesure : **14 fichiers silencieux sur 2 030 WAV** dans `data/tts_cache` (dont « – Non. » : **44 octets**, zéro échantillon). Le même texte avec la voix d'Étienne Virgil sort à **10 887** d'amplitude : ce n'est ni la phrase ni une panne — c'est un tirage malheureux devenu définitif. **Corrigé** dans `modules/tts.py` (`_wav_silencieux`, seuil 330 = celui du service) : jusqu'à **6 demandes** (`ESSAIS_SILENCE_QWEN`) et **jamais de silence au cache** ; outil `test_voix/_purger_cache_silencieux.py` (les **14** fichiers retirés). ⚠️ **Relancer `START.bat`** pour que le correctif soit actif. Taux mesuré sur « – Non. » / voix `fm_hugo` : **3 sur 8** un jour, **1 sur 8** le lendemain (la température de tirage n'y change rien) — le garde-fou rend l'échec **temporaire** au lieu de définitif.

> **💬 LA PASSE ÉCHANGES — APPLIQUÉE, ET ENTRÉE DANS LE CASTING (15/12/2026 au soir).** (1) **Les 11 corrections sont en base** (chapitre 2 de *Terrienne* : les 10 phrases 308-317 + la phrase 91) par `test_voix/_passe_echanges_appliquer.py --ecrire`, copie datée `nimm_epub.db.bak_avant_passe_echanges_20261215_2339`, contrôle après écriture = **0 à vérifier**. (2) **La passe entre dans le CASTING** : la règle vit dans **`modules/echanges.py`** (une seule copie ; les outils d'atelier l'appellent), `main.py` l'appelle après la fiche de narration (`_passe_echanges_du_casting`). Deux garde-fous tirés de la mesure : le **déclencheur est l'incohérence** (deux personnages dans un même paragraphe-réplique — **4** échanges sur tout *Terrienne*, 98 phrases, ≈ 2-3 centimes) et **non la simple rupture d'alternance** (128 sur *Terrienne*, dont 4 sur 5 sont un enchaînement normal : les payer coûtait plus cher que le casting entier) ; et une relecture n'est écrite **que si elle RÉDUIT le nombre de défauts** mesurés. Vérifié **gratuitement** avec un faux moteur : 1 appel, **10/10** phrases, défauts **3 → 0**. Reste à voir à l'oreille de Laurent, et la passe ne tournera pour de vrai qu'au prochain casting d'un livre.

> **✅ LE RE-CAST DE *TERRIENNE* EST FAIT (15/12/2026, 00 h 35, demande de Laurent) — la comparaison avant/après existe.** Lancé par `test_voix/_PAYANT_recaster_un_livre.py 44 --je-paie` (serveur allumé pour l'occasion, puis arrêté). **Coût : 79 appels, 475 529 tokens d'entrée, 25 176 de sortie → ~0,29 $ (29 centimes)** (0,2634 $ en novembre : la fiche de départ porte déjà les 61 noms). **La passe « qui raconte ? » n'a rien coûté** : `Narration : 0 chapitre(s) designe(s) (0 appel(s))` — les 24 désignations existaient (garde-fou `deja` ajouté le 15/12).
> **Photos et rapport** : `test_voix/recaste_44_Terrienne/` (`avant.json`, `apres.json`, `RAPPORT.txt`) ; outil `test_voix/_mesurer_recaste.py`. **Copie de sûreté** : `data/nimm_epub.db.bak_avant_recaste_44_20261215_0031` (retour arrière = la recopier sur `data/nimm_epub.db`).
> **CE QUE LE COMPARATIF DIT** : 8 610 phrases (identiques) ; **90,3 % gardent leur locuteur**, 834 changent — dont **527 ne sont qu'un renommage** (« Bran » → « **Bran Ashelbi** », le nouveau cast a trouvé son nom). Reste **307 vrais changements (3,6 %)** : **80** récit → personnage, **39** personnage → récit, **188** personnage → autre (dont des **renommages utiles** : Instructeur → Geemader 68, Femme à la houppette → Mme Beckelynck 42 ; et des **échanges à vérifier** : Keane → Mikélis 16, Torkensen → Mikélis 13, Étienne Virgil ↔ Anne Collodi 9/5). **68 personnages** (61 avant) : +8 apparus (dont **Paul McCartney** — la chanson *Hey Jude* —, « Acteur de cinéma », « Foule », « Charles Perrault »), 1 disparu (Bran, renommé). **20 voix changées sur 61** (aucune n'était verrouillée avant : rien de perdu ; mais **Bran Ashelbi** et **Étienne Virgil** ont changé de voix ; **Anne Collodi, Mme Stormiwell, Gabrielle Collodi** gardent la leur). Les **24 désignations de narration sont IDENTIQUES**. `narrateur_par_chapitre` est resté à **0**, la voix du narrateur est inchangée.
> **CE QUI RESTE : L'OREILLE DE LAURENT.** Les exemples pris au hasard montrent du **mixte** : ch. 1 #361 « se dit-il. » (Virgil → récit) et ch. 2 #158 « Je te l'avais bien dit. » (récit → Anne) sont des **corrections probables** ; ch. 1 #67 « Où trouvez-vous vos idées ? » (Anne → récit) et ch. 2 #110 « a-t-elle dit froidement… » (récit → Gabrielle) sont des **régressions probables**. **On ne peut PAS encore dire que la ligne « NARRATION DE CE CHAPITRE » a amélioré le casting** : 307 phrases sur 8 610, c'est la taille ordinaire de la variance d'un LLM. Pour l'isoler il faudrait un banc « avec / sans la ligne » sur les mêmes passages.

> **💬 LA PASSE ÉCHANGES — FAIRE LIRE LES DIALOGUES COMME DES CONVERSATIONS (15/12/2026, demande de Laurent : « un LLM n'est pas au niveau d'un enfant de 12 ans pour comprendre qui parle »).** Le constat, dans *Terrienne* (livre 44), chapitre 2, phrases **308 à 317** : la Passe 1 avait **inversé tout un échange** (308-310 Anne Collodi au lieu d'Étienne Virgil, 311-314 l'inverse, puis 315, 316, 317 encore à l'envers) — et la phrase 317 « – Bon. » + 318 « Je cherche ma sœur. », qui sont **dans le même paragraphe**, portaient deux voix différentes. **La cause n'est ni un décalage de nos numéros, ni la coupure en lots** (les ruptures d'alternance sont réparties uniformément dans *Terrienne*, 14 à 20 % par tranche de 15 phrases) : **le prompt de la Passe 1 ne dit JAMAIS que les répliques en tiret alternent**, et son format de réponse (une liste de numéros par personnage) ne demande jamais de reconstituer l'échange. Le modèle remplit un formulaire ; une fois décalé d'un tour, il continue à alterner à partir du mauvais pied.
> **Deux outils neufs** (tous deux dans `test_voix/`, référencés dans `LIRE_MOI.md`) : `_passe_echanges_decouper.py` (**gratuit**) découpe un chapitre en **échanges** (par PARAGRAPHE : une réplique longue est coupée en plusieurs phrases, seule la 1ʳᵉ porte le tiret) et mesure deux défauts — **rupture d'alternance** et **paragraphe à deux voix** → sur *Terrienne* : **262 échanges, 4 690 phrases, 166 ruptures, 133 incohérences** ; `_PAYANT_passe_echanges.py` (**payant**) envoie **un échange par appel** à Gemini, avec la conversation entière, la fiche de narration, les personnages **du chapitre** et les **12 phrases de contexte** avant.
> **Résultat mesuré sur le chapitre 2 de *Terrienne* (7 appels, ~1 centime par essai ; 4 essais = ~5 centimes au total)** : les **10 phrases 308-317 corrigées exactement dans le bon sens** (308-310 → Anne Collodi, 311-314 → Étienne Virgil, 315 → Anne, 316 → Étienne, 317 → Anne), « Je cherche ma sœur » reste à Anne, et **rien d'autre ne bouge** sur les 6 autres échanges — sauf **1 point litigieux** : la phrase 91 (« Mon dernier roman est mauvais… ») que le modèle rend au **récit** au lieu d'Étienne Virgil (à trancher à l'oreille). **Livre entier : 157 échanges suspects, 9,6 centimes.** Trois pièges corrigés en route, chacun par une mesure : la fiche entière du livre (70 noms) lui fait prendre « **Conducteur** » (personnage d'un AUTRE passage) pour Étienne Virgil → **fiche du chapitre seulement** ; un échange qui avalait deux scènes a donné « **Gabrielle Collodi** » pour Anne → **la pause compte en PHRASES, pas en paragraphes** ; un plafond de 40 phrases coupait la conversation en deux → **60 phrases, et coupure à la plus longue pause de narration**.
> **CE QUI RESTE (à décider par Laurent)** : (1) **écouter** le chapitre 2 avec les 11 corrections, en particulier la phrase 91 ; (2) décider de **les appliquer** (étape 3, pas encore écrite : la base n'a PAS été touchée, le résultat est dans `test_voix/passe_echanges_Terrienne_20261215_2236.json`) ; (3) décider si la passe tourne sur **tout *Terrienne*** (9,6 centimes) puis si elle entre **dans le casting** comme la fiche de narration.

> **✅ SESSION DU 14/12/2026 — LE « NARRATEUR PAR CHAPITRE » SAIT ENFIN LIRE *TERRIENNE*.**
> Question de Laurent : *« on a le bouton "narrateurs multiples" mais si le texte n'est pas
> traité en amont par le LLM, ce bouton ne sert à rien »* — c'était **vrai**, et voici
> pourquoi : le réglage « Narrateur : par chapitre » ne cherchait qu'un **nom de
> personnage dans le titre** (le cas du *Trône de Fer*) ; sur *Terrienne* (« Chapitre N »)
> il ne trouvait rien, et **prenait « Ferlendur » (1er mot d'un chapitre) pour le
> narrateur**. Désormais une **table de désignation** (`pov_narrateurs`) dit, chapitre
> par chapitre, qui raconte : **Anne Collodi** ou **`externe`** (le narrateur du livre,
> celui du menu du bas). Elle a été remplie par une **passe IA** (Gemini, 1 appel par
> chapitre) : **1,62 centime** pour tout *Terrienne*, **8 chapitres d'Anne, 16 au
> narrateur externe**, 10 « incertain » (pages techniques) laissés de côté, **23 accords
> sur 24** avec une mesure gratuite « je / j' ». Le **chapitre 25** (« Le Saut de
> l'ange », mixte : narration à la 3ᵉ personne + journal d'Anne **déjà attribué à Anne**)
> est désigné **`externe`** à la main. Détail complet dans `ARCHITECTURE.md`
> (« 🎭 Quand le titre ne dit pas qui raconte »).
>
> **À FAIRE PAR LAURENT, DANS CET ORDRE :** (1) **relancer `START.bat`** (nouvelle table
> + route `/pov` enrichie), puis **Ctrl+F5** ; (2) ouvrir *Terrienne* et choisir dans le
> **menu du narrateur** une voix pour le Narrateur externe — **aujourd'hui c'est la voix
> d'Anne Collodi**, donc rien ne s'entendrait ; (3) allumer **« 📖 Narrateur : par
> chapitre »** ; (4) écouter le **chapitre 1** (3ᵉ personne → narrateur externe) puis le
> **chapitre 2** (1ʳᵉ personne → Anne). **Rien n'est encore écouté** : c'est l'oreille de
> Laurent qui valide. **Uniquement sur *Terrienne* pour le moment** (sa demande).
>
> **2ᵉ chantier du jour (14/12/2026) — la « fiche de narration » est entrée dans le
> casting** : après la Passe 2, si le livre alterne vraiment (filtre gratuit), le casting
> demande « qui raconte ce chapitre ? » et l'écrit dans `pov_narrateurs` ; et le **prompt
> du casting** reçoit une ligne « NARRATION DE CE CHAPITRE » quand la fiche existe.
> **Aucune dépense aujourd'hui pour ça** (vérifié en simulation : *Terrienne* 23 appels,
> *Le Trône de Fer* **0**). **Reste à mesurer** l'effet sur la qualité : un re-cast de
> *Terrienne* coûterait ≈ **26 centimes** — à décider. Rien à lancer pour Laurent : ça se
> fera tout seul au prochain casting d'un livre qui alterne.
>
> *Leçon du jour, gardée* : les numéros de phrases se comptent avec la **règle de
> découpage du livre** (`decoupe_dialogue` + `decoupe_recolle`) — *Terrienne* : 224
> phrases au ch. 25 contre 217 avec la règle d'origine, de quoi lire les locuteurs **7
> phrases à côté**.

> **Changement de priorité, 12/12/2026 (demande de Laurent)** : le chantier ouvert
> est désormais les **signalements d'écoute** — « tagger » une phrase avec son
> motif pendant la lecture (voir l'item 📌 en tête de la section suivante). Les
> trois points ci-dessous restent valables, mais passent **après** lui.
>
> ✅ **L'étape 1 est livrée le 12/12/2026** (bouton 🔖 dans le lecteur + liste
> 📌 Signets à classer). Première chose à faire : **redémarrer le serveur**
> (`START.bat`), **Ctrl+F5**, puis **éprouver le geste** sur un chapitre — un
> appui au volant, une catégorie à l'arrêt. C'est l'oreille de Laurent qui dira
> si les onze catégories tiennent ; celles qui ne servent pas partiront dans
> « Autre ».

- **0. D'abord, relancer `START.bat`** : le correctif des incises (`modules/incises.py`, verbes ajoutés) est **côté serveur** — il ne sera actif qu'après redémarrage. Puis Ctrl+F5 et **écouter *Terrienne* ch. 2 phrase 366** : « – Ah, quand-même » *(dentiste)* → « , plaisanta-t-il, » *(narratrice)* → « on se détend un peu… » *(dentiste)*.
- **1. Second passage de la passe 1 bis sur *Terrienne*** (≈ **0,6 centime**). Le correctif des verbes fait apparaître **6 nouvelles candidates**, dont **4 queues de récit** qui restent au personnage et que l'incise seule ne peut pas régler :
  - ch. 9 « …, commenta Geemader, **un peu dépassé par la complexité de la réponse de son élève** »
  - ch. 14 « …, bafouilla Torkensen, **proche de la terreur**. »
  - ch. 15 « pensa-t-elle d'abord, **puis elle se corrigea :** »
  - ch. 22 « …, hésita Ferlendur, **très embarrassé**. »

  Les trois commandes (dans cet ordre, JSON **daté et horodaté** à chaque passage — l'ancien n'est plus écrasé) :
  1. `python test_voix/_passe1bis_candidates.py --livre 44`
  2. `python test_voix/_PAYANT_passe1bis_gemini.py --verifier` puis `--je-paie`
  3. `python test_voix/_passe1bis_appliquer.py` (simulation) puis `--ecrire`

  ⚠️ Les 34 phrases déjà décidées seront **renvoyées** : comparer l'ancien et le nouveau JSON avant d'appliquer, pour ne pas changer en silence une décision que Laurent a validée à l'oreille.
- **2. Généraliser aux autres livres** (≈ 0,6 centime chacun, mêmes trois commandes avec `--livre <id>`). Ordre conseillé : d'abord un livre que Laurent connaît bien, pour juger à l'oreille.
- **3. Petit plus quand il y aura des corrections à défaire** : un lanceur double-clic pour `morceaux.oublier()` (annuler une décision sans perdre la trace), et un écran pour **voir** le journal des corrections — Laurent n'a que des `.bat` en double-clic, jamais de commande à taper.

---

## 🚩 À FAIRE EN PRIORITÉ — décidé le 22/09/2026


- [ ] **🎭 LA « FICHE DE NARRATION » EST DANS LE CASTING — LIVRÉE le 14/12/2026 (2ᵉ chantier du jour) ; reste la MESURE de son effet.** Réponse à la question de Laurent : *« est-ce que dans la boucle il faudrait donner au LLM le moyen de raisonner sur la structure de la narration […] ça ajouterait un coût, mais est-il très élevé ? »*
  **✅ CE QUI EST FAIT LE 14/12/2026 (détail dans `ARCHITECTURE.md`, « 🎭 Quand le titre ne dit pas qui raconte »)** : (1) la règle (mesure « je / j' », extraits de narration, seuil 20 %, filtre `alterne_narration`, écriture `enregistrer_narrateur`) **sort de l'atelier** et vit dans `modules/pov.py` — une seule copie, que l'outil `_PAYANT_narrateur_par_chapitre.py` **importe** désormais ; (2) la passe **`voice_casting.analyser_narration`** tourne **au moment du casting, après la Passe 2** (`_process_remaining_chapters`, dans un **try/except** : elle ne peut jamais faire échouer un casting payé), et **n'écrase pas** une désignation déjà là (la décision humaine du ch. 25 survit) ; (3) **le filtre gratuit** décide : sur *Le Trône de Fer* → **0 appel** (une seule instance narrative), sur *Terrienne* → **23 appels** (les 23 chapitres examinés) — vérifié le 14/12 **en simulation** (appel IA remplacé par un faux, rien payé) ; (4) **le prompt du casting** lit la fiche : une ligne « NARRATION DE CE CHAPITRE : le narrateur est le personnage « X » / narrateur externe » + une **consigne 11** (le format ne change pas) — **sans désignation, le prompt est exactement celui d'avant** ; (5) **l'estimation du coût** ajoute prudemment 1 appel par chapitre (`narration_calls` = 2 200 caractères, 80 tokens de sortie). **Un filtre sur le texte BRUT a été essayé et écarté** : il déclenchait à tort sur Monte-Cristo, 22/11/63 et les *Dialogues* (le « je » des dialogues compte).
  **CE QUI RESTE / N'EST PAS MESURÉ** : (1) **l'effet sur la qualité de l'attribution** — c'est une **hypothèse** : il faudrait un **re-cast de *Terrienne*** (≈ **26 centimes**, 79 appels en 17/11) et comparer, ou un banc sur 2-3 chapitres avec / sans la ligne ; (2) un **livre neuf** n'a pas encore sa fiche au moment de la Passe 1 : la ligne du prompt ne sert donc **qu'au re-cast** (et à *Terrienne*, qui a ses 24 désignations) ; (3) les **autres livres** ne sont pas touchés (la passe ne se déclenche que sur un livre qui alterne, et seulement à son prochain casting).
  **CE QU'ON DEMANDE AUJOURD'HUI AU LLM DU CASTING** (`modules/voice_casting.py`, `_build_prompt`) : des **lots de 150 phrases** (`BATCH_SIZE`), plus une **fiche de personnages** (nom, genre, âge) accumulée des chapitres précédents. Sa réponse est **un format fermé** : `nouveaux`, `repliques` {nom: [numéros]}, `douteux` — **toute phrase non citée est de la narration**, et **aucune case n'existe pour dire « ce chapitre est raconté par un autre narrateur »**. Il ne voit **jamais un chapitre entier** (2 à 3 lots pour *Terrienne* : 8 610 phrases, 79 appels), encore moins le livre ; la **Passe 2** ne fait que **fusionner les doublons de noms** (elle ne voit pas le texte). Donc ce n'est pas « Gemini ne sait pas » : **on ne lui demande pas, et le format le lui interdit** (même chose que la leçon du 08/12 sur les queues d'incise).
  **CE QUE ÇA COÛTE — MESURÉ** : le **casting de *Terrienne*** (journal `data/journal_tokens.csv`, 17/11/2026, **79 appels**, 411 521 tokens d'entrée, 25 713 de sortie) = **0,2634 $ ≈ 26 centimes**. La **passe « qui raconte ce chapitre »** du 14/12 (34 appels) = **1,62 centime**, soit **6 %** du casting. Ajouter au prompt du casting une ligne « narration : Anne Collodi (1re personne) / narrateur externe » ≈ 21 tokens par appel × 79 → **0,07 centime**. Un **appel de synthèse par livre** (digest des chapitres, ~10 000 caractères) ≈ **0,25 centime**. Total ≈ **2 centimes sur 26 (+8 %)**.
  **CE QUI EST DÉJÀ LA BONNE BRIQUE** : la passe du 14/12 (une question par chapitre), la table `pov_narrateurs`, et le **contrôle croisé gratuit** (part de « je / j' » dans la narration : 34,6 – 38,5 % contre 0 – 4,5 % sur *Terrienne*) qui a donné **23 accords sur 24**.
  **RECOMMANDATION** : ✅ produire une **« fiche de narration » par chapitre** (qui raconte, à quelle personne) **au moment du casting**, la **donner au prompt du casting** (une ligne) **et** au lecteur (la table) ; garder le format fermé (« personnage du casting / externe / incertain »), le contrôle croisé et le repli inoffensif (sans réponse, la lecture ne change pas). ❌ **ne pas** envoyer le livre entier à un LLM « pour qu'il réfléchisse » : *Terrienne* = 8 610 phrases ≈ 160 000 tokens d'entrée (≈ 7 centimes) plus une longue sortie, pour un bénéfice **non mesurable** ; ❌ ne pas lui laisser choisir les voix (c'est le casting actuel + l'oreille de Laurent). **À retenir sur « toi tu le fais naturellement »** : ce n'est pas de l'intuition, c'est une **boucle** (lire, compter, croiser la base, se tromper, corriger — les 7 phrases du ch. 25 !). Pour qu'un LLM « voie » la même chose, il faut lui donner **ce que je regarde** : les extraits, le casting, et **les chiffres**.
- [ ] **🎭 QUI RACONTE CHAQUE CHAPITRE QUAND LE TITRE NE LE DIT PAS (*Terrienne*) — LIVRÉ le 14/12/2026, reste l'ÉCOUTE de Laurent.** Demande de Laurent : *« dans NIMM ePub on a un système qui peut attribuer plusieurs narrateurs […] je ne crois pas que le livre ait été traité par le LLM en narrateurs multiples. Du coup, on a le bouton "narrateurs multiples" mais si le texte n'est pas traité en amont par le LLM, ce bouton ne sert à rien. Qu'en penses-tu ? »* — **vrai** : `modules/pov.py` ne reconnaissait un narrateur que par le **titre** ou la **première ligne** ; sur *Terrienne* (chapitres « Chapitre N ») il ne trouvait rien et prenait même **« Ferlendur »** pour le narrateur du chapitre 22. **Livré** (détail dans `ARCHITECTURE.md`, « 🎭 Quand le titre ne dit pas qui raconte ») : une **table `pov_narrateurs`** (chapitre → nom du casting, ou `externe` = le narrateur du livre), une règle unique `resoudre_chapitre()` où la désignation **l'emporte** et où `externe` **arrête** les règles automatiques, la route `/pov` qui la lit, **aucune ligne du lecteur (`app.js`) touchée**. **La passe IA** (`test_voix/_PAYANT_narrateur_par_chapitre.py`, lanceur `_PAYANT_NARRATEUR_PAR_CHAPITRE.bat`) : **34 chapitres, 1,62 centime**, **8 chapitres d'Anne Collodi** / **16 au narrateur externe** / **10 incertains** non écrits ; **23 accords sur 24** avec la mesure gratuite « je / j' » (34,6 – 38,5 % contre 0 – 4,5 %) ; le **chapitre 25** (mixte) tranché **`externe` à la main** — son journal d'Anne était **déjà** attribué à Anne (11 phrases), rien à corriger. **Uniquement sur *Terrienne*** (demande de Laurent). **CE QUI RESTE** : (1) **relancer `START.bat`**, Ctrl+F5 ; (2) choisir la voix du **Narrateur externe** dans le menu (aujourd'hui : **celle d'Anne**) ; (3) allumer « 📖 Narrateur : par chapitre » ; (4) **écouter** le ch. 1 (externe) et le ch. 2 (Anne). **Non fait** : les autres livres (la passe ne tourne que sur *Terrienne*), et l'aperçu de la page qui **n'annonce pas encore** le changement de narrateur comme il annonce les POV reconnus.
- [ ] **📌 LES SIGNALEMENTS D'ÉCOUTE — « tagger » une phrase pendant qu'on l'écoute, avec le motif (demande de Laurent, 12/12/2026).** Ses mots : « ce qui me manque, c'est de pouvoir, quand je suis en train d'écouter, tagger les phrases problématiques […] un système de signet avec le problème décrit. On les listerait, et je pourrais faire un signet accompagné du souci que je remarque sur la phrase. » Motifs cités par lui : **mauvais narrateur/personnage**, **prononciation d'un mot** (« souvent l'anglais est lu à la française »), **parasites dans la voix** (souffle, sons).
  **CE QUI EXISTE DÉJÀ, ET CE QUI MANQUE.** `bookmarks` (6 lignes) ne sait dire qu'un **onglet de lecture** (chapitre + curseur + étiquette) : ni phrase, ni motif, ni voix. Et `corrections_locuteur` est branchée mais **vide (0 ligne)** — le constat était déjà écrit ici le 08/12 : « **aucune route ne permet de corriger le locuteur d'une phrase** […] la vérité terrain est le préalable, pas les protocoles ». Ce chantier est donc le **chaînon manquant** de la passe 1 bis, du banc des désaccords et de la mémoire des corrections : sans lui, ce sont des IA qui se comparent entre elles.
  **LE PRINCIPE, DIT PAR LAURENT (12/12/2026) : DU PRÉ-DÉBUG, PAS DE LA CORRECTION.** Ses mots : « Les signets ne corrigent rien, ils servent juste à ce que je puisse accéder plus rapidement aux soucis constatés, puis on regarde ensemble ici. **Pas de correction alors que le lecteur est en route.** » Conséquence de conception : **aucune écriture dans `speaker_attribution`, `corrections_locuteur` ni `sentence_parts` pendant la lecture** — le bouton n'écrit que dans `signalements`. On corrige **à la maison**, depuis la liste. (Laurent fait déjà « un peu comme ça », mais il doit **relancer le lecteur pour se rappeler quel était le souci** : c'est ce rappel que la liste supprime.)
  **DEUX GESTES, PAS UN.** « Soit je *marque* l'endroit voulu, soit je *marque + catégorie*. » Donc **un bouton principal « 🔖 Marquer »** (un appui = signet sans catégorie, à classer plus tard) **et les pastilles de catégorie juste à côté** (un appui = marqué et catégorisé du premier coup). Une catégorie peut rester vide ; la liste trie les **non classés en premier**.
  ⚠️ **MAIS LAURENT ÉCOUTE AU VOLANT — la contrainte de sécurité passe avant l'ergonomie** : dans l'écran de lecture, **UN SEUL bouton, gros**, à portée de pouce (on marque sans quitter la route). **Les catégories se choisissent à l'ARRÊT, depuis la liste** : chaque signet non classé est une ligne, on lui donne sa catégorie d'un appui, à la maison. C'est aussi ce qui rend l'étape 1 plus petite et plus sûre (moins de code dans `app.js`, et aucun geste à faire en roulant).
  **LES CATÉGORIES PROPOSÉES — celles de Laurent, plus celles que le projet a DÉJÀ rencontrées** (chacune renvoie à un défaut daté : elles ne sont pas inventées) :
  1. **🎭 Mauvais locuteur** — avec un sous-choix utile : « le narrateur lit une réplique » / « un personnage lit du récit » / « c'est un autre personnage ». (Cas réel de *Terrienne* ch. II, phrase 367, 08/12.)
  2. **✂️ Fin de réplique** — la fin de la phrase part chez le personnage alors qu'elle est racontée, ou l'inverse : c'est la « queue d'incise » (« bouche ouverte », 08/12), et **4 217 répliques** sont dans ce cas au plafond.
  3. **🗣️ Mot mal prononcé** — avec le mot et, si possible, « comment je veux l'entendre ». (L'anglais lu à la française : la table `modules/prononciation.py` **n'arrive pas jusqu'à Qwen**.)
  4. **🔢 Nombre, date, heure ou sigle mal lus** — vécu le 03/10 : « à 180 degrés » → « à pi huit-cent degrés » ; *22/11/63* en est plein.
  5. **🔊 Parasite, bruit, bafouille** — souffle, clic, saturation, syllabe répétée (la « voix aiguë » de « cuir chevelu » et la bafouille du 03/10, **jamais reproduite depuis** faute d'exemple noté : ce signet la donne enfin).
  6. **📏 Débit, hauteur, volume** — trop vite, trop lent, trop aigu, trop fort. (La hauteur et la vitesse sont réglées **par personnage** : le défaut revient alors sur chaque phrase du même rôle.)
  7. **🩹 Couture entre deux phrases** — clic, mot mangé ou mot répété au raccord (celui du contexte glissant, 26/10 : « un petit clic entre phrase 1 et 2 »).
  8. **🕳️ Phrase sautée, ou jouée deux fois** — panne de la file audio, presque invisible sans un marque.
  9. **👓 Le texte affiché n'est pas celui qu'on entend** — un mot manquant ou en trop (arrive avec les incises, les abréviations, les majuscules).
  10. **🎙️ La voix ne colle pas au personnage** — timbre trop jeune/vieux, accent involontaire : à revoir au **casting**, pas dans la phrase.
  11. **📝 Autre** — avec une note libre. **Dix catégories, c'est déjà beaucoup** : si Laurent trouve la liste trop longue, on garde les six premières et tout le reste va dans « Autre ».
  **DESIGN PROPOSÉ (à valider, niveau 3).** Table **`signalements`** (journal additif, jamais d'écrasement) : `book_id`, `user_id`, `chapter_index`, `sentence_idx`, **`texte`** (la phrase au moment du signalement — même raison que `corrections_locuteur`, leçons du 18/09 et du 08/12 : les numéros bougent), **`voice_id` utilisé** (sans lui, un parasite n'est pas reproductible), `motif` (vide = non classé), `mot`, `graphie_proposee`, `note`, `statut`, `date`. Écran : **le bouton et les pastilles dans le tiroir d'écoute des phrases**, puis **une liste par livre** (non classés d'abord, filtre par motif, réécoute de la phrase, export CSV pour l'atelier).
  **CE QUE CHAQUE MOTIF DÉBLOQUE (vérifié dans le code le 12/12/2026) :**
  - **`locuteur`** → **étape 2, depuis la liste** : écrit dans `speaker_attribution` **et** dans `corrections_locuteur` (`modules/corrections.py`, `corriger_phrase` fait déjà les deux). C'est ainsi que la mémoire se remplit — **à la maison**, pas en écoutant.
  - **`prononciation`** → **étape 3** : **trou réel trouvé le 12/12, `modules/prononciation.py` n'est appelé QUE par Kokoro (`tts.py` l. 713) et Piper (l. 825) ; `synthesize_qwen`, le moteur en service, ne l'appelle PAS.** Aucune correction de prononciation n'existe donc aujourd'hui sur les livres. Une table **par livre** + l'appel dans `synthesize_qwen` rendrait le signalement directement audible. (La clé du cache porte sur le texte transformé : vérifier qu'aucun ancien audio n'est resservi.)
  - **`parasite`** → **étape 1, le signet suffit** : le mode diagnostic existe (`modules/diagnostic.py`, `NIMM_DIAGNOSTIC=1`, 6 étapes tracées, cache ignoré) et **attend depuis le 03/10 « un exemple concret de Laurent (livre + phrase + voix) »**. Le signalement fournit exactement ça, et le diagnostic rejoue la chaîne sur **cette** phrase.
  **TROIS ÉTAPES, CHACUNE UTILE SEULE** : (1) **table + bouton + pastilles + liste**, sans rien corriger — c'est le pré-débug voulu par Laurent, et **rien ne peut casser** (aucune lecture du lecteur ne change) ; (2) **la correction depuis la liste, à la maison** (locuteur → `modules/corrections.py`, déjà prêt ; fin de réplique → `modules/morceaux.py`, déjà prêt) — **jamais pendant l'écoute** ; (3) la prononciation **par livre**, appliquée dans `synthesize_qwen`. Sauvegarde de la base avant toute écriture ; `frontend/app.js` et le tiroir d'écoute = zone sensible (54 tests avant/après).
  ✅ **ÉTAPE 1 LIVRÉE LE 12/12/2026 — le socle : marquer, lister, classer.** Quatre pièces, et **aucune ne touche à la lecture**. (1) **`modules/signalements.py` (neuf)** : la table `signalements` (état, pas journal : `user_id`, `book_id`, `chapter_index`, `sentence_idx`, `texte`, **`voix`**, `motif`, `mot`, `graphie`, `note`, `statut`, `date`, `modifie`), les **onze catégories** dans une seule définition (`MOTIFS`, que la page ne recopie pas), et les refus qui protègent (motif inconnu, signet d'autrui). (2) **`main.py`** : table créée au démarrage, et **cinq routes** — `GET /api/signalements/motifs` (déclarée **avant** `/{book_id}`, sinon FastAPI lit « motifs » comme un numéro de livre), `POST`, `GET` (non classés d'abord), `PUT` (classer), `DELETE` ; toutes vérifient que le livre et le signet appartiennent au profil. (3) **`index.html` + `styles.css`** : **un huitième bouton 🔖 dans la barre de lecture** (compte rond sacrifié : Laurent écoute **au volant**, un menu serait un geste de trop) et le panneau **📌 Signets** du tiroir (catégorie d'un appui, remarque libre, retour à la phrase d'un appui). (4) **`app.js`** : `_signalerPhrase` (un appui → un signet avec chapitre, phrase, texte et **voix employée**), chargement/rendu/classement/suppression, compteur du bouton.
  **VÉRIFIÉ, CHIFFRES EN MAIN** : **56 tests au vert, 1 échec — et c'est le rouge d'avant** (`test_corrections_voix_appliquees.py`, Théodore/Aubin, diagnostiqué le 24/10) : **zéro régression**. Deux tests neufs — `test_signalements.py` (base jetable : refus, doublon d'un second appui, étanchéité entre profils, non classés d'abord, et **la preuve qu'un signet ne touche ni `speaker_attribution`, ni `corrections_locuteur`, ni `sentence_parts`**) et `test_signalements.js` (le bouton est dans la barre de lecture ; la pose n'appelle **ni** `loadChapter`, **ni** le curseur, **ni** la synthèse, **ni** le casting) — plus `_verif_routes_signalements.py`, qui passe les **cinq routes de bout en bout** sur la vraie base **sans laisser une ligne**. Sauvegardes datées : `data/nimm_epub.db.bak_avant_signalements_20261212`, `main.py.bak_avant_signalements_20261212`, `frontend/{app.js,index.html,styles.css}.bak_avant_signalements_20261212`.
  ⚠️ **POUR QUE ÇA MARCHE À L'ÉCRAN** : **redémarrer le serveur** (`START.bat`) — les routes sont côté serveur — puis **Ctrl+F5**.
  **CE QUI RESTE, ET QUI EST VOULU** : (a) **l'étape 2**, corriger depuis la LISTE (locuteur → `modules/corrections.py`, fin de réplique → `modules/morceaux.py`), jamais pendant l'écoute ; (b) **l'étape 3**, la prononciation **par livre** dans `synthesize_qwen` ; (c) la page écrit aujourd'hui le mot fautif dans `note` — les colonnes `mot` et `graphie` sont **prêtes** et attendent l'étape 3.

- [ ] **🧾 L'AUDIT DE CHATGPT (12/12/2026) — ce qu'on garde, ce qu'on écarte, et pourquoi.** Audit statique de tout le programme, demandé par Laurent et **vérifié point par point contre le code le 12/12/2026** (lecture seule, aucun fichier touché par l'audit).
  **SES ERREURS DE FAIT (bon à savoir pour les prochains audits).** Ses **chiffres de lignes sont faux de 8 à 15 %** : `frontend/app.js` annoncé **7 779** (réel **7 135**), `main.py` **3 502** (**3 049**), `modules/tts.py` **2 341** (**2 092**), `modules/voice_casting.py` **2 306** (**1 986**), `ARCHITECTURE.md` **6 321** (**5 622**), `core/epub_parser.py` **278** (**235**). En revanche son compte des tests est **exact** (53 OK, 1 en échec au dernier passage du 08/12). → il a lu les **documents** et les **rapports**, il n'a pas compté les fichiers : chaque « j'ai constaté dans le code » est à revérifier.
  **DÉJÀ RÉGLÉ OU DÉJÀ LIVRÉ — il ne le savait pas.** (1) son alerte n° 1, « identité permanente des phrases » : la règle de découpage est **épinglée livre par livre** (`books.decoupe_dialogue`, `decoupe_recolle`, `_regle_du_livre`), et la divergence page/serveur a été **mesurée le 18/11** (`_mesurer_divergence_page.py`) puis corrigée par le recollement. (2) son n° 5, « banc de classement des LLM » : **il existe depuis le 24/09** (`_PAYANT_banc_desaccords.py`, `_PAYANT_comparer_providers_passage.py`, `_banc_incises.py`). (3) son n° 4, « mémoire des corrections » : **livrée le 08/12** (`corrections.py`, `morceaux.py`) — elle est **vide**, c'est tout (voir l'item des signalements, qui la remplit). (4) son n° 9, « doc synthétique » : la doc est **déjà auditée mécaniquement** (`_auditer_documentation.py`). (5) son n° 2 : il appelle « faiblesse » un **choix commenté** (les phrases absentes = narration, sinon le filet de sécurité crie au loup sur des milliers de phrases justes) — ce qui manque vraiment, c'est un **compteur de couverture** : un lot où l'IA n'utilise que 30 numéros sur 200 doit se voir tout de suite.
  **CE QU'ON GARDE (ordre de travail proposé, à trancher avec Laurent).** ① **La bibliothèque** : importer sous un **nom unique** (`main.py` l. 934 garde le nom d'origine — deux profils qui importent le même nom **partagent le même fichier physique**, et la suppression de l'un casse l'autre ; 18 livres, 3 profils, aucun doublon aujourd'hui) + ne jamais supprimer un fichier encore référencé + taille maximale à l'import. ② **La serrure réseau** : réserver les routes sensibles (`/api/serveur/redemarrer`, suppression d'un livre, vidage du cache) aux adresses **Tailscale / localhost**. ③ **Le compteur de couverture** de la réponse IA (gratuit, aucun appel). ④ **Le contrôle anti-dérive du découpage** (gratuit, lecture seule : « le découpage d'aujourd'hui redonne-t-il le même nombre de phrases qu'au moment du casting ? ») — préféré à ses empreintes de texte sur **158 938 lignes** de `speaker_attribution`, migration lourde pour un risque déjà neutralisé.
  **CE QU'ON ÉCARTE, ET POURQUOI.** **Direction émotionnelle des personnages** : aucun moteur ne sait *jouer* une intention, la leçon du 16/09 interdit de traduire la colère en vitesse/hauteur, et une intention devinée par une IA est invérifiable à l'oreille en masse. **Découpage de `app.js` / `main.py`** : le filet, ce sont les **54 tests**, pas le nombre de fichiers — c'est du risque sans gain à l'usage. **Fiche « état actuel » rédigée à la main** : elle dérivera ; si on la fait, il faut la **générer** par un script.
  **LE POINT QUI RESTE OUVERT : Théodore (`Homme002`).** J'ai d'abord cru à un test périmé ; **c'est faux** — le BACKLOG du 24/10 l'avait déjà diagnostiqué (six voix dont le texte annoncé ne colle plus au WAV ; celui de Théodore commence au milieu d'un mot, « tait méconnaissable… »). **Ne pas « réparer » le test en changeant son attendu** : c'est la **voix** qu'il faut trancher (remettre le texte de la réparation du 20/10, ou l'audio qui correspond au texte), avec Laurent ou NIMM Voix. Deux contrôles rouges sont exactement Théodore et Aubin.

- [ ] **🧠 LA MÉMOIRE DES CORRECTIONS EST LIVRÉE (08/12/2026) — et c'est la fondation pour faire trancher les « cas tordus » par l'IA.** Demande de Laurent, dans la continuité de l'incise : « *idéalement si on peut conserver des données, elles pourraient servir à l'avenir* ». **C'est fait** : table `corrections_locuteur` (journal : phrase, avant, après, source, note, date), module `modules/corrections.py` (`corriger_phrase` écrit la lecture **et** la trace, remet à jour `voices.line_count`), branchement au démarrage (`init_db`) et dans l'outil `test_voix/_corriger_locuteur.py`, test **`test_voix/test_memoire_corrections.py`** (base jetable, **21 contrôles / 0 échec**) inscrit dans la batterie. Sauvegarde de la base avant création : `data/nimm_epub.db.bak_avant_memoire_20261208`. **Le texte de la phrase est gardé exprès** : sans lui, une correction mourrait au premier re-découpage (les numéros bougent — leçon du 18/09/2026). **Retour arrière** : la table est purement additive, aucune route du lecteur ne la lit.
  🎯 **CE QUE LA MESURE DONNE POUR LA SUITE — la passe ciblée est dimensionnée.** Laurent a raison sur le fond : ce que je repère, un LLM peut le trancher. Mesure du 08/12 (`_diag_queues_incises.py`, **15 livres castés**) : les queues d'incise sont **4 219 sur 69 370 répliques (6,08 %)**, mais **1 371 seulement (1,98 %)** sont de **vrais cas tordus** (queue sans guillemet, **sans** marqueur de 1re/2e personne, moins de 80 caractères) — c'est-à-dire **une poignée par livre**, exactement ce que Laurent supposait : **Terrienne 34**, *22/11/63* **18**, *Shantaram* **166**, *Notre-Dame* **214**, les Monte-Cristo **129 à 155**, le chapitre d'essai **0**. À ce volume, **un appel par livre** suffit — quelques centimes, pas 14,89 $ comme le protocole « 1 phrase à la fois ».
  🧩 **POURQUOI ÇA NE MARCHAIT PAS, ET CE N'EST PAS LE PROMPT : C'EST LE FORMAT.** Le prompt actuel demande **un locuteur par PHRASE** (`"repliques": {Nom: [ids]}`) : le LLM **n'a aucun champ** pour dire « le début est à Virgil, la fin est au récit ». Un modèle parfait resterait muet. C'est une limite du **format de sortie**, pas de sa compréhension — et c'est la vraie réponse à la question de Laurent (« est-ce un défaut du prompt ? »).
  📐 **LE DESIGN — « Passe 1 bis » (option A retenue par Laurent le 08/12/2026, et DÉJÀ LIVRÉE côté stockage).** (1) le code repère les candidats **gratuitement** (c'est écrit : `_diag_queues_incises.py`, filtre `_candidat_llm`) ; (2) un appel contenant les phrases candidates **avec 2 phrases de contexte** de chaque côté, et une question **binaire** par morceau : « ce morceau est-il PRONONCÉ par le personnage, ou est-il du RÉCIT ? » ; (3) la réponse s'écrit avec `source='ia'` (le journal distingue déjà l'IA d'un arbitrage humain) ; (4) **la lecture sait déjà découper** une phrase aux positions reçues (`_morceauxDeLaPhrase`). **✅ LIVRÉ le 08/12/2026 (option A)** : table `sentence_parts` + module `modules/morceaux.py` (`enregistrer`, `oublier`, `pour_phrase`, `pour_chapitre`) + test **`test_voix/test_morceaux.py`** (base jetable, refus, dernière décision, annulation) créée par `init_db()`. **✅ FAIT LE 08/12/2026, LES TROIS POINTS** : (a) **la lecture est branchée** — point d'entrée **`GET /api/books/{id}/chapter/{n}/morceaux`** (contrat séparé de celui des incises, qui ne bouge pas), chargé **toujours** par la page (`_chargerMorceaux`), et `_morceauxDeLaPhrase` **cumule** les deux sources (incises décidées + incises de parole), trie, et ignore tout intervalle qui se recouperait ; sans décision, la lecture est **exactement** celle d'avant. **Parité Python/JavaScript vérifiée** (`_test_morceaux_incises.py` : **24 cas identiques, aucun caractère perdu**, dont 5 contrôles neufs sur le morceau décidé, réglage muet compris). (b) **la passe est écrite** : `_passe1bis_candidates.py` → `_PAYANT_passe1bis_gemini.py` → `_passe1bis_appliquer.py`. (c) **le moteur est tranché par la mesure** : Gemini (voir la ligne du dessus). **18 décisions appliquées sur *Terrienne*** (`sentence_parts`, source `ia`), **relancer n'écrit rien de plus** (idempotent), copie datée `nimm_epub.db.bak_avant_morceaux_20261208_1558`. **CE QUI RESTE** : **l'oreille de Laurent** (relancer le serveur, recharger la page, écouter le chapitre 1 — phrase 143 « presque déçu qu'elle parle d'elle… » et phrase 367 « bouche ouverte »), puis **généraliser aux autres livres** (≈ 0,6 centime chacun, outils prêts).
  🤖 **« UNE IA QUI NE PRODUIT RIEN ET QUI DONNE SON AVIS » — c'est un CLASSIFIEUR (cross-encoder, NLI, « reranker »), et c'est peut-être le bon moteur pour cette passe (question de Laurent, 08/12/2026).** Ce type de modèle reçoit **un texte + une option** et rend un **score** : on garde la meilleure option. Il ne génère donc **aucun texte** (pas d'invention de nom, très rapide, gratuit en local, quelques millièmes de centime en API). Candidats multilingues ou français : `BAAI/bge-reranker-v2-m3`, `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli`, `cmarkea/distilcamembert-base-nli` ; côté API payante, Cohere Rerank et Jina Rerank sont de la même famille (comme les « reward models » du RLHF). **Pourquoi ça colle à notre cas** : la Passe 1 bis est un **choix parmi 2 ou 3 options** (« prononcé » / « récit » / « incertain »), pas une rédaction — exactement sa nature. Et surtout il rend une **probabilité** : on saurait **quand il hésite**, donc on n'enverrait au LLM payant **que les hésitations**. **Vérifié le 08/12/2026 : `torch`, `transformers` et `sentence_transformers` sont DÉJÀ installés** sur la machine — il ne manque que le téléchargement du modèle (**300 Mo à 1 Go, une seule fois**). ⚠️ **Limites honnêtes** : il ne « comprend » pas un roman (il compare un texte à une option, il ne raisonne pas sur l'alternance des répliques) ; il ne saura pas choisir **lequel** des 61 personnages parle ; et **on ne sait pas s'il sera bon** — le petit génératif local était à **9 %**, mais ce n'est pas la même technologie. **Ça se mesure** : le passage piège et le banc des désaccords existent déjà. **Prochaine étape proposée** : l'essayer sur les **34 candidates de *Terrienne*** (gratuit, local) avant d'écrire la passe.
  🎯 **RÉSULTAT DE L'ESSAI, MESURÉ LE 08/12/2026 (option B : la référence Gemini d'abord, le classifieur local ensuite, sur les 34 phrases de *Terrienne*).** Outils : `_passe1bis_candidates.py` (gratuit), `_PAYANT_passe1bis_gemini.py`, `_passe1bis_classifieur.py` (avec un mode `--formules`), tous référencés dans `test_voix/LIRE_MOI.md` ; les phrases et les deux jeux de décisions vivent dans `test_voix/passe1bis_Terrienne_20261208.json` (ignoré par Git). **Rien n'a été écrit dans la base.**
  ✅ **LA RÉFÉRENCE EST EXCELLENTE — et elle ne coûte rien** : Gemini `3.7-flash`, **13 appels** (un par chapitre), **34 phrases**, coût réel **0,0061 $ (0,61 centime d'euro)**. Répartition : **15 « prononcée » / 18 « récit » / 1 « incertain »**, et **toutes les décisions vérifiables sont justes** : « bouche ouverte » → **récit** (l'exemple de Laurent), « pas ça » → **prononcée** (le piège), « bien sûr… » → prononcée, « et elle s'en est allée » → récit, « mais le léger tremblement de ses lèvres… » → récit, « et il détourna le regard » → récit. Il a même répondu **« incertain »** là où c'était trouble (« imperturbable, bonsoir, Storm… ») : c'est précisément le **signal de doute** qu'on cherchait, et il vient gratuitement.
  ❌ **LE CLASSIFIEUR LOCAL NE SAIT PAS FAIRE CE TRAVAIL (mesuré, pas supposé)** : `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli` (**552 Mo**, téléchargé une fois, **processeur**), **accord 16/34 (47 %)** avec la référence — et il se trompe **sur les deux cas dont on est sûrs** (« bouche ouverte » → *prononcée*, « pas ça » → *récit*). Sur **6 cas dont la réponse est connue**, **trois formulations** de la question ont été essayées (`--formules`) : **3/6, 1/6, 3/6** — le niveau du hasard. **Les causes sont mesurées** : (1) une queue présentée **entre guillemets** est lue comme une **CITATION**, et le modèle sature (**probabilité 1,00 pour les deux options**) ; (2) une affirmation qui **nomme un personnage absent du texte** n'est pas vérifiable par lui (« prononcé par Étienne Virgil » à propos d'un « dit-il » → **0,001**), d'où un **biais massif vers « récit »** ; (3) ce type de modèle juge qu'une phrase est plausible, il ne connaît **pas les conventions du roman** (« ce qui suit une incise est souvent un geste »). **L'idée de Laurent était juste ; c'est ce modèle-ci, sans apprentissage, qui ne suffit pas.**
  💡 **CE QUE ÇA CHANGE, ET C'EST DÉCISIF POUR LA SUITE** : **il n'y a aucune raison économique** de chercher un moteur local, puisque la référence coûte **0,61 centime par livre** (34 phrases) — l'argument de départ (« ce sera moins cher ») tombe. Le classifieur redeviendra le bon candidat **le jour où on aura accumulé des corrections** (la mémoire + `sentence_parts`) pour l'entraîner sur **NOTRE** question : c'est exactement ce que la table `corrections_locuteur` rend possible, et ça donne enfin une raison à la collecte. **Ce qui reste à faire** : écrire les décisions `récit` dans `sentence_parts` (source `ia`) et **brancher la lecture** dessus, pour que Laurent **écoute** les 18 morceaux de *Terrienne* avant qu'on généralise.

- [ ] **🔍 LA « QUEUE D'INCISE » — ce qui reste APRÈS une incise retirée (mesuré le 08/12/2026, plafond 4 217 répliques).** Signalement de Laurent sur *Terrienne* : « `– Aa arhh…, fit Virgil, bouche ouverte.` » — il entend « bouche ouverte » dans la voix de Virgil. **Ce n'est PAS une erreur de casting** : vérifié en base (livre 44, ch. II, phrase 367), l'IA a bien donné la phrase à **Étienne Virgil**, et c'est juste — c'est lui qui dit « Aa arhh… ». Le défaut est que `modules/incises.py` retire « , fit Virgil, » et **laisse le complément** qui suit la virgule fermante ; le lecteur coupe la phrase aux positions reçues, donc ce qui reste après l'incise part chez le personnage. **Mesure gratuite** (`_diag_queues_incises.py`, **15 livres castés, 129 418 phrases**) : **4 217 répliques (6,08 %)** gardent quelque chose après l'incise — mais c'est un **PLAFOND, pas un nombre d'erreurs** : les exemples montrent que la grande majorité est la **SUITE de la réplique** (« — Non, dit-il, pas ça. » → « pas ça » **est** prononcé, c'est juste). Répartition : `RECIT_3E` 2 130, `INDECIS` 1 942, `ET_SUJET` 145 — et les deux familles « récit » contiennent surtout du dialogue (« et **vous** serez payé », « mais **vous** allez en juger »). **Aucune expression régulière ne tranchera** : « pas ça » et « bouche ouverte » ont la **même forme** et un sens opposé. C'est donc un cas d'**oreille** (ou de LLM), pas de règle — dit franchement après avoir cru l'inverse. *À traiter plus tard* : une liste de phrases à arbitrer (voir l'item « mémoire des corrections ») plutôt qu'une correction automatique.
  ✅ **ET LE VRAI BUG ÉTAIT AILLEURS — CORRIGÉ le 08/12/2026 : LES INCISES EN DOUBLE DÉTRUISAIENT DU TEXTE PRONONCÉ.** En cherchant la mesure, `_diag_queues_incises.py` a trouvé **33 phrases** où deux incises se recouvrent. Cause : `_matches()` passait **six motifs** sur la même phrase et **empilait les résultats sans dédoublonner** ; or deux motifs trouvent souvent **exactement la même incise** (« , se dit-il, »). Comme `retirer_incises()` retire les morceaux **du plus loin au plus près**, la même incise était retirée **deux fois**, sur des indices qui avaient déjà bougé → **des mots prononcés disparaissaient**. Cas réels : `« Voyons, se dit-il, soyons homme ! »` → **`« Voyons me !`** ; `« Ce qu'on fit, se répondit-il en souriant, des ensevelisseurs d'Alaric… »` → « des ensevelisseurs d'Alaric » **avalé** ; `« — Et cette femme, monsieur Lucien, dit Eugénie, avez-vous remarqué comme elle est belle ? »` → **`— Et cette femme, monsieur Lucien`** (toute la question perdue). **Deux causes distinctes, deux parades** : (1) `_matches()` rend désormais un **`set`** (même incise trouvée deux fois = une seule) ; (2) `incises()` **garantit des intervalles qui ne se recouvrent jamais** — « le plus à gauche gagne », et une incise qui contient « ? », « ! » ou « ; » est **refusée** (un signe fort coupe la parole : le motif a débordé sur la réplique). Sauvegarde : `modules/incises.py.bak_avant_doublons_20261208`. **Vérifié** : les trois suites d'incise passent à **108 contrôles / 0 échec** — alors que **3 échouaient déjà avant** (`— Et lui, se demanda-t-elle, que faisait-il ?` → `— Et lui`, `— Non, se reprit-il, ce n'est pas cela.` → `— Non cela.`) : le test disait donc la vérité depuis le 24/09 et personne ne l'avait relancé. Et `_verifier_incises_avant_apres.py` sur **129 418 phrases** : **59 phrases changent, 59 RESTAURENT du texte perdu, 0 vidée, 0 raccourcie**. **Aucun re-cast, aucun index touché** : le texte affiché ne bouge pas, seule la version **parlée** est réparée. Rien à vider à la main : la clé du cache audio porte **le texte envoyé au moteur**, donc les 59 phrases se **régénèrent toutes seules** à la première écoute. *Leçon* : les tests d'incise n'étaient pas dans le réflexe de fin de session ; ils le sont désormais.
  🔧 **ET LA LISTE DES VERBES ÉTAIT TROP COURTE — corrigé le même soir (signalement de Laurent).** Deuxième phrase qu'il entend de travers : « – Ah, quand-même, **plaisanta-t-il**, on se détend un peu… » (*Terrienne*, ch. II, phrase 366, la voisine de la précédente) — **tout** était lu par le dentiste. La cause n'est pas l'IA : « plaisanta » **n'était pas dans la liste des verbes de parole**, donc l'incise n'était **même pas vue**. Mesure (`test_voix/_diag_verbes_risques.py` + `_diag_queues_incises.py`, 15 livres castés) : **131 formes** manquaient — « commenta » 12 fois, « approuva » 13, « rétorqua » 13, « annonça » 10, « affirma » 9, « pensa » 9. **La liste est désormais en DEUX morceaux, et c'est le point important** : la liste **historique** (`VERBES`) n'a **pas bougé** d'un iota (elle seule autorise « , dit **le comte** ») ; les formes **ajoutées** (`VERBES_NOUVEAUX`) ne sont acceptées que dans les motifs **sans ambiguïté** — **pronom sujet** (`, plaisanta-t-il`), **nom propre** (`, commenta Geemader`) et **inversion**. **Jamais avec un article** : mesuré, un verbe ajouté y ferait entrer des **compléments** — « Le général, … , **hésita un instant** ; » et « Il **répartit la somme** … » — et **ces deux cas sont gelés par un test**. Cinq verbes ont même été **écartés après mesure** (« reconnut », « hésita », « repartit » : transitifs, rencontrés dans des questions de narration « , reconnut-il cette figure… ou fut-il seulement frappé ? » ; puis « jeta », « prévint », repérés à la seconde passe). **Résultat** : **336 phrases** de plus dont la version parlée est réparée (sur 129 418 examinées), **0 phrase vidée**, **aucune fausse incise « verbe + article »** (le diagnostic répond « aucun »), et les bancs d'incise passent de 108 à **112 contrôles / 0 échec**. Sauvegarde : `modules/incises.py.bak_avant_verbes_20261208`.
  🧪 **AUDIT DE LA PROPOSITION « FAIRE TOURNER PLUSIEURS LLM » (demandée par Laurent le 08/12/2026, proposition reçue de ChatGPT).** Verdict, chiffres en main : **l'idée de fond est juste, la mécanique ne tient pas sur NOS mesures.** (1) **« Un meilleur greffier, pas un meilleur écrivain »** : confirmé par le tableau du 24/09 — Gemini `3.7-flash` **23/23** sur le passage piège (deux tours), DeepSeek **21-22/23** avec **toujours la même faute** (#7, l'incise prononcée), le local `qwen3:8b` **2/23 (9 %)** avec **13 fusions** de personnages. (2) **« En local, multiplier les appels ne coûte rien »** : faux ici, puisque **le moteur local est justement celui qui est inutilisable** ; et sur le seul moteur qui marche, le prix mesuré (Terrienne, 8 610 phrases, **0,135 $ aujourd'hui** en entrée) devient **1,49 $** pour « 10 phrases à décider par appel », **3,72 $** pour « 30 de contexte + 1 », **14,89 $** pour « 150 de contexte + 1 » — soit **×11 à ×110**. (3) **Le jury de 3 modèles** : il repose sur l'idée que le désaccord veut dire quelque chose, or nous avons mesuré le **bruit** le 25/09 — **le même prompt rejoué** sur le même chapitre donne **130** puis **165** désaccords (±35). Un vote « 2 contre 1 » sur un signal qui bouge de 27 % tout seul arbitrerait au hasard. (4) **Les protocoles A→F** : bonne méthode, mais **on ne peut pas les NOTER** — `speaker_attribution` ne garde que `speaker` (ni confiance, ni trace de correction), le champ `douteux` renvoyé par l'IA est **jeté** (`main.py` ne le stocke nulle part), et **aucune route ne permet de corriger le locuteur d'une phrase**. **La vérité terrain est le préalable, pas les protocoles.** (5) **Le test F (identifiants imposés au lieu de noms libres)** est la **seule idée neuve à garder** : elle tuerait la famille « variantes de nom » mesurée le 14/09 (« Al » pour « Al Templeton ») — mais notre fiche est **dynamique** (61 personnages dans *Terrienne*, 175 dans Monte-Cristo) et le modèle doit pouvoir en **créer**, donc il faut la liste **plus** une case « personnage inconnu ». (6) **Le fine-tuning (LoRA, CamemBERT)** : impossible pour l'instant, **zéro exemple étiqueté conservé**.



- [ ] **🎧 LA CONTINUITÉ ENTRE LES PHRASES — le CONTEXTE GLISSANT est EN SERVICE depuis le 26/10/2026 ; reste l'écoute d'un chapitre entier.** **VERDICTS DE LAURENT (lot du 26/10/2026, `test_voix\ecoute_continuite_20261026_0029\index_ecoute.txt`)** : **A** (aujourd'hui) — « *sur la 3ᵉ phrase, le ton change légèrement, ne reprend pas le fil des phrases précédentes* », A2 tombant bien « *sûrement le hasard du tirage* » → **le défaut est bien un tirage indépendant par phrase** ; **B** (un bloc) — « *très fluide, mais on va avoir le même problème […] bloc par bloc* » → il reste une couture **entre** blocs ; **C** (A comme référence audio) — « *un petit clic entre phrase 1 et 2* » → écartée (et dominée par F) ; **D** (graine figée + 0,6) — « *voix beaucoup plus chantante, c'est propre* » → un **coloris**, pas un correctif (0,6 = 3/20 comme 0,9 chez NIMM Voix) ; **E** (le bloc découpé) — « *très fluide, rien à signaler* » → **la coupe aux silences ne s'entend pas** (curseur sauvable) ; **F** (contexte de Kyutai) — « *très bien, fluide, rien à signaler* » → **retenu**. **MESURE DE SÛRETÉ (26/10, 25 phrases réelles du chapitre 20 de 22/11/63, `test_voix\_mesurer_coupe_contexte_qwen.py`, Whisper à l'appui)** : l'estimation « au prorata des caractères » faisait commencer **4 phrases sur 24** par la fin du contexte (le moteur pose 0,3 à 0,4 s de silence **au début** de sa prise, pris pour la frontière) ; la règle corrigée — **fin du silence initial + temps de parole du contexte**, silence franc ≥ **0,25 s**, coupe **60 ms avant sa fin** — donne **0 résidu sur 22**, **3 replis sûrs** (phrase refaite sans contexte) et **aucun mot perdu** (les 7 « non reconnus » étaient des graphies de Whisper : « cacheté » pour « cachetée »…). **CE QUI EST EN SERVICE** : le service lit « contexte + phrase » et ne livre que la phrase (étiquettes `contexte` / `repli_contexte`) ; `main.py` transmet `request.context` à Qwen (une ligne) ; `modules/tts.py` l'accepte et le fait **entrer dans la clé du cache** (clé supplémentaire de `tts_cache`, **vide** pour les autres moteurs — **aucun cache vidé**) ; **la page ne change pas** (elle envoyait déjà les 3 derniers mots, même voix, même paragraphe) ; `NIMM_QWEN_CONTEXTE=0` **remet le comportement d'avant** sans toucher au code. Vérifié **à froid** : `test_voix\test_garde_fou_derive_qwentts.py` (sections 8 à 10 : coupe, repli, interrupteur) et le chemin complet page → `tts.py` → service contre un faux service (3,80 s sans contexte → 2,26 s avec, cache ouvert, clé différente si le contexte change). Copies datées : `modules\tts.py.bak_avant_contexte_qwen_20261026`, `main.py.bak_avant_contexte_qwen_20261026`, `modules\tts_cache.py.bak_avant_contexte_qwen_20261026`, `qwentts_service\servir_qwentts_cpp.py.bak_avant_contexte_20261026`. **CE QUI RESTE** : que Laurent **lise un chapitre entier au casque** — **en ayant d'abord FERMÉ et RELANCÉ la fenêtre du moteur** (le service allumé le 26/10 au soir est antérieur au contexte : il l'ignorerait en silence). Les ruptures devraient disparaître **à l'intérieur d'un paragraphe** (celles qui restent sont aux sauts de paragraphe, où une pause est attendue) ; si une phrase commence ou finit mal, le premier réflexe est de regarder ses étiquettes (`contexte`, `repli_contexte`) dans la fenêtre du moteur. **Piste suivante si besoin** : B + paragraphe (un bloc = un paragraphe, avec F par-dessus), qui supprime jusqu'à la couture du bloc. Le détail du chantier initial reste ci-dessous. Son signalement, mot pour mot : « *quand j'écoute des livres, je sens quelques ruptures entre les phrases. Parfois ça s'enchaîne bien, mais parfois on dirait un lecteur qui passe d'une phrase à l'autre sans continuité, comme si la phrase était lue avec une intention différente.* » Sa proposition : redonner au moteur la phrase qu'il vient de dire. **CE QUE LA LECTURE DU CODE A ÉTABLI (à garder, c'est la réponse aux questions)** : (1) **Qwen n'est pas bridé à ~100 caractères** — le moteur monte à **2 048 images = 163,8 s**, notre service à **540 images = 43,2 s** (garde-fou anti-dérive du 01/10), son `TEXTE_MAX` est à **5 000 caractères**, et c'est le **LECTEUR** qui découpe à **450 caractères** (~30 s, `SPLIT_SEGMENT_CHARS`, un choix pour la surbrillance et les délais) ; le « ~100 caractères » souvenu est le **CONTEXTE de Kyutai** (`CONTEXTE_CARACTERES_MAX` = 90), et Pocket saute au-delà de **~350** ; (2) **DANS UN APPEL, Qwen s'entend** : il est autorégressif, chaque image est produite en regardant le texte **et** tout ce qu'il vient de dire — la continuité y est **native et gratuite** ; (3) **ENTRE DEUX APPELS, non** : la **seule** entrée audio du moteur est la **référence de clonage** (vérifié dans le binding : `ref_audio_24k` / `ref_spk_emb` + `ref_codes` + `ref_text`, aucune entrée « continuation »). On peut donc lui donner la phrase A **comme référence** (mode ICL), ce qui est le seul vrai « il s'écoute », **sans le piège du contexte glissant de Kyutai** (couper/reproduire du contexte) puisque l'audio de la référence **n'est pas** réémis. **LES OUTILS LIVRÉS (rien de la production n'est modifié)** : `test_voix\ECOUTER_LA_CONTINUITE_QWEN.bat` (double-clic) + `test_voix\_banc_qwen_continuite.py` — les **trois mêmes phrases réelles et consécutives** de *22/11/63* (celles du banc de débit), la même voix, **six variantes** : **A** trois requêtes séparées (2 prises, = aujourd'hui), **B** les trois phrases en **une seule requête** (2 prises), **C** la phrase A **sert de référence** à B puis B à C, **D** **graine figée + température 0,6**, **E** l'audio de B **découpé** en trois aux silences (test de la surbrillance), **F** le **recouvrement texte de Kyutai** (fin de la phrase + phrase, **une** requête, puis coupe au silence le plus proche de la position attendue). Le banc mesure, par prise, la durée, le temps de calcul et le **× temps réel**, le **coût de l'empreinte** de la référence, et — pour C — un **indice de recopie du début de A** (corrélation des enveloppes + surplus de durée), puisque le moteur a déjà été vu **recopier le début d'une référence**. **CE QUE LE SERVICE SAIT FAIRE EN PLUS (facultatif, jamais envoyé par le lecteur)** : champs `graine`, `temperature`, `reference_audio` + `reference_texte` + `garder_timbre` ; `/sante` publie `graine` pour que le banc **refuse** un service plus ancien (il ignorerait ces champs **en silence**). Vérifié **à froid** par `test_voix\test_garde_fou_derive_qwentts.py` (sections 5 à 7, dont le **vrai serveur HTTP** avec un moteur factice) et `test_voix\test_coupe_continuite.py` (la coupe tombe **toujours dans un silence**) ; le parcours complet du banc a été joué **contre un faux service**, sur un port libre, sans toucher au moteur. **CE QUI EST DÉJÀ MESURÉ AILLEURS** : la **température 0,6** a été éprouvée par NIMM Voix sur les phrases **vides** — **0,9 → 3/20**, **0,6 → 3/20**, **0,3 → 8/20** (ça aggrave) : la variante D n'est donc **pas une piste neuve**, c'est un **contrôle** du tirage aléatoire. **CE QUI RESTE** : (a) **Laurent écoute le lot** et dit ce qui gagne ; (b) si **B** gagne (le plus probable), le chantier est « **synthèse par groupe de phrases** » et le point dur devient **la surbrillance** — trois options : frontières trouvées dans les silences par le service (le plus juste), prorata des caractères (le curseur dérive de ~1 s), ou unité = paragraphe (on perd le suivi à la phrase) ; dans un groupe, la pause de **300 ms** entre phrases tomberait (c'est le modèle qui respire) et resterait **entre** groupes ; (c) si **C** gagne, on garde une phrase par requête (surbrillance intacte) au prix du **ré-encodage** ; (d) **redémarrer le moteur** avant de lancer le banc : le service en marche le 25/10 au matin est **antérieur** à ces champs. *À part, sans rapport avec ce chantier* : `test_voix\test_corrections_voix_appliquees.py` **échoue** depuis avant cette session (les textes de `Homme002` et de `Theodore` ne sont plus ceux qu'il attend) — à reprendre un autre jour.

- [ ] **🔇 LA VOIX « HOLLANDE » SOUFFLE — mesuré et APPLIQUÉ le 24/10/2026 (version A), reste le contrôle à l'oreille du clone.** Son signalement : « un souffle vraiment important sur la voix Hollande », arrivée au catalogue le jour même avec Chirac, Macron, Sarko et Valéry. **La cause est dans la RÉFÉRENCE, pas dans le moteur** : à la mesure de l'atelier (`mesurer_spectre_voix.py`, la même échelle que le contrôle d'import du 24/10), la marge voix/fond de Hollande est de **25,5 dB** avec un fond à **−48,9 dBFS**, contre **30,0** pour Valéry (débruillé le 24/10), **31,2** pour Macron, **32,3** pour Sarko, et **38,2** pour Verges (voix propre, donnée pour l'échelle) — **sous 25 dB, le souffle s'entend**. ⚠️ **Chirac est encore plus bas, à 19,7 dB** : il mérite la même écoute au casque, même si Laurent n'a rien signalé de ce côté. **ESSAI D'ÉCOUTE (dossier conservé)** : `_essais\_souffle_hollande_20261024\`, lanceur **`ECOUTER_LE_SOUFFLE_HOLLANDE.bat`** — **A** = DeepFilterNet seul (marge **59,6 dB**), **B** = DeepFilterNet + égalisation médiane (marge **64,8 dB**, la recette de Valéry) ; chaque `voix_nette_AB.wav` fait entendre **l'avant, 0,7 s de silence, puis l'après**. **OUTILS** : ceux de NIMM Voix (`nettoyer_voix.py`, `modeles\deepfilter\deep-filter.exe`, `sorties\recadrage_spectre_20261017\profil_cible.json`) — **Demucs inutile** ici (voix seule, `--sans-demucs`) ; et un **outil neuf côté lecteur**, `test_voix\_mesurer_souffle.py` (**lecture seule**, référencé dans `test_voix\LIRE_MOI.md`), qui donne la marge voix/fond, la **part d'aigus du fond** (un souffle est un fond d'aigus) et la **part de graves** (un ronflement) : il dit **avant de nettoyer** si le défaut est dans la référence ou seulement dans le clone. **VERDICT DE LAURENT : LA VERSION A** (« le timbre que tu as validé ce matin reste intact »), **appliquée le 24/10/2026** (détail à la ligne suivante). Si jamais le souffle s'entend **encore** après nettoyage, le problème est alors dans le **clone** et non dans la référence → lire la phrase en **mode diagnostic** (`LANCER_LE_LECTEUR_EN_DIAGNOSTIC.bat`) pour voir **à quelle étape** il apparaît. *Garde-fou rappelé le 19/10 et toujours valable : ne pas débruiter en aveugle — un débruiteur trop fort éteint la voix et donne un timbre métallique ; on écoute A/B avant d'étendre.*
  **🔎 POURQUOI NIMM VOIX NE L'A PAS DÉBRUITÉE — vérifié le 24/10 dans ses propres rapports** (`G:\NIMM Voix\sorties\presidents_20261024\travail\diagnostic_sources.txt`). Ce n'est **ni un manque d'outil ni un défaut de savoir-faire** : le binaire, le profil cible et la recette sont les siens, et c'est **son** `nettoyer_voix.py` qui a produit les versions A et B d'aujourd'hui. Son diagnostic du matin a mesuré **deux** marges voix/fond et a tranché sur la **plus indulgente** : la **nouvelle** (« marge ratio » = 90ᵉ centile des tranches de 20 ms moins le 10ᵉ) donne **32,9 dB** à Hollande, donc **au-dessus du seuil de 30 dB** → « débruitage INUTILE » ; l'**ancienne** (`mesurer_spectre_voix.py`) donnait **25,8 dB**, sous le seuil, et c'est elle qui qualifie « soufflante » depuis septembre. Ce seuil de 30 dB sur le ratio est un **garde-fou ajouté après Sandor (19/10)**, pour ne plus éclaircir une voix qui n'en avait pas besoin : il a fait son travail, mais **il ne voit pas un souffle modéré sur une voix faible**. Facteur aggravant, mesuré : Hollande est la **voix la plus faible du lot** (−30,8 dBFS de parole médiane, contre −22,5 pour Chirac), et les cinq ont été remontées au même niveau final (−20,3 dBFS RMS) → **le fond est monté avec elle**. **Chirac est dans le même cas** (ratio 33,6 / MES 22,9) : il a passé le seuil pour la même raison. *Leçon à garder : la métrique de décision doit être celle de la famille de défaut qu'on cherche — un ratio 90/10 décrit la dynamique de la parole, pas la propreté du fond ; pour un souffle, c'est la marge « MES » (niveau du fond contre niveau de la voix) qu'il faut regarder.*
  ✅ **APPLIQUÉ LE 24/10/2026, VERSION A (DeepFilterNet seul, sans égalisation)** — le choix de Laurent, pour garder le timbre qu'il avait validé le matin même. **Sauvegarde intacte** : `qwen_tts_service\voix\Hollande_reference.wav.bak_avant_souffle_20261024` (empreinte SHA-256 de l'ancien fichier vérifiée après coup). **Nouvelle référence** : 24 kHz mono PCM16, 12,42 s, marge voix/fond **72,9 dB** (fond à −94,3 dBFS), empreinte identique au WAV écouté par Laurent. **`VERSION_CACHE` 25 → 26** (et le commentaire manquant de la montée 24 → 25, du 03/10, remis au passage). **Contrôles passés** : `python -m py_compile modules/tts_cache.py`, `test_cache_audio.py`, `test_coherence_voix.py` → **TOUT EST OK**. Le moteur Qwen était **éteint** (port 8086 muet) : rien à redémarrer, l'empreinte se recalculera au premier appel. **CE QUI RESTE** : la **première écoute du clone** avec la nouvelle référence (deux prises) — c'est elle qui dira si le souffle a vraiment disparu à l'usage, et non seulement dans l'extrait ; si jamais il reste, c'est le **clone** qu'il faut regarder (mode diagnostic), plus la référence.

- [ ] **🎙️ NEUF VOIX À REPRENDRE — diagnostic fait le 19/10/2026, reprise confiée à NIMM Voix.** Laurent a signalé à l'écoute **Théodore, Édouard, Aubin, Maya, Achille, Berthe, Cécile, Joséphine et Maurice**. **Toutes sont des voix Qwen**, le moteur du lecteur (les livres ne portent que des `voice_id` Qwen). Le diagnostic est **prouvé par la mesure** : **cinq références ont un texte qui ne dit pas ce que dit leur audio** (Théodore : une phrase en trop au début ; Achille : « madame » manquant ; Cécile : la fin de l'audio absente du texte ; Aubin : « Morgi » coupé, et le clone recopie « de Morgi(l) » au début ; Maya : plusieurs écarts). C'est la cause première du babil et des premières syllabes mangées ; **l'égaliseur ne doit venir qu'après**. Le cas d'**Achille** (« madame » manquant) était **déjà connu depuis le 02/10/2026** (`ETAT_DU_JOUR` de la copie pour Claude) et n'a jamais été appliqué en production ; `Femme004` (« 4 mots de trop à la fin ») relève du même défaut. Les quatre autres sont des défauts de couleur, de niveau ou de souffle (Édouard et Maurice clairs, Berthe et Joséphine soufflantes, Joséphine à bords sales). **Mémo complet** : `test_voix/MEMO_VOIX_A_REFAIRE_19-10-2026_pour_NIMM_Voix.md` (symptômes, mesures, geste voix par voix, protocole de contrôle en deux prises). **Mise à jour du soir** : Laurent a corrigé les neuf textes ; **5 appliqués** en production (copies datées), **4 déjà justes**. **Aucun WAV touché** à ce moment-là. **Réparé et installé dans la nuit du 20/10** : **7 références** remplacées (Théodore recoupé à **6,50 s**, Édouard à **0,45 s** + matage **−6 dB** au-dessus de 3 kHz, Aubin recoupé à **8,30 s** ; Berthe, Joséphine et Maya passées à DeepFilterNet + égalisation ; Maurice à l'égalisation), sauvegarde `SAUVEGARDE_PRODUCTION_20261020_0702`. **Achille et Cécile** gardent leur audio (couper dans une phrase continue risquait de manger un mot), avec leur **texte corrigé**. **Contrôle machine** : les **18 clones** (p1 + p2) relus par Whisper — les 9 p1 démarrent sur le bon texte, les 9 p2 disent la phrase complète, **plus de babil**. *Reste* : l'écoute de Laurent dans `_essais/_reparation_9_voix_20261019/A_ECOUTER/` (bouton `ECOUTER_LA_REPARATION_DES_9_VOIX.cmd`), et éventuellement recouper la fin d'Achille/Cécile sur un extrait plus long.

- [ ] **🎚️ SIX VOIX DONT LA DURÉE ANNONCÉE NE COLLE PAS À LEUR FICHIER — relevé le 24/10/2026 par l'outil `test_voix/test_coherence_voix.py`.** Le `references.csv` annonce la durée de chaque extrait ; quand elle dépasse le WAV de **2 s ou plus**, c'est le signe que **le texte décrit un autre enregistrement** que celui du dossier. Les six : `homme_aigu_6877654` (**14,58 s annoncées contre 5,82 s** dans le fichier), `Sandor` (16,37 / 8,49), `Homme002` — Théodore (19,86 / 13,67), `MLS_4512_F` (20,20 / 14,50), `MLS_10620_F` (19,74 / 14,20), `cml12501` (9,89 / 7,57). **Deux d'entre elles sont exactement les contrôles rouges de `test_corrections_voix_appliquees.py`** — Théodore et Aubin : le texte de production n'est plus celui de la réparation du 20/10, et celui de Théodore commence au **milieu d'un mot** (« tait méconnaissable… »). *À trancher voix par voix, par Laurent ou NIMM Voix* : remettre le **texte** de la réparation, ou remettre l'**audio** qui correspond au texte. **Rien n'a été touché** : l'outil est en lecture seule, et ces six voix sont signalées « A LIRE », pas « en échec » — la durée du CSV vient de la transcription, *avant* rognage des bords, donc un petit écart est normal.

- [ ] **🧹 FILTRES ANTI-BRUIT SUR LES EXTRAITS DE CLONAGE — idée de Laurent (19/10/2026).** « On devrait appliquer les filtres anti-bruit sur les extraits qui servent au clonage. » **Oui, et c'est le bon endroit** : dans le lecteur, la voix **est** l'extrait de référence ; le moteur le recopie à chaque phrase. Nettoyer le clone après coup, c'est nettoyer la conséquence. **Chaîne proposée** (outils de NIMM Voix) : mesurer d'abord (`mesurer_timbre_voix.py`, `mesurer_bords_extrait.py`, `mesurer_attaques_lot.py`, `mesurer_spectre_voix.py`), puis **DeepFilterNet** pour le souffle/fond, **Demucs seulement si musique/effets** (`--sans-demucs` sur une voix seule), **décruchage** si la source sature (Maya — DeepFilterNet ne répare pas la saturation), passe-haut ≈ 80 Hz, **égalisation médiane** bornée ±6 dB, puis **niveau −23 dBFS, pics 0,97, 100 ms aux bords, 24 kHz mono**. **Garde-fou** : **ne pas filtrer les 206 voix en aveugle** (un débruiteur trop fort éteint la voix) — commencer par les **neuf**, A/B, **deux prises**, Whisper, puis étendre **famille par famille**. *Voir* `test_voix/MEMO_SUITE_VOIX_19-10-2026_pour_NIMM_ePub.md` § 4.

- [ ] **🔊 LES SOUFFLES : le PROCESSEUR en produit, la CARTE non — verdict de l'oreille de Laurent (03/10/2026).** Son signalement, mot pour mot : « *parfois je me retrouve avec des parasites dans la voix comme un bruit de fond, un souffle, juste sur une phrase […] quand c'était sur CPU, c'était très lent, mais c'était très propre.* » **Banc** `test_voix\_banc_gpu_souffles.py` (lanceur `TESTER_LES_SOUFFLES_DE_LA_CARTE.bat` ; il **refuse de partir si le moteur tourne**, sinon un repli silencieux sur le processeur fausserait le test) : 4 passages continus **à l'aveugle** — même voix (`1770_1028_000036-0002`), les mêmes **3 phrases réelles** de 22/11/63, 2 tirages — avec **A** carte Q4_K_M précision **OFF** (la config en service), **B** carte Q4 précision **ON** (`clamp_fp16`, le levier direct, jamais passé par notre service), **C** le **processeur**, **D** la carte en **Q8_0**. **VERDICT : UN SEUL passage porte un souffle — `opdg1mxtsigcp3t4`, qui est le C, le PROCESSEUR.** Les **trois** passages de la carte (dont celui d'aujourd'hui) sont **nickels**. → **La carte n'est PAS en cause : la configuration en service est propre, il n'y a rien à changer.** Les leviers `clamp_fp16` et Q8_0 restent des options, **non nécessaires**. ⚠️ **Deux mesures tentées, et qui NE TRANCHENT PAS** : les « aigus » (A **0,096** ≈ C **0,097** ; D **0,159**) et le **plancher de bruit** (A **−34,3** / B **−33,6** / **C −33,1** / D **−37,1** dBFS) — la direction va dans le sens de son oreille pour C, mais **1,2 dB d'écart ne suffisent pas à détecter un souffle**. **CE QUI RESTE** : (1) le souffle entendu **en LISANT** n'a **pas** été reproduit ici, or il lit avec la **carte** → il faut le traquer **dans la chaîne du lecteur** (la phrase vient du livre, et le lecteur applique **hauteur et vitesse par personnage** : `modules\audio_rate.py`, `audio_gain.py`, `audio_trim.py`, le cache, le transport) → **il faut un exemple concret de Laurent** (livre + phrase + voix) pour le refaire à l'identique ; (2) à savoir : le **repli processeur** du service (`repli: true` dans `/sante`) n'est donc **pas équivalent en qualité** — s'il tombe dessus, il aura des souffles.
  **🔬 OUTIL DE DIAGNOSTIC LIVRÉ ET TESTÉ (03/10/2026, demande de Laurent).** `modules\diagnostic.py` (fichier neuf) + un **crochet gardé par `NIMM_DIAGNOSTIC=1`** dans `modules\tts.py` (fonction `synthesize_qwen`) + le lanceur **`test_voix\LANCER_LE_LECTEUR_EN_DIAGNOSTIC.bat`**. En mode diagnostic : **(1)** le **cache est ignoré** (ni lu ni écrit) → chaque phrase est **vraiment fabriquée** au moment où on l'écoute ; **(2)** chaque phrase laisse une **trace** dans `test_voix\sortie_diagnostic_phrase\` : le **texte avant et après le nettoyage**, la voix, la vitesse, la hauteur, et l'audio **aux 6 étapes du traitement** (`01_brut_moteur`, `02_rognage_queue`, `03_vitesse`, `04_hauteur`, `05_normalisation`, `06_fondu_entree`) avec **`pic`, `niveau` et plancher de bruit mesurés**, plus un `journal.txt` global. **Vérifié pour de vrai**, moteur sur la carte : 3 phrases (une normale, une à +20 % / +50 Hz, une courte « Oui. ») → les **3 traces sont écrites**, et **aucune étape ne fait bondir le plancher de bruit** (la normalisation suit le signal : **−2,0 dB** sur la phrase forte, **+2,9 dB** sur la courte). **CE QUI RESTE** : que Laurent lise **en mode diagnostic** et dise **quelle phrase** porte le souffle → on écoute alors **les 6 étapes de CETTE phrase**, dans l'ordre, et on voit **à quelle étape** il apparaît. *Le mode est sans effet quand la variable n'est pas posée : le lecteur normal est inchangé.*
  **RÉSULTAT DES DEUX PHRASES SIGNALÉES PAR LAURENT (03/10/2026, 51 phrases tracées en mode diagnostic).** Ses mots : « *Ai-je compris qu'il m'avait touché au point de m'emporter le cuir chevelu…* » — « **qui part dans une voix aiguë** » ; et « *La vie prend des virages à 180 degrés…* » — « *sur le passage "virages à 180 degrés," il bafouille pas mal* ». **CE QUE LA TRACE A MONTRÉ** : les deux phrases sont bien dans les traces, **avec la MÊME voix** (`qwen:1770_1028_000036-0002`, vitesse +0 %, hauteur +0 Hz) → ce **n'est donc pas** le casting ni un décalage de hauteur. Et surtout : **la même phrase régénérée n'est pas la même** — « cuir chevelu » donne **7,28 s** au premier tirage (départ à **176 Hz**) et **5,68 s** au second (départ à **156 Hz**), soit **+28 % d'écart**. **LA HAUTEUR DE LA VOIX VAGABONDE** : mesurée sur les 51 phrases, la F0 médiane est de **140 Hz** mais elle va de **111 à 232 Hz** selon la phrase (par tiers : 115 à 176 Hz) — la phrase « cuir chevelu » démarre à **176 Hz**, ≈ **+4 demi-tons au-dessus de sa propre médiane** : c'est très probablement la « voix aiguë » entendue. **Le défaut est donc DANS L'AUDIO BRUT DU MOTEUR** (visible dès l'étape `01_brut_moteur`, avant rognage/vitesse/hauteur/normalisation) → **la chaîne de traitement du lecteur est INNOCENTE**. **CE QUI N'A PAS ÉTÉ TROUVÉ (dit franchement)** : la **bafouille** — ni le débit (18,3 car/s, **plus rapide** que la médiane de 15,5), ni la hauteur, ni la **répétition dans l'enveloppe** (0,32 pour la phrase signalée contre **0,34 pour un témoin**) ne la distinguent d'une phrase normale : **l'oreille la voit, mes chiffres non**. **🎯 LA BAFOUILLE EST EXPLIQUÉE : C'EST LE NOMBRE « 180 » ! (03/10/2026, l'oreille de Laurent).** Il a transcrit exactement ce qu'il entend : « *La vie prend des virage**s** à **pi huit-cent** degrés.* » (tirage 1) et « *…à **pi huit-cent eugré** degrés.* » (tirage 2) — **deux tirages, deux fois le même défaut** : ce n'est donc **pas** le hasard du moteur, c'est **le nombre que le moteur ne sait pas lire**. **VÉRIFIÉ** : (1) les traces du mode diagnostic montrent que le texte envoyé au moteur porte bien **`à 180 degrés`** (chiffres **inchangés** : `texte_avant` = `texte_apres`) ; (2) **aucun module du lecteur ne convertit les nombres en lettres** (recherche `num2words` / `en_lettres` / `to_words` : **rien**, ni dans `modules\`, ni dans `core\`, ni dans `main.py`) ; (3) l'essai comparatif est fabriqué : `test_voix\sortie_diagnostic_phrase\A_ECOUTER_CHIFFRES\` — **A1** « …à 180 degrés », **B1** « …à cent quatre-vingts degrés », **A2** « Le 24 février 1815… », **B2** « Le vingt-quatre février mil huit cent quinze… ». ⚠️ **PORTÉE GÉNÉRALE : tous les nombres de tous les livres sont mal lus** (un moteur TTS lit des lettres, pas des chiffres). **CORRECTIF À PROPOSER (niveau 3 : ça change la lecture)** — un module **`modules\nombres.py`** (nombres → lettres en français) appliqué **avant** d'envoyer au moteur, exactement comme `prononciation.py` le fait pour les mots ; cas à traiter et à faire valider **à l'oreille** : **années** (« 1815 » → « mil huit cent quinze »), **décimales**, **plages** (« 10-12 »), **ordinaux** (« XXe »), **titres à barres obliques** (« 22/11/63 ») et **grands nombres**.
  **🔢 MODULE DES NOMBRES LIVRÉ (03/10/2026, accord de Laurent : « on peut quand même faire le module, en lettres plutôt qu'en chiffres. Je suis partant pour ça »).** `modules\nombres.py` (fichier neuf) : `en_lettres(n)` + `ordinal(n)` + `pour_lecture(texte)`, appelé **dans `_clean_text`** (donc pour **TOUS** les moteurs), **après les abréviations** — même contrat que `prononciation.py` : le texte **affiché** ne bouge jamais. Il traite les **entiers jusqu'aux milliards** (orthographe française : « 71 » → « soixante et onze », « 80 » → « quatre-vingts », « 81 » → « quatre-vingt-un », « 200 » → « deux cents », « 80000 » → « quatre-vingt mille »), les **décimales**, les **pourcentages** et les **ordinaux**. Il **ne touche pas** (volontairement) aux chiffres collés par un **tiret ou une barre oblique** (« 10-12 », « 22/11/63 ») ni aux **nombres romains** (« XXe ») : deux lectures sont possibles, et une mauvaise graphie serait **pire** que le défaut. **Vérifié** par la batterie **`test_voix\test_nombres.py`** : **51 contrôles, TOUT EST OK du premier coup** ; et l'essai réel à travers `_clean_text` donne « à **cent quatre-vingts** degrés », « Le **vingt-quatre** février **mille huit cent quinze** », « **trente-quatre** ans, **deux** enfants et **cinquante pour cent** ». **PAS BESOIN de monter `VERSION_CACHE`** : la clé de cache porte le texte, donc les phrases contenant un nombre se régénèrent **toutes seules** (les autres restent servies par le cache). **RESTE** : l'**écoute de Laurent** sur une page réelle — deux cas restent à trancher **à l'oreille** : **« mille » ou « mil »** pour les années, et la lecture des **dates à barres obliques**.
  ⚠️ **CORRECTION DU SOIR (03/10/2026) — MON ESSAI DE COMPARAISON ÉTAIT FAUX.** Les 4 fichiers « phrase entière » (**A3/B3/A4/B4**) ont été fabriqués **par un script Python** dont le texte a **perdu ses accents** en traversant un pipe PowerShell : le lecteur a reçu « virages **?** 180 degr**?**s, et quand **?**a arrive » au lieu de « à … degrés, et quand ça arrive ». **Le « a arrive » que Laurent a entendu, c'était MON bug, pas le lecteur** — et son verdict (« aucune phrase entière n'est bonne ») **ne vaut que pour ces fichiers abîmés**. Vérifié sur les traces : **le lecteur manipule les accents correctement** (`à`, `é`, `ç`, `’` intacts — ses propres traces de lecture le montrent). **Comparaison refaite proprement** (phrases écrites dans un **fichier UTF-8**, `test_voix\_diag_phrases.txt`, lues telles quelles) → 4 fichiers `C1`→`C4` dont les traces portent bien « **à cent quatre-vingts degrés, et quand ça arrive** » ✅, avec une **hauteur stable** (117 à 144 Hz par tiers : **aucune montée dans les aigus**, contrairement à ce que le texte abîmé avait provoqué). **LEÇON À GARDER** : ne jamais faire passer du texte accentué par un **pipe PowerShell → Python** ; on l'écrit dans un fichier **UTF-8**, et le script le lit.
  **🎮 BASCULE EN Q8_0 FAITE — ET DÉCOUVERTE : LA CARTE ÉTAIT SATURÉE PAR UN JEU (03/10/2026).** Laurent a écouté le lot **K (Q8_0)** contre **B (Q4_K_M)** du 01/10 : « **toute la série K est meilleure que B**, sauf `K_cml1840_P2_t2` qui bégaye tout le long de la phrase ». **Ce fichier est exactement celui que la mesure avait signalé** (la **seule** dérive sur 20 du lot K) → **l'oreille et la mesure ont désigné le même fichier sur vingt.** Décision : `DEMARRER_QWENTTS_CPP_GPU.bat` passe `NIMM_QWENTTS_VARIANTE=Q8_0` (**copie datée** `DEMARRER_QWENTTS_CPP_GPU.bat.bak_avant_q8_20261003`) ; le **repli processeur garde Q4_K_M** (mode dégradé, on ne l'alourdit pas). Prix : **×5,1 à ×5,9** au lieu de ×7,6 à ×8,2, **+0,6 Go** de mémoire vidéo. **RETOUR ARRIÈRE** : remettre `Q4_K_M` sur la ligne VARIANTE.
  ⚠️ **MAIS les deux phrases d'essai après la bascule sortent à ×1,08 et ×1,54** — d'où la mesure des compteurs mémoire vidéo (`\GPU Process Memory(*)\Local Usage`) : **PathOfExile (un jeu, lancé à 19h41) = 3 537 Mo**, **notre moteur = 2 753 Mo**, dwm 243 Mo, firefox 96 Mo → **7 300 Mo sur 8 188 (89 %)**. La carte était **affamée** : c'est ce qui explique la lenteur, **PAS la variante**. **CONSÉQUENCE À VÉRIFIER** : la lecture de Laurent de ce soir (**20h54 → 21h10**, les 51 phrases tracées) s'est faite **avec le jeu allumé** → la hauteur qui vagabonde (**111 à 232 Hz**) et les défauts signalés sont **peut-être en partie** dus à cette famine. **À REFAIRE CARTE LIBRE avant toute conclusion** (le banc des souffles, lui, avait tourné à 15h59, carte libre : ses résultats tiennent). **LEÇON : vérifier la mémoire vidéo AVANT toute mesure de qualité** — c'est le même piège que le « garde-fou » du banc des souffles, en plus vicieux parce qu'il ne se voit pas. **MESURE DE CONTRÔLE, jeu fermé** (la carte retombe à **3 610 Mo sur 8 188**, soit 44 %) : le **Q8_0 sort à ×4,27 / ×5,04 / ×5,19 / ×5,31** — **les valeurs annoncées, retrouvées** ✅, avec **3 658 à 3 682 Mo** pour le moteur. Autrement dit : **la famine de mémoire vidéo divisait la vitesse par 5**.
  ❌ **PISTE ÉCARTÉE : baisser la température.** C'était mon idée de la soirée — et la **mesure la dément** (atelier NIMM Voix, 01/10/2026, `TEMPERATURE_QUANTIFICATION_20261001.txt`) : 0,9 → **3/20** dérives ; 0,6 → **3/20** ; **0,3 → 8/20**. **Baisser la température AGGRAVE.** (Extraits à écouter quand même : `test_voix\sortie_diagnostic_phrase\A_ECOUTER_EXTRAITS\`.)

- [ ] **📏 RÉFÉRENCES : « pourquoi seulement 7-8 secondes ? » — mesuré le 03/10/2026 (question de Laurent).** Sa question, mot pour mot : « *il y en a pas mal de 7 secondes. Je trouve que c'est un peu léger. J'ai des références plus longues normalement, je ne comprends pas pourquoi seulement 7 ou 8 secondes sont gardées. Je suis sûr que la qualité des voix vient de ça […] et il faut surtout ne pas couper un mot ni au début ni à la fin.* » **Ce qui est MESURÉ** (les 182 voix de `qwen_tts_service/voix/references.csv`, puis leurs sources audio) :
  - **durées** : **moins de 7 s : 22 voix | 7-9 s : 14 | 9-12 s : 84 | 12-16 s : 42 | 16 s et plus : 20** (min **3,31 s**, médiane **10,86 s**, max **21,16 s**) ;
  - **une SEULE famille est courte** : les **35 voix Kyutai** (`…_enhanced_reference.wav`, identifiants `10087_11650_000028-0002`), **6,48 à 8,88 s**. Tout le reste est à **10-21 s** : Kokoro **94** (9,24-18,07), `cmlXXXX` **25** (10,02-14,98), « Decoupage OK » (10-21), femme/homme historiques (10-21) ;
  - **la coupe ne mange presque rien** : les sources `Extraits de voix\Découpage OK\Banque CML-TTS\…_enhanced.wav` font **déjà 6,48 à 8,88 s** pour ces 35 voix → **29,7 s perdues au total, 0,8 s en moyenne** (le plus gros écart : `579_2548_000015-0001`, source 6,80 s → référence **3,31 s**) ;
  - **la raison, écrite noir sur blanc** : `outils\kyutai_tts\_dl_voix_fr.py` dit que le dépôt **`kyutai/tts-voices`** publie, par voix, **« la référence audio nettoyée (env. 10 s) »** — **un seul audio** (avec son empreinte `.safetensors` pré-calculée). **Ces 6,5-8,9 s SONT la référence officielle** : il n'y a **pas plus long à garder** dans ce dépôt ;
  - ⚠️ **MAIS un défaut RÉEL, et c'est celui que Laurent dénonce** : **30 références sur 35** ont **moins de 50 ms de silence** à un bout, et beaucoup **exactement 0 ms** → **le son commence ou finit sur la mesure 0 : la coupe est DANS LE MOT.** (Cohérent avec la mesure de NIMM Voix : « 13 extraits sans silence en tête et 5 sans silence en queue, TOUS dans la famille kyutai ».) **Prouvé.**
  - ✅ **Et la longueur EST atteignable dans la même famille** : le lot `cmlXXXX` du 30/09 tire du **même corpus CML-TTS** des références de **10 à 15 s**. Donc pour les 35, il faut **repartir des enregistrements COMPLETS du corpus**, pas de l'extrait `_enhanced` déjà coupé.
  - ⚠️ **NON DÉMONTRÉ** : que **la longueur** soit la cause de la qualité des voix. Le service passe l'audio **entier** à `extract_voice_ref` (lu dans `servir_qwentts_cpp.py`) mais un **plafond interne reste possible** — il est dans la **bibliothèque C++** (`qwentts_cpp/_binding.py` n'est qu'un pont ctypes, donc illisible). **Seul un test A/B à l'oreille tranchera** : même voix, même phrase, **référence de 7 s contre 14 s**. Faisable tout de suite avec `cml1840` (source 14,45 s) et `cml7423` (source 14,98 s).
  *À faire, dans cet ordre* : **(1)** le **test A/B longueur** (tranche la question) ; **(2)** **retélécharger les enregistrements complets** du corpus pour les 35 voix (téléchargement = **niveau 3**, demander avant) ; **(3)** **recouper proprement** — coupe **au milieu d'un silence**, marge 150 ms, fondus 20 ms (outils déjà écrits : `outils\qwentts_cpp\_reference_propre.py` + `_alignement_force.py`) ; **(4)** relire les textes **à l'oreille** (outil déjà en place, voir l'item du dessus).
  **RÉSULTAT DU TEST A/B (03/10/2026 — l'oreille de Laurent, 12 fichiers à l'aveugle, 3 tirages par référence).** **La référence LONGUE l'emporte d'ensemble : 4,00 contre 2,83 sur 5** — mais **tout l'écart vient d'UNE seule voix** : `Homme004` passe de **2,00** (notes **2, 2, 2**, remarquablement cohérentes) à **4,33**, tandis que sur `Femme001` c'est une **égalité parfaite (3,67 contre 3,67)**. → **L'effet est réel mais PAS général : deux voix ne suffisent pas**, il faut **confirmer sur deux ou trois autres voix** avant le gros chantier. *La monotonie, mesurée* (F0 par autocorrélation, fenêtres de 40 ms, percentiles 10-90) : la référence **longue** donne une hauteur **plus resserrée** — donc **plus monotone** — dans les **deux** voix (Femme001 **6,85 → 5,10** demi-tons ; Homme004 **10,01 → 9,13**) : c'est l'**inverse** de l'intuition « référence courte = monotone ». Et sur `Homme004`, les tirages **les moins bien notés sont ceux dont la hauteur VARIE LE PLUS** — la courte ne rend pas la voix monotone, elle la rend **instable**. Mesure grossière, à confirmer. *Détail qui compte* : le délai avant le premier son n'a **aucun effet** sur les notes (les 5 ont 800 ms de silence en tête, des 2 en ont 120 ms). Détail complet : `test_voix\sortie_test_AB_longueur\RESULTAT_TEST_AB.txt`.
  **LE LOT DES VOIX KYUTAI « BORDS PROPRES » — FABRIQUÉ (03/10/2026).** `test_voix\_preparer_lot_kyutai_recoupe.py` + le double-clic **`test_voix\CORRIGER_LES_TEXTES_KYUTAI.bat`** → nouveau lot `test_voix\lot_kyutai_bords_propres_20261003\` où **le silence de chaque bord est ramené à 150 ms** (marge quand il manque, rognage quand il y en a trop) + **fondu de 20 ms** sur le premier et le dernier son, **AUCUN MOT COUPÉ** et **LES TEXTES INCHANGÉS** — on ne touche qu'à du silence, ce qui permet à Laurent de **corriger les 35 textes à l'oreille sur le même lot** (option `--lot` ajoutée à l'outil d'écoute : ses corrections s'écrivent alors **dans le lot**, jamais dans la production). Mesure : **33 des 35** avaient un silence **manquant** à un bord (souvent **0 ms**) ; **5 seulement** ont une **attaque instantanée** (0,61 à 0,65) = le son est déjà fort à la première mesure, donc la coupe est **dans** le mot → **aucune marge ne répare ça**, il faudrait un enregistrement plus long. Les **5 suspectes** : `12977_10625_000037-0001`, `2465_1943_000152-0002`, `6318_7016_000027-0002`, `7591_6742_000149-0002`, `8128_7016_000047-0002`. **RIEN n'est appliqué aux voix de production** : le remplacement attend l'accord de Laurent + une **copie datée** (niveau 3).
  **RÉSULTAT DES CORRECTIONS À L'OREILLE (03/10/2026 — Laurent a noté les 35).** **31 textes confirmés tels quels, 4 CORRIGÉS** : la transcription automatique s'était donc trompée **4 fois sur 35** (≈ 11 %). Les quatre : `4724_3731_000031-0001` (« ces deux hommes-**là** » → « ces deux hommes-**ci** ») ; `4937_3731_000004-0001` (temps du verbe : « **allait** produire » → « **avait** produit ») ; `6318_7016_000027-0002` (« ajuste le mât » → « ajuste **l'esprit** » — **le seul douteux, à revérifier**, et c'est justement une des **5 suspectes**) ; et `7762_8734_000048-0002` — **LA TROUVAILLE** : « frottait à **trois-mats le Pharaon** » → « frottait à **trois-cent soixante quatorze mètres** », soit **exactement l'erreur de transcription qui avait fait déraper une voix** (identifiée le 29/09 : « le trois MALES pharaon »), **retrouvée à l'oreille**. Détail : `test_voix\lot_kyutai_bords_propres_20261003\RESULTAT_CORRECTIONS.txt`. *Défaut corrigé au passage dans l'outil d'écoute* : il ne connaissait qu'un suffixe, donc les 35 voix Kyutai s'affichaient avec un « `_enhanced` » collé au nom **et perdaient leur usage dans les livres** — réparé le 03/10 (les deux suffixes du service sont connus ; on revoit « Narrateur de *22/11/63* »). **Reste** : revérifier le `6318`, puis **appliquer** (les 4 textes + les 35 bords propres) — **copie datée d'abord**, niveau 3.
  **APPLIQUÉ EN PRODUCTION (03/10/2026, accord de Laurent : « Oui, applique tout »)** — outil neuf `test_voix\_appliquer_bords_et_textes.py` (**rapport seul** par défaut, `--ecrire` pour appliquer) : **35 références Kyutai remplacées** (les anciennes gardées dans `voix\_avants_bords_20261003\`, **35 fichiers**), **8 textes corrigés** dans `references.csv` (copie `references.csv.bak_avant_bords_et_textes_20261003`), **3 notes recollées** dans `_corrections_oreille.csv` (copie `..._bak_avant_recollage_20261003`), et **`VERSION_CACHE` 24 → 25** (copie `tts_cache.py.bak_avant_version_cache_20261003`). **Relecture de contrôle : textes 8/8, références 35/35** ; les 35 références Kyutai de production ont désormais **150 ms de silence en tête** (mesuré). *Deuxième piège corrigé le même jour* : la route `/recharger` du service re-scannait bien les voix **mais gardait les empreintes en mémoire** — remplacer la référence d'une voix **déjà utilisée** ne changeait donc **rien**, et en silence ; elle fait maintenant `_empreintes.clear()` et le dit (`empreintes_oubliees`). **À FAIRE PAR LAURENT** : rien de spécial — au **prochain démarrage** de NIMM ePub, le lecteur neuf lira `VERSION_CACHE = 25` et le moteur neuf relira les **8 textes** et **recalculera les empreintes des 35 références** : l'application est donc effective dès ce démarrage. *Correction du 03/10 au soir* : j'avais parlé de « deux lecteurs en double » — **le « second lecteur » était en fait NIMM, le chatbot de Laurent** (`G:\NIMM`, port **8080**), que `START.bat` ne tue jamais (il cible le port **8081** et exige un processus Python, précisément pour ne pas le tuer, ni tuer le relais Tailscale). Les **deux services Qwen**, eux, étaient un vrai doublon.

- [ ] **🎧 Le texte des voix se vérifie À L'OREILLE, pas par machine — l'outil est livré, l'écoute reste à faire (02/10/2026).** Le défaut entendu par Laurent — un **mot parasite au début des phrases** (« le tè ») sur certaines voix, **Femme004** en tête — vient du **texte de la référence de clonage qui ne colle pas à son audio** (mot incomplet au début ou à la fin, mot manquant). C'est **mesuré** le 02/10 côté NIMM Voix : la vieille référence de `Femme004` produit le « tè » (**12 tirages sur 15**) ; la **v3** (fenêtre coupée dans une pause + **texte écrit par Laurent**) **aucun** (0 sur 15). Et **Whisper se trompe** — décalage mesuré jusqu'à **10,4 s** contre l'alignement forcé, 46 mots « entendus » là où 42 sont placés. *Livré (02/10/2026)* : `test_voix/_corriger_references_a_l_oreille.py`, lanceur double-clic **`test_voix/CORRIGER_LES_TEXTES_DES_VOIX.bat`** — une page où l'on **écoute** chaque référence (onde + bouton « rejouer le début (2 s) », puisque le défaut est justement au début), où l'on **réécrit mot pour mot ce qu'on entend**, et où chaque correction est **enregistrée tout de suite** dans `_corrections_oreille.csv` (Ctrl+Entrée = enregistrer + voix suivante ; on reprend où on s'est arrêté). **182 voix**, **narrateurs des livres en tête**. **Aucun moteur à allumer**, rien à installer. *Reste* : (1) **l'écoute de Laurent** ; (2) **appliquer** ses corrections dans `qwen_tts_service/voix/references.csv` — **geste séparé**, sauvegarde datée d'abord, puis **redémarrer le moteur** et monter `VERSION_CACHE` ; (3) **remplacer la référence de production de `Femme004`** par la v3 (niveau 3, copie datée) — elle existe déjà dans l'atelier NIMM Voix (`outils/qwentts_cpp/voix/femme004_v3_20261002/`) ; (4) faire le tour des **182** et **répercuter les corrections chez NIMM Voix** (les mêmes voix y sont dupliquées dans `outils/qwentts_cpp/voix/*/references.csv` — un vrai risque de dérive entre les deux ateliers).

- [x] **🚀 Qwen sur la carte graphique — LIVRÉ le 01/10/2026** (décision de Laurent : « c'est propre, c'est rapide, on reste sur ce moteur et sur la carte graphique »). La mesure de NIMM Voix (carte `CUDA0`, ×6,5 à ×7,5) a été **portée chez nous** : `qwentts_service/servir_qwentts_cpp.py` sait tourner sur la carte (`NIMM_QWENTTS_MOTEUR=gpu`, `NIMM_QWENTTS_VARIANTE=Q4_K_M`), avec **repli automatique** sur le processeur (dit dans `/sante`), le garde-fou anti-dérive renforcé (plafond **540 images** + relance **coupée en deux**) et l'en-tête `X-NIMM-Etiquettes`. Roue GPU installée dans notre venv (`realtimetts-qwen-native[cuda12]`, ~1 Go, aucune compilation), lanceur neuf `qwentts_service/DEMARRER_QWENTTS_CPP_GPU.bat`, test à froid `test_voix/test_garde_fou_derive_qwentts.py` mis à jour (**il passe**). Vérifié **pour de vrai** : `CUDA0`, `appareil: carte graphique`, **183 voix**, ×3,9 sur une phrase courte, ~3,7 Go de VRAM. Sauvegarde : `servir_qwentts_cpp.py.bak_avant_option_gpu_20261001`. **Ce qui reste** : (1) ✅ **FAIT le 01/10** — `START.bat` allume désormais le bouton **carte** (la lecture quotidienne en profite ; `test_voix/test_start_moteur.py` mis à jour, **il passe**) ; (2) ✅ **écouté le 01/10** (« c'est propre, c'est rapide »). **Reste (petit)** : mesurer le débit sur un **chapitre entier** (on n'a qu'une phrase courte, ×3,9). Contexte : mémo de Claude.AI du 01/10 (dérive **0,39 %** sur 2 037 appels, garde-fou, « Qwen = seul moteur lourd sur la carte »).

- [ ] **🧰 Étendre le filet des `.bat` aux LANCEURS de moteurs** (01/10/2026). Le piège « parenthèse dans un `echo` d'un bloc » a coûté un vrai bug le 01/10 : `DEMARRER_QWENTTS_CPP_GPU.bat` sortait `. était inattendu.` et le moteur ne démarrait pas (Laurent n'a alors que les voix Kyutai). Or `test_voix/test_start_moteur.py` ne vérifie ce piège que sur `START.bat`. L'étendre — ou un petit contrôle commun — aux `.bat` de `qwentts_service/`, `pocket_tts_service/`… évite la rechute.
  *Un second filet, arrivé le même jour* : `test_voix/test_start_moteur.py` écrit un **vrai fichier d'état de la machine** (`data/moteur_voix.txt`) et le restaure dans un `finally` — mais un run **interrompu** laisse la mauvaise valeur (constaté le 01/10 : le fichier est passé de `aucun` à `kyutai`, et START.bat a allumé Kyutai). À durcir : copie datée **automatique** de ce fichier au début du test, et/ou le faire écrire dans un fichier **jetable** (variable détournée). → **FAIT le 24/10/2026** : fichier **jetable** (`NIMM_MOTEUR_VOIX_FICHIER`, posé par le test) et contrôle final qui vérifie que le vrai fichier est **intact** — voir l'item livré en fin de fichier.

- [ ] **🐈 KOKORO : les deux pistes pour lui donner du français et/ou du clonage — chantier ouvert le 30/09/2026.** Demande de Laurent, mot pour mot : « **Quand je vois Kokoro, qui fonctionne tellement bien, je sais que je pourrais lire mes livres là-dessus.** Avant d'écouter ce que tu as fait, il faudrait trouver un moyen de **turbo fine tuner Kokoro**. Louer un serveur puissant, mais je n'aurais jamais assez d'extraits pour plusieurs voix. Je fais tellement d'essais que **je ne sais même plus ce qui clone, ce qui est léger**. »
  *D'abord le tableau demandé* : **`MOTEURS_DE_VOIX.md`** (fichier neuf du 30/09/2026) — une ligne par moteur, avec **clone ?**, **français ?**, **léger ? (x le temps réel mesuré)** et **où ça en est**. C'est la réponse à « je ne sais plus » : Piper non, Kokoro non (sauf piste), Qwen oui (183 voix, mais ×1,04), Pocket oui (28 voix ; 24 couches écarté, 6 couches candidat à ×4,12), Kyutai oui (×2,3 sur carte), XTTS oui (×3,3 sur carte, écarté pour le babil), NeuTTS Air oui (×0,7, écarté).
  **PISTE 1 — cloner sur Kokoro SANS rien entraîner (à essayer en premier).** L'outil existe : **`remsky/kokoro-inno-clone-tuner`** — adaptateur de **9,6 M paramètres** (Kokoro en fait 82 M), licence **Apache-2.0** (l'encodeur de locuteur est en CC BY-SA 3.0), **mise à jour le 15/09/2026**, **585 084 téléchargements**, **intégré à Kokoro-FastAPI** depuis la v0.9.0. Principe : on lui donne **un extrait** (le même geste que pour Pocket et Qwen), il rend un **fichier de voix Kokoro** (`[510, 1, 256]`, sauvé en `.pt`) qui se comporte **comme n'importe laquelle des 54 voix Kokoro** : `pip install inno-kokoro`, puis `enroll(*read("extrait.wav"), tuner)`. *Qualité annoncée par l'auteur (pas encore mesurée chez nous)* : identité **0,32** sur une échelle où la vraie personne vaut **1,00**, la voix Kokoro la plus proche **0,15** et F5-TTS (qui clone presque parfaitement) **0,94** → **« environ un tiers de l'identité, deux fois plus proche que la voix Kokoro la plus proche »**. ⚠️ **Deux réserves** : entraîné **en anglais** (LibriTTS-R, VoxPopuli, Emilia) et **jamais mesuré sur du français**. *Pourquoi ça vaut l'essai* : Kokoro tourne **déjà** chez nous en ONNX sans carte graphique — si le clonage tient, on a **la stabilité de Kokoro + des voix proches des extraits de Laurent + la vitesse**, sans serveur à louer.
  **PISTE 2 — un Kokoro FRANÇAIS entraîné (plusieurs voix FR natives).** La recette est **publique et complète** : **`semidark/kikiri-tts`** (ex-`kokoro-deutsch`), guide d'entraînement, guide de dépannage, sous-module StyleTTS2 corrigé, pipeline documenté (données → poids → **étape 1** base multi-locuteurs → **étape 2** une voix → extraction du fichier de voix). *Précédents* : **allemand** (51 voix, ~51 h), hébreu, marathi, kannada, tamoul, kazakh… et **hexgrad a publié un fine-tune officiel en chinois** (`Kokoro-82M-v1.1-zh`). *Coûts réels, d'après le README officiel de Kokoro* : le modèle complet (8 langues, 54 voix) = **1 000 h de A100 80 Go ≈ 1 000 $** au tarif 2025 ; le fine-tune allemand = **51 h d'audio / 51 locuteurs** pour l'étape 1 puis **455 à 627 phrases par voix** pour l'étape 2 ; un GPU loué coûte aujourd'hui **0,3 à 2 $/h** → **un essai français sérieux se compte en dizaines d'euros**. *Données françaises libres* : **SIWIS** (11 h, CC-BY — **déjà** dans les données d'entraînement de Kokoro, et source de la voix Piper « Siwis » au catalogue), **MLS français** (~1 000 h, CC-BY), **Common Voice FR** (CC0), **VoxPopuli FR**, **M-AILABS**, **CML-TTS FR** (les 25 voix de NIMM Voix). **Réponse à la crainte de Laurent** : pour l'étape 1 (« plusieurs voix »), **on n'utilise PAS ses extraits** — les corpus publics apportent des dizaines de locuteurs français ; **ses extraits ne servent qu'à cloner** (piste 1, ou étape 2 d'une voix précise).
  **⭐ DÉCISION DE LAURENT (30/09/2026 au soir) — cette piste passe EN PRIORITÉ** : « **Il faut mettre en priorité (pas ce soir) tenter un clonage Kokoro.** » Il écarte aussi Kyutai comme solution faute de voix (« le souci est qu'on ne peut pas cloner […] trop peu de voix »), garde NeuTTS comme « plutôt moyen » dans son souvenir, et veut **Fish Audio essayé** (« effectivement jamais essayé »). *Ce qu'il reste à faire, concrètement, dans l'ordre* : (1) **Kokoro-clonage** — installer l'adaptateur `inno-kokoro` dans un **environnement à part** (jamais dans celui du lecteur), cloner 2 ou 3 extraits, faire lire les mêmes phrases **en français**, et livrer **UN SEUL fichier comparatif** + le verdict du contrôle automatique (Whisper) ; *réserve à dire d'avance* : l'adaptateur est entraîné en anglais et personne ne l'a mesuré sur du français — c'est un pari, pas une promesse ; (2) **Fish Audio S1-mini** (0,5 B, clonage dès 10-30 s, français, licence recherche/hobby) ; (3) l'entraînement d'un Kokoro français (piste 2 ci-dessous), si le clonage déçoit.
  **🚫 POURQUOI PAS KYUTAI, RÉPONSE DÉFINITIVE DU 30/09/2026 (dossier instruit le 17/09, revérifié ce soir)** : **Kyutai SAIT cloner** — une voix Kyutai n'est ni un modèle ni un audio, c'est un petit fichier `.safetensors` (256 Ko) contenant les **jetons audio d'un extrait de ~5 s**, encodés par le codec **Mimi** du moteur (clé `speaker_wavs`, forme `(1, 512, 125)`, vérifié sur les 35 empreintes de la banque). L'essai du **17/09 a réussi techniquement** (une voix libre importée a lu « Non. » en 0,56 s, 1 seul segment, et le moteur annonçait 42 voix au lieu de 41)… **puis a été DÉMENTI le soir même** : les **44 empreintes** fabriquées étaient **inaudibles** (« des gargouillis », verdict de Laurent). *La cause est prouvée par mesure* (`kyutai_service/_calibrer_encodage.py`) : les empreintes officielles viennent d'un **codec Mimi dédié aux voix** (`*_mimi_voice.safetensors`, **16 codebooks**) alors que le codec du modèle TTS en a **32** — encodé avec ce dernier, le latent sort à un écart-type de **0,070** au lieu de **0,66**, et sa **corrélation avec les empreintes officielles est de 0,01 à tous les niveaux d'entrée** (le codec normalise en interne). **Ce n'est donc ni le volume ni la normalisation : c'est le codec.** Et ce codec **n'est publié nulle part** — vérifié à nouveau le **30/09/2026** : `kyutai/tts-1.6b-en_fr` contient toujours ses **6 fichiers** (aucun `*_mimi_voice*`) et son dépôt n'a **pas bougé depuis le 11/09/2025** ; aucun dépôt `kyutai/mimi-voice` n'existe. *C'est exactement ce que l'atelier NIMM Voix répond à Laurent* (« Kyutai ne peut pas cloner ») : ses 35 voix françaises sont le **catalogue public CML-TTS**, pas ses extraits. **Conclusion** : avec Kyutai on lit très bien, mais **avec 35 voix publiques seulement** — insuffisant pour habiller un livre. La piste se rouvrirait si Kyutai publiait ce codec.


- [x] **🔁 Le pool du casting automatique passe de Kyutai à QWEN — ✅ FAIT le
  29/09/2026** (décision de Laurent : « il faut mettre Qwen à la place de Kyutai dans
  le pool »). *Le constat* (fait en branchant la voix de Maya) : le pool automatique
  mettait **Kyutai EN PREMIER** depuis le 17/09/2026 — justifié alors par « c'est le
  moteur que START.bat allume » — or depuis le 29/09 START.bat allume **qwentts.cpp**,
  Kyutai n'est plus démarré et ses 187 voix de 15 livres sont passées chez Qwen : un
  **nouveau casting aurait distribué 35 voix MUETTES**. *Ce qui a été fait* :
  `modules/voice_casting.py` — la première famille du pool est désormais
  **`_qwen_pool()`**, les **jumelles Qwen des voix Kyutai** (`JUMELLES_QWEN_KYUTAI` :
  `qwen:` + le même identifiant = même extrait, donc **même timbre**), et cela dans
  **les deux chemins** : le pool par paliers (`_pool_par_paliers`) **et** l'index du
  re-cast par critères (`_index_voix`) — les notes d'écoute de Laurent ont suivi
  (33 des 35 jumelles ont leur note ; les 2 autres trouvent celle de leur jumelle
  NeuTTS, `_jumelle_neutts` étant étendue aux préfixes `qwen:`). Edge et Kokoro
  restent dans le pool (leurs moteurs répondent) ; **aucune jumelle Qwen de Kokoro ni
  de Pocket n'y entre**. *Revenir à Kyutai* : remettre `_kyutai_pool()` à la place de
  `_qwen_pool()` (la fonction est conservée avec son historique) — copie datée
  `modules/voice_casting.py.bak_avant_pool_qwen_20260929`. *Vérifié* : le pool ne
  contient **plus une seule voix `kyutai:`** (18 Qwen + 4 Edge + 49 Kokoro en F,
  17 + 3 + 36 en M), les 6 personnages importants d'un casting d'essai reçoivent tous
  une voix `qwen:` du palier 3★, les petits rôles restent en Piper (Jessica/Pierre),
  et `test_voix/test_pool_casting.py` a suivi (**Qwen en tête, Kyutai interdit dans le
  pool**) — **TOUT EST OK**. *Reste ouvert et connu* : **Kokoro** est toujours dans le
  pool alors que le moteur n'est plus préchargé (il se charge à la demande, donc il
  lit) — voir l'item « Kokoro retiré des menus ».

- [x] **👂 Le modèle allégé Q4_K_M — ✅ ADOPTÉ le 29/09/2026** (suite de la question de
  Laurent : « Qwen, c'est optimisable ? »). **Son verdict, mot pour mot** : « les
  versions Q4_K_M sont les plus jolies à l'oreille. La prosodie et la clarté sont un
  demi-cran au-dessus. » *Le banc* (`test_voix/LANCER_BANC_ECOUTE_QWENTTS_Q4.bat`)
  avait posé les WAV côte à côte (**A = Q8_0**, **B = Q4_K_M**, deux voix et deux
  phrases réelles du livre 28, même phrase et mêmes réglages) ; la mesure disait la
  même chose que l'oreille : **+20 % de débit en moyenne** (+7 % à +46 % selon la
  phrase) pour des **durées d'audio équivalentes**. *La bascule* :
  `qwentts_service/servir_qwentts_cpp.py` charge désormais les **GGUF Q4_K_M**
  (629 + 255 Mo) — avec **repli AUTOMATIQUE** sur les Q8_0 s'ils disparaissent,
  `NIMM_QWENTTS_MODELES=q8` pour forcer les anciens, et la copie datée
  `servir_qwentts_cpp.py.bak_avant_bascule_q4_20260929`. *Vérifié* : moteur démarré
  **pour de vrai** — `/sante` annonce `qwentts.cpp (0.6B base Q4_K_M)`, **157 voix**,
  prêt en **1,2 s**, le talker passe de **774 à 487 Mo** en mémoire, et une phrase
  réelle sort en **×1,02** à chaud. *Rien d'autre n'a bougé* : le lecteur, le contrat
  (`/sante`, `/voix`, `/tts`) et les 157 voix sont intacts. *Ce qui ne change pas* :
  la **première phrase d'une voix** reste lente (**9,2 à 9,5 s**) — le vrai levier
  contre l'attente reste le **préchauffage des empreintes**, pas la vitesse.

- [x] **🔌 Débrancher Kokoro et Kyutai du démarrage — ✅ FAIT le 29/09/2026** (demande de Laurent, 29/09/2026 :
  « on ne garde que les moteurs dont j'ai besoin […] on les garde de côté, rebranchables
  si besoin »). **Fait le 29/09/2026 au matin** :
  1. **Kokoro n'est plus préchargé** au démarrage du lecteur (`main.py`, la ligne
     `ensure_kokoro_loaded()` est mise en commentaire ; `ensure_piper_loaded()` reste).
     **Aucun effet visible** : `synthesize_kokoro` charge le modèle lui-même à la première
     phrase Kokoro (`modules/tts.py`, « if not _kokoro_ready »). Gain : ~357 Mo de mémoire
     (310 Mo de modèle ONNX + 47 Mo de timbres) et quelques secondes de processeur à chaque
     lancement. Retour arrière : retirer le `#`, ou reprendre
     `main.py.bak_avant_debrancher_kokoro_20260929`.
  2. **Les voix Kyutai sont passées chez Qwen** (mêmes extraits, mêmes timbres, mêmes
     prénoms) : **187 personnages sur 15 livres**, **les 2 narrateurs** (livres 27 et 35 —
     champ `books.narrator_voice`) et **33 notes d'écoute** recopiées sur leur jumelle.
     Copies datées : `nimm_epub.db.bak_avant_bascule_qwen_20260929_1005` et
     `annotations_voix.json.bak_avant_bascule_qwen_20260929_1005` (seul retour arrière).
  3. **Kyutai n'est plus allumé non plus** (même jour, après l'écoute de Laurent : « ça
     rend bien ») : `data/moteur_voix.txt` porte **`aucun`** (copie datée
     `data/moteur_voix.txt.bak_avant_debrancher_kyutai_20260929`), donc START.bat ne
     démarre plus le moteur lourd. Son message d'écran a été réécrit — il annonçait encore
     « Seules les voix Edge, Kokoro, Piper et Pocket TTS seront disponibles ». Retour
     arrière : écrire `kyutai` dans ce fichier, ou passer par le bouton « Voix de
     personnages » du lecteur, qui le rallume et le réécrit.
  4. **Pocket TTS est SUSPENDU** (même jour, demande de Laurent : « il faut mettre en
     suspend Pocket, essais non concluants ») : START.bat ne l'allume plus et **ne supprime
     plus** son marqueur `arrete_volontaire.txt` — c'est ce marqueur qui empêche le veilleur
     du lecteur de le rallumer 15 s après le démarrage. Le marqueur est en place et le
     service a été arrêté. Sa **seule voix encore attribuée** (`pocket:Homme001` = **Deke
     Simmons**, livre 28, 338 phrases) a été basculée vers sa jumelle `qwen:Homme001`
     (**Marius** — mêmes extraits, donc même timbre) : copie datée
     `nimm_epub.db.bak_avant_bascule_qwen_20260929_1052`. Rebrancher Pocket :
     `pocket_tts_service\DEMARRER_POCKET_TTS.bat`, puis supprimer le marqueur.
     *Le filet `test_start_moteur.py` a été mis à jour le même jour* : trois de ses contrôles
     passaient « au vert » sur du code mort (l'ancien bloc Pocket laissé en commentaire), ce
     qui aurait fait mentir le filet.
  *Pourquoi dans cet ordre* : éteindre Kyutai **avant** de déplacer ses voix aurait rendu
  muets 15 livres — une voix assignée chez un moteur éteint répond **503** et le lecteur
  **arrête** la lecture (piège documenté du 17/09/2026 sur le livre 28). Rebrancher Kyutai
  reste possible à tout moment par le bouton « Voix de personnages » du lecteur : il le
  rallume **et** réécrit le fichier, donc START.bat le rallume ensuite.
  *Mesures de contrôle (29/09)* : plus **aucun** champ de la base ne porte une voix
  `kyutai:` (`_verifier_narrateurs_kyutai.py`) ; `qwen:` passe de 51 à **238 voix sur
  17 livres** ; piper, edge, kokoro et pocket **inchangés** ; `PRAGMA integrity_check` = ok.
  *Outils* : `_mesurer_voix_par_moteur.py` et `_verifier_narrateurs_kyutai.py` (racine,
  lecture seule) ; `_basculer_voix_kyutai_vers_qwen.py` étendu au narrateur et aux notes.

- [ ] **🧹 145 voix orphelines dans la base** (constat du 29/09/2026, en mesurant la bascule
  Qwen). Les livres **9, 26, 30, 31 et 32** ont des lignes dans `voices` mais **plus aucune
  ligne dans `books`** : 43, 87, 5, 5 et 5 voix, soit **145**. Le lecteur ne les voit nulle
  part (il part de la bibliothèque), elles ne gênent donc personne : c'est du **ménage, rien
  d'urgent**. À traiter le jour où l'on voudra : soit une suppression définitive
  (`DELETE FROM voices WHERE book_id IN (…)`, copie datée avant — et seulement après avoir
  vérifié qu'aucun livre n'est resté « caché » en base), soit un ménage automatique dans la
  route qui supprime un livre (à vérifier : nettoie-t-elle `voices` ? ce n'était pas le cas
  au 29/09). *Mesure* : `SELECT book_id, COUNT(1) FROM voices GROUP BY book_id` comparé aux
  `id` de `books`.

- [x] **🟠 FAIT le 29/09/2026 — `START.bat` : les moteurs ne démarrent pas quand on le lance depuis
  L'APPLICATION** (découvert le 29/09/2026, en activant le garde-fou de dérive). *Le fait* :
  en lançant `START.bat` depuis un contexte piloté par Python, **le lecteur redémarre bien,
  mais AUCUN moteur ne s'allume** — et **sans un mot d'erreur**. *La cause, mesurée* : la
  variable d'environnement **`NoDefaultCurrentDirectoryInExePath=1`** (posée par Python ≥ 3,11
  dans ses processus enfants) fait que `cmd /k DEMARRER_QWENTTS_CPP.bat` — un **nom court**,
  dans la ligne `start ... /D ... cmd /k ...` de `START.bat` — n'est **pas trouvé** : le `cmd`
  enfant ne cherche plus dans son dossier courant.
  *Ce n'est pas théorique* : c'est **exactement le cas du bouton « Redémarrer NIMM ePub » du
  lecteur** (`main.py`, `_lancer_start_bat_apres_reponse`), qui a déjà dû être corrigé le
  21/09/2026 pour `START.bat` **lui-même** (même variable, même panne) — mais la correction
  **n'a pas été descendue d'un cran**, sur les moteurs lancés *par* `START.bat`.
  *Conséquence pour Laurent* : après un redémarrage depuis le lecteur, il peut croire que
  « les voix ne marchent plus » alors que le moteur n'a jamais été allumé. Chez lui, le
  **double-clic** sur `START.bat` fonctionne (la variable n'existe pas dans l'Explorateur).
  *Correction, une fois validée* : écrire le **chemin complet** dans les deux lignes `start`
  (`cmd /k "%~dp0qwentts_service\DEMARRER_QWENTTS_CPP.bat"`, idem Kyutai), puis **adapter les
  filets** qui cherchent ces textes — `test_voix/test_start_moteur.py` (motifs à neutraliser
  de `fabriquer_copie_neutre`, contrôle « les deux moteurs à fenêtre »),
  `test_voix/test_reparer_moteurs.py` („le port 8082 reste testé") et le contrôle « aucun
  lancement de moteur ». Copie datée de `START.bat` obligatoire, et validation par un
  redémarrage **depuis le bouton du lecteur** : c'est le seul chemin qui reproduit la panne.
  *Preuve du diagnostic (29/09)* : `$env:NoDefaultCurrentDirectoryInExePath` valait `1` dans
  le shell qui a lancé `START.bat`, et le lancement **direct** de
  `qwentts_service\DEMARRER_QWENTTS_CPP.bat` (chemin complet) démarre le moteur en **1,5 s**.
  *Ce qui a été fait* : le **chemin complet** est écrit dans les deux lignes `start`
  (`cmd /k "%~dp0qwentts_service\DEMARRER_QWENTTS_CPP.bat"`, idem Kyutai), et les filets ont
  suivi — `test_voix/test_start_moteur.py` (les deux motifs à neutraliser, plus un **nouveau
  contrôle** « aucun lancement de moteur par NOM COURT » qui empêche la panne de revenir) ;
  `test_voix/test_reparer_moteurs.py` reste vert, `TOUT EST OK` sur la suite complète.
  **Test terrain du 29/09 à 12 h** : moteur arrêté, puis `START.bat` lancé **depuis un
  contexte Python** (la condition qui échouait) → le lecteur **et** le moteur Qwen3-TTS sont
  montés tous les deux, et Kyutai/Pocket sont restés éteints. C'est exactement ce que fait le
  bouton « Redémarrer NIMM ePub » : il est donc réparé lui aussi.

- [x] **🔇 Kokoro retiré des menus (94 doublons avec Qwen) — ✅ FAIT le 29/09/2026**
  (demande de Laurent : « il faudrait débrancher Kokoro, sinon je vais me retrouver avec des
  doublons. Les 94 voix Kokoro sont déjà clonées dans qwentts.cpp »). *Mesure* : les **94**
  voix Kokoro portent **exactement le même identifiant** que 94 des 157 voix Qwen
  (`kokoro:af_nicole` / `qwen:af_nicole` : même extrait, donc même timbre et même prénom) —
  les menus proposaient donc **94 prénoms en double** (Nicole, Bella, Kore, Jessica…).
  *Fait* : `main.py` (`/api/voices`) ne propose plus `KOKORO_VOICES` (copie datée
  `main.py.bak_avant_retirer_kokoro_des_menus_20260929`). **Reste proposé : 173 voix**
  (12 Edge, 4 Piper, 157 Qwen), vérifié par l'API. *Ce qui n'est PAS touché* : le **catalogue
  complet** (518 voix, Kokoro inclus), qui sert à **nommer** les personnages déjà castés en
  `kokoro:`, et le moteur Kokoro lui-même (chargement à la demande — il n'était déjà plus
  préchargé) : **les 164 voix `kokoro:` de 11 livres continuent donc de lire**.
  *La précaution qui évitait une perte* : les **94 notes d'écoute** de Laurent sont rangées
  sous `kokoro:` ; elles ont été **recopiées sur leurs jumelles Qwen** par un nouvel outil
  (`test_voix/_heriter_annotations_kokoro_vers_qwen.py`, copie datée
  `annotations_voix.json.bak_avant_heritage_qwen_20260929_1203`) — sans quoi il aurait vu les
  voix Qwen **sans ses étoiles ni ses critères**. Les clés `kokoro:` sont conservées.
  *Reste ouvert* : le **casting automatique** (`_index_voix`, `modules/voice_casting.py`)
  propose toujours Kokoro, et les voix assignées sont encore chez lui — à trancher si l'on
  veut un jour **tout** passer chez Qwen (les jumelles existent). Retour arrière :
  `+ KOKORO_VOICES` dans `main.py`.

- [ ] **⚡ Rendre « Écouter les voix » instantané : préchauffer les extraits** (idée de Laurent,
  29/09/2026 : « les voix mettent du temps à sortir, écouter les voix devient trop long […]
  faire un extrait pour chaque et les garder en dur sur le disque pour qu'elles soient
  instantanées »). *Le constat* : la fenêtre envoie **toujours la même phrase de référence**
  aux mêmes réglages (`rate '+0%'`, `pitch '+0Hz'`) — donc le **cache audio** (`data/tts_cache`)
  s'applique **déjà** et une voix déjà écoutée se rejoue instantanément. Ce qui manque, c'est
  la **première** écoute : Qwen prépare l'empreinte de la voix (~10 s, une fois par voix —
  `qwentts_service/LIRE_MOI.md`), donc essayer les 157 voix Qwen à la suite coûte **~26 min**
  d'attente. *Ce qu'on ferait* : un outil `test_voix/_prechauffer_ecoute_voix.py` (+ lanceur
  double-clic) qui appelle `POST /api/tts` pour **chaque voix du catalogue** avec la phrase de
  référence ; le résultat atterrit dans le cache et l'écoute devient instantanée.
  **La page change aussi** (voir la décision ci-dessous) : ce n'est donc pas seulement
  « remplir le cache ». L'outil, lui, ne fera rien d'autre : il dira ce qui manque et
  **ne regénérera pas** ce qui est déjà là.
  **LA PHRASE — décision finale de Laurent, 29/09/2026** : on **GARDE** la phrase de
  référence telle quelle, et on **AJOUTE un bouton « dire son nom »** sur chaque ligne de la
  fenêtre « Écouter les voix » (après examen des autres pistes : Laurent ne veut perdre ni la
  comparaison entre voix, ni le repère du prénom). La phrase de ce bouton est
  **« Bonjour, je suis [prénom]. »** — *vérifié le 29/09* : les **518** noms du catalogue sont
  de vrais prénoms (`_verifier_noms_voix.py`, racine, lecture seule), aucun identifiant
  technique ; quelques noms Kokoro sont des rôles (« Narrateur », « Enfant », « Mamie »,
  « Papi ») — la phrase reste correcte, à entendre. *Faisabilité vérifiée* : `.voice-row` est
  en `flex-wrap` avec des boutons de 30 × 30 (`.voice-play-btn`), donc un **second bouton
  tient sans casser la mise en page**, téléphone compris.
  **À construire proprement** : la phrase doit venir du **serveur** (une fonction unique,
  servie avec la voix) et non être recopiée dans la page **et** dans l'outil de préchauffage —
  sinon les deux textes divergent et le cache ne sert plus à rien (c'est tout l'intérêt du
  préchauffage). Le panneau « Changer la voix » (`_apercuVoixPhrase`) reste **inchangé** : il
  lit un extrait de la phrase du livre (120 caractères) avec les réglages du personnage, et
  c'est là qu'on entend la voix sur le texte réel.
  *Chiffres du 29/09* : ~330 voix écoutables (12 Edge, 94 Kokoro, 4 Piper,
  28 Pocket, 157 Qwen, 35 Kyutai). **Deux textes** par voix depuis la décision ci-dessus
  (référence **et** nom) : ~660 extraits, **~70 min** la première fois (~35 min si l'on ne
  préchauffe que le nom) — l'outil prendra donc une option pour choisir le texte à préparer.
  Taille : ~140-180 Mo (cache actuel : 17,6 Mo / 101 fichiers ; quota 2 Go, aucun risque
  d'éviction).
  *À relancer* si le cache est vidé depuis le lecteur, si `VERSION_CACHE` monte, ou si un
  catalogue s'agrandit. *Pourquoi PAS des extraits figés hors cache* (dossier dédié + route) :
  plus de code à maintenir, et des extraits **figés** qui ne suivraient plus les corrections du
  prétraitement (le fondu d'entrée et la respiration du 29/09, par exemple) — il leur faudrait
  leur propre version. *Ordre conseillé* : **après** l'extinction de Kyutai, sinon on génère
  35 extraits Kyutai pour rien.


- [x] **🚑 Les 53 morceaux qui étaient DANS une réplique en tiret — ✅ FAIT le
  23/09/2026 à 15 h** (note urgente de Claude, confirmée par la mesure).
  *La cause* : `_beat()` refuse un morceau qui contient `«`, mais une **réplique
  en tiret** n'en contient pas — elle a un verbe de parole et le morceau suivant
  commence par `«` (chez Dumas : la première réplique est entre `«`, les
  suivantes en tiret). Elle a donc été prise pour un beat et **remise au
  narrateur**. *Mesure* (`_essais/_mesurer_dans_la_replique.py`) : **134**
  morceaux sont dans une réplique en tiret (dont **79 préexistants** — Claude
  annonçait ~80 sur les 173), et **81 sont déjà au personnage**. Restent **53**
  à réparer : **14** par la migration du 23/09 et **39** par le **rattrapage des
  beats** du même jour (celui-ci a fait cette erreur parce qu'il ne testait que
  la tête du morceau). *Outil prêt* : `test_voix/_restaurer_hors_replique.py`
  (simulation : **53**, exemples tous justes — Caderousse, Karla, Dunk,
  Grongoire, « Le narrateur » de Shantaram) — il **restaure l'étiquette
  d'origine** de la copie `bak_avant_dialogue_20260922_1311`, ce n'est pas un
  nouveau casting : copie datée avant, contrôle après. *Règle à intégrer
  ensuite* (étape 4 de Claude) : `dans_la_replique(ligne, position)` — une ligne
  à tiret est une citation ouverte jusqu'à son `»` — et elle **remplace le
  garde-fou G1** de R8, sans son coût de prudence.
  *Fait le 23/09/2026 à 15 h* : **53 morceaux rendus à leur personnage** (copie
  datée `nimm_epub.db.bak_avant_restauration_repliques_20260923_1459`), et le
  contrôle des phrases hors casting sur trois états (22/09, avant restauration,
  actuel) montre que **la restauration n'a inventé aucune étiquette** (107 → 103
  pour le T2, 136 → 131 pour le T6, 306 → 303 pour Notre-Dame : ce sont des
  états **préexistants**, du casting, pas du découpage).

- [ ] **🎧 Les répliques en tiret attribuées au narrateur — 147 morceaux**
  (retour d'écoute de Laurent, 23/09/2026 : « – Ah bah ! » lu par le narrateur
  dans *Notre-Dame*, ch. 28). **Décision de Laurent le même jour : on ne touche
  à rien pour le moment** — ce livre a peut-être été casté par un modèle moins
  bon que Gemini (« un livre *DeepSeek* », dit-il), et son étiquetage d'origine
  est douteux par endroits : mieux vaut ne pas corriger au coup par coup tant
  qu'on ne sait pas si c'est un défaut isolé ou une **famille**. L'outil de
  correction ciblée est prêt pour le jour où on voudra
  (`test_voix/_corriger_locuteur.py` + `CORRIGER_UN_MORCEAU.bat`).
  *Mesure* (`_essais/_mesurer_repliques_tiret.py`) :
  **147** morceaux commencent par un tiret **et** appartiennent au narrateur, dont
  **71** courts et exclamatifs — mais l'essentiel des 147 sont des **digressions
  de l'auteur** (« – Ce qui prouve cette vérité neuve : … ») ou des tirets de
  continuation : **aucune règle simple ne tranche** (« tiret = réplique » est
  faux ici). *Diagnostic* (`_essais/_diagnostiquer_passage.py` : les trois états
  de la base donnent le **même** résultat) : le défaut vient de **l'étiquetage
  d'origine par l'IA**, pas de la migration ni du rattrapage. *En attendant une
  règle* : correction ciblée, morceau par morceau, avec
  `test_voix/_corriger_locuteur.py` (+ lanceur `CORRIGER_UN_MORCEAU.bat`,
  copie datée avant écriture). *Piste à creuser* : dans ce même passage, l'IA a
  donné à **Oudarde_Musnier** une tirade qui appartient à **Gervaise** — le nom
  de la personne **interpellée** dans la réplique (« que dites-vous donc là,
  damoiselle Oudarde Musnier ? ») trompe l'étiquetage. À mesurer comme famille.

- [ ] **🧩 Les 74 beats « impurs » + les 12 morceaux à 2ᵉ personne — suite du
  rattrapage** (23/09/2026). Le rattrapage du compteur est **fait** pour
  l'essentiel (**155** morceaux remis au narrateur — voir « ✅ Déjà livré »,
  23/09/2026). Restent deux familles, volontairement laissées de côté parce
  qu'un morceau y appartient peut-être encore au personnage :
  - **74 IMPURS** : le morceau porte la fin d'une réplique (« une seule, dit le
    Lucquois avec un soupir. », « — Fais venir trois taxis », ai-je dit… ») →
    règle **R3** (coupe en trois : la tête reste au personnage, l'incise part
    au narrateur ; si aucun point de coupe, on ne coupe pas) ;
  - **12 à 2ᵉ PERSONNE** : « Si elle avait commis un second crime, **je vous**
    dirais : » (docteur d'Avrigny, T5), « Vivant, mes meilleurs amis évitent ma
    maison… » (Morrel, T2), « Rappelle-toi ce que nous a dit si souvent notre
    bon père : » — des morceaux de **discours** : à relire un par un à l'oreille
    avant de décider.
  *Outil* : `test_voix/_rattraper_beats_derive.py --avec-impurs --avec-personne`
  (simulation par défaut, puis `--ecrire`). Les deux listes sont déjà écrites :
  `_essais/_rattrapage_simu5.txt`.
  *Réponse chiffrée à Claude, à transmettre* :
  `REPONSE_DE_CLINE_a_Claude_20260923.md`.

- [ ] **🧪 Les règles proposées par Claude (23/09/2026) : état des mesures**
  (une règle à la fois, chacune avec son chiffre **et** la lecture de ses cas).
  - **R1 — compteur par paragraphe** : ✅ **LIVRÉ le 23/09/2026** — compteur
    corrigé dans `_migrer_index_dialogue.py` (`--livre 18` passe de 68/7 à
    71/4, ce qui valide le correctif), et **155** morceaux rattrapés sur les
    livres déjà migrés. Restent les 74 impurs (R3) et 12 à 2ᵉ personne.
  - **R2 — terminaisons verbales strictes** : ⛔ **écarté, mesuré deux fois**.
    Avec sa liste **complétée** (il a reconnu l'oubli de `u`, `us`, `ut`, `s`,
    `ient`, `îmes`, `îtes`), R2 perdrait **23** beats sur les 166 détectés par
    verbe — et **21 des 23 sont des cas où le narrateur est JUSTE** (« Vivant,
    mes meilleurs amis évitent ma maison », « Guillaume Rym crut devoir
    intervenir. », « Heureusement la discrète damoiselle… ») : c'est de la
    **narration que l'IA avait donnée à un personnage**. Donc R2, même corrigé,
    **retire des corrections utiles**. *Son compromis, retenu* : R2 complet +
    une **liste noire COURTE** des vrais verbes non-parole (*exige*, *repris*).
    Chiffres : `_essais/_mesurer_demandes_claude.py`.
  - **R4 — 2e personne** : ✅ **retenu, `ton / ta / tes` sortis** (homographes du
    nom commun : « d'un **ton** sec » = 4 des 5 cas de Notre-Dame). Ce filtre est
    celui qui a sauvé les 12 morceaux de **discours** du rattrapage.
  - **R5 — mode par livre (+ score)** : ✅ **retenu**. Le score proposé
    (« entretien si narration < 20 % **et** deux locuteurs > 15 % ») classe
    parfaitement nos livres : **seul le livre 18 sort en « entretien »**. *À
    figer dans un test avec les 11 livres comme cas gelés* ; **réserve de
    Claude acceptée** : un **roman épistolaire** serait classé « entretien » à
    tort (le bouton corrige d'un clic). Chiffres :
    `_essais/_mesurer_score_mode_livre.py`.
  - **R6 — dans le doute, hériter** : ✅ **retenu** — c'est la **variante A** qui
    existe déjà dans l'outil de migration (option à brancher, pas une
    réécriture).
  - **R3 — beat impur (coupe en trois)** : à faire, **75 cas mesurés** (plus que
    l'estimation de Claude, qui venait du document et non d'une mesure), avec le
    garde-fou « si aucun point de coupe, ne pas couper ». **À lire en premier**
    (demande de Claude) : ceux qui contiennent un `»` sans commencer par une
    minuscule ni par `»` — c'est un **troisième motif** qu'il n'avait pas prévu,
    et il faut savoir où couper dans ces cas-là.
  - **R7 — citation refermée dans la phrase** : à mesurer (coupes annulées).
    **Ordre décidé : R7 AVANT R3** (argument de Claude, retenu) — R7 **annule**
    des coupes, donc il réduit ce que R3 a à traiter ; R3 en ajoute.
  - **R8 — ré-étiquetage STRUCTUREL des préexistants** : ⏸️ **mesurée deux fois,
    PAS EN BASE avant relecture**. L'idée de Claude : la liste de verbes fait
    deux métiers (couper un morceau mixte / ré-étiqueter un morceau
    **préexistant** suivi d'une citation) ; pour le second, le verbe est un
    critère **parasite** (« Le roi se leva. » suivi d'une citation est de la
    narration). *Première mesure* : 161 morceaux, dont beaucoup sont de la
    **vraie narration** (« Valentine poussa un gémissement. »). *Puis Claude a
    relu le surplus **ligne par ligne** et a trouvé qu'environ **un tiers est
    faux**, en deux familles : (1) des **textes LUS par un personnage**
    (testament, acte, lettre de mourant, signalement — propriété 5 du document) ;
    (2) la **deuxième phrase d'une réplique en tiret** (« — Oui. Ils me
    haïssent… »). *Ses trois garde-fous, mesurés* :
    **G1** (la **LIGNE** du morceau ouvre un dialogue) → 82 ;
    **G1+G2** (1re personne dans un livre à la 3e personne) → 74 ;
    **G1+G2+G3** (le morceau suit un bloc du même locuteur) → **56**.
    **105 retenus sur 161**, et les témoins survivent. G2 (8 retenus, tous
    justes) et G3 (18, tous justes) sont excellents ; **G1 est conservateur** —
    il retient aussi de la vraie narration, parce qu'une même ligne peut
    contenir la réplique **puis** du récit : indiscernable localement, donc on
    protège. *Chiffres* : `_essais/_mesurer_r8_garde_fous.py` ; *relecture* :
    `_essais/POUR_LE_LLM/r8_garde_fous.txt` (les 56), `r2_textes_complets_T5_T3.txt`,
    `preexistants_173.txt`. *Colonne à ajouter au rapport* :
    `ORIGINE = coupe | verbe | structure`. *Shantaram* : 2 morceaux seulement.
  - **Compteurs `NE_DE_LA_COUPE` / `PREEXISTANT`** : ✅ **mesurés** — sur les
    **896** beats, **723 nés de la coupe** et **173 préexistants** : c'est la
    mesure que Claude demandait (« combien de narration l'IA donne aux
    personnages »). Verdict : **0,2 % des 81 000 phrases** seulement, donc **le
    casting n'a pas un problème massif** — et ces 173 morceaux-là, invisibles à
    la règle (ils n'introduisent aucune citation), montrent que le vrai sujet
    restant est **la qualité de l'étiquetage par l'IA**, pas la découpe.

- [ ] **🔄 « Dialogues désaccordés » (livre 18) en narration séparée — EN ATTENTE
  D'UNE RÈGLE** (décision de Laurent, 23/09/2026). Les **9 autres** livres déjà
  castés sont **faits** (voir « ✅ Déjà livré », 23/09/2026 — **327 morceaux**).
  Ici, la **lecture des beats** (la leçon du 21/09 : un chiffre ne vaut rien sans
  la lecture du texte) a montré que les **68** morceaux proposés ne sont **pas**
  de la narration : ce sont les paroles du personnage qui introduit une citation —
  « En prologue de ces entretiens, j'ai donc entrepris de te lire… » (Naulleau),
  « Première remarque : j'ai passé sept ans au PC… » (Interlocuteur). Mesure :
  **narration 11,8 %** du livre, contre 36,1 % Naulleau, 33,7 % Interlocuteur,
  18,3 % Soral. La règle actuelle regarde la **forme** (deux-points ou verbe de
  parole) et ne peut pas savoir **qui parle** : elle donnerait ces 68 passages au
  narrateur et **couperait la voix du personnage en deux** (leçon de Lazarille).
  *Ce qui est prêt pour reprendre* : l'outil `test_voix/_migrer_index_dialogue.py
  --livre 18` (simulation, aucun frais) et la **problématique complète** rédigée
  pour être soumise à un autre assistant : `PROBLEMATIQUE_decoupage_voix.md`
  (mécanique actuelle, cas traités, cas qui résistent, jeu d'essai de 10 exemples
  réels). *Pistes déjà identifiées* : personnes grammaticales (`je` / `tu`) dans
  le morceau, mode « roman / entretien » par livre, et détection des guillemets
  non français (« " " ») pour que le garde-fou « citation ouverte » fonctionne
  aussi dans ce livre.

- [ ] **📄 AUDIT d'`ARCHITECTURE.md` — étape 1 FAITE le 22/09/2026 (titres + sommaire) ; le reste à trancher**
  (décidé par Laurent le 22/09/2026 : « Je vais ouvrir une nouvelle session pour
  l'audit de ARCHITECTURE.md, parce que je me suis encore éparpillé dans
  celle-ci. » → **cette note existe pour qu'on démarre directement dessus**.)
  *Ce qui est déjà fait (22/09/2026)* :
  - le **BACKLOG** est réduit (items livrés en une ligne : 490 Ko → 270 Ko) et
    rangé ; l'**outil d'audit** existe : `test_voix/AUDITER_DOCUMENTATION.bat`
    (double-clic, **lecture seule**) — il compare les documents au **code** :
    fichiers cités disparus, identifiants (fonctions, constantes) disparus,
    routes absentes de `main.py`, colonnes absentes de la base, tests disparus,
    items du BACKLOG déjà livrés ;
  - cinq dérives réelles ont été corrigées (dont une contradiction sur
    `_forcer_beats_en_narration`, un nom de fonction qui n'a jamais existé,
    l'item « cache audio » resté ouvert alors qu'il était livré).
  *Consigne de Laurent, 22/09/2026 — c'est elle qui fixe l'objectif* :
  « Idéalement, ce que je voudrais, c'est que ce document **TE** soit utile. Il
  faut qu'il soit "pratique" à lire pour **TOI**. C'est un peu un journal de
  bord, mais qui doit **t'aider dans les recherches**. Je ne le lis pas, je l'ai
  créé au début pour toi, mais il devient très gros et peut être pas pratique à
  lire pour toi. Si tu peux le réorganiser pour qu'il te serve mieux, je m'en
  remets à ta décision. » → **c'est un document de travail pour l'IA, pas un
  livre pour Laurent.**
  *Étape 1, LIVRÉE et prouvée (22/09/2026)* — la structure des titres, **sans
  déplacer une seule ligne de contenu** :
  - **42 titres réparés** : les **34 `###` qui étaient des SUJETS à part** et se
    trouvaient imbriqués sous « Profils familiaux (multi-utilisateurs) »
    (ligne 1512) passent en `##` — cette section n'avale plus 2 740 lignes
    (61,5 % du fichier) mais **70 lignes**, et **la plus grosse section du
    document passe de 2 740 à 416 lignes** ;
  - les **8 sujets écrits en gras** au milieu d'une autre section (banque de
    voix, paliers d'étoiles, symboles de genre, ordre du pool, NIMM Voix,
    détail de `voice_casting.py`…) deviennent de **vrais titres** ;
  - **un sommaire en tête** (63 entrées, **calculé** depuis les titres) et un
    **mode d'emploi du document** : « état actuel = phrases sans date, histoire
    = passages datés, identifiants du code en accents graves » ;
  - **aucune ligne de contenu touchée** : l'outil `_restructurer_architecture.py`
    tient la comptabilité des **4 453 lignes** d'origine — 4 409 inchangées
    + 42 titres + 2 remplacées — et **refuse d'écrire** si le compte ne tombe
    pas juste. Copie datée :
    `ARCHITECTURE.md.bak_avant_audit_structure_20260922_1413` ;
  - **vérifié APRÈS** : l'audit redonne **exactement les mêmes 11 références**
    (seuls les numéros de ligne ont bougé), les **40 tests passent**, et le
    contrôle du sommaire est **branché dans l'auditeur** (section 7 : sommaire
    conforme ; plus grosse section sous le seuil de 500 lignes).
  *Deux chiffres de cette note, corrigés par la mesure* : elle annonçait
  **108 `##` et 87 `###`** (le vrai compte était **21 `##`, 85 `###`**), et
  « une table des matières qui ne correspond pas au contenu » — en réalité il
  n'y avait **aucun sommaire**. *(Honnêteté technique : un chiffre faux dans une
  note fait perdre une session.)*
  *Réponse technique à retenir* : **les autres documents renvoient aux sections
  de `ARCHITECTURE.md` par leur TITRE**, jamais par un numéro de ligne —
  vérifié le 22/09/2026 (`BACKLOG.md` renvoie à « Mode dialogue », « Lire écran
  verrouillé », « Accès HTTPS via Tailscale »…) → **on ne renomme jamais un titre
  de cette page** sans corriger tous les renvois.
  ⚠️ **Et la vérité sur le fond : rien à réparer.** Les 11 références qui
  touchent `ARCHITECTURE.md` (dont `books.narrator_rate`, `_xtts_pool`,
  `_sans_fenetre`, `_remplirMenuVoixPhrase`) sont **toutes légitimes** : le
  document raconte lui-même qu'elles ont été écartées ou renommées (« piste
  écartée », « les anciennes… », « ex-… »). C'est donc un travail de
  **lisibilité**, pas de vérité — exactement ce que la note supposait.
  ⚠️ **LA QUESTION CAPITALE DE LAURENT (22/09/2026)** : « Est-ce que ce qui est
  écrit dans ce document reflète réellement l'état du code ? C'est un point
  capital. » **Réponse mesurée, pas une opinion** — et il faut savoir ce que
  l'audit du matin ne voyait pas : il vérifie les **NOMS** (le fichier cité
  existe, la fonction citée existe, la route existe, la colonne existe), il ne
  vérifie **jamais si la phrase dit vrai**. Nouveau contrôle livré :
  `_verifier_faits_architecture.py` (racine, **lecture seule**) — il confronte
  au code les **phrases vérifiables** : plan du dossier, **constantes citées
  avec leur valeur**, ports, fichiers de données, version de cache. Verdict :
  - ✅ **fidèles** : les constantes (`MINOR_THRESHOLD` = 8, `NARRATEUR_VOIX_DEFAUT`
    = `fr-CH-ArianeNeural`, le seuil des petits rôles identique dans les deux
    codes), **les cinq ports** (8081 à 8085), les **fichiers de données**
    (`config.json`, `moteur_voix.txt`, `annotations_voix.json`, la base), la
    **version de cache** de la page, et **les 11 références** de l'audit
    (vérifiées une par une) ;
  - ❌ **une vraie dérive, invisible jusqu'ici** : le **plan du dossier** en tête
    du document datait de plusieurs sessions — il oubliait **5 modules sur 12**
    (`decoupage.py`, `incises.py`, `silence.py`, `majuscules.py`,
    `prononciation.py`), **4 dossiers** (`test_voix/`, `xtts_service/`,
    `neutts_service/`, `pocket_tts_service/`), la description de `tts.py`
    s'arrêtait à **4 moteurs sur 7**, et `manifest.json` avait **déménagé** dans
    `frontend/` sans que le plan le suive. **Corrigé le 22/09/2026** : le plan
    compte maintenant **59 entrées, toutes vérifiées existantes** — et le
    vérificateur le contrôle à chaque passage ;
  - ⚠️ **une nuance** : le doc écrivait `PERSONNAGE_RATE_DEFAUT` = « Normale »
    quand le code porte `'+0%'` (c'est le **libellé** du réglage, pas sa
    valeur). Reformulé.
  *Leçon à garder* : **le plan du dossier échappait à tous les contrôles**
  parce qu'il est écrit sans accents graves — un audit qui ne lit que ce qui
  est entre `` ` `` laisse passer tout le texte en prose. C'est pourquoi ce
  deuxième outil existe.
  *Les trois étapes — état au 22/09/2026 (soir)* :
  1. ✅ **FAITE — déménagement.** Les pistes du 21/08 et les **deux idées RSVP**
     sont ici (deux items créés), les **quatre notes périmées** ont été retirées,
     et les renvois recousus (dont un renvoi de ce BACKLOG vers
     `ARCHITECTURE.md`, qui serait devenu mort). Outil :
     `_demenager_pistes_architecture.py`. **Découverte au passage** : la note
     « Profil Nadia créé » cachait un **fait faux** — le document disait
     « Laurent et Maya » à trois endroits, alors que la base a **3 profils**
     (`init_db()` insère Nadia depuis le 21/08/2026) ; corrigé.
  2. ✅ **FAITE — regroupement en parties.** Les **61 sujets** sont rangés en
     **10 parties** (projet, serveur, page, texte lu, casting, voix, moteurs,
     mode dialogue, écoute, historique), le **sommaire suit**, et le contenu de
     chaque sujet est **identique au caractère près** — preuve affichée par
     `_regrouper_architecture.py`, qui refuse de tourner deux fois. Un renvoi
     devenu inutile a été retiré (« Profils familiaux — renvoi »). **Aucun titre
     n'a été renommé** : les renvois des autres documents (« Mode dialogue »,
     « Lire écran verrouillé »…) fonctionnent toujours.
  3. 🔄 **EN COURS — état actuel / chronique.** Chaque sujet doit commencer par un
     bloc « **Aujourd'hui** » **court et vérifiable**, la chronique datée restant
     dessous ; **11 sujets sur 61** sont faits (le narrateur, le changement de
     moteur, le mode dialogue, **« Logique TTS — app.js »**,
     **« modules/tts.py — Synthèse vocale »**, **« frontend/ — Interface »**,
     **« 🎒 Moteur de voix Pocket TTS »**, **« Report des notes d'écoute dans les
     catalogues »**, **« 🎭 Distribution de voix par personnage (IA) »**,
     **« Symboles ♀️/♂️ de genre devant les prénoms »** et **« 🔒 Lire écran
     verrouillé »**) et le vérificateur de faits compte l'avancement (sa
     section 8).
     **Un sujet par session**, à poursuivre : c'est ce chantier qui répond
     définitivement à la question « le document dit-il la vérité ? », parce que
     c'est lui qui rend l'état actuel **court, nommé et vérifiable**.
     *Session du 23/09/2026 — sujet fait : « Logique TTS — app.js », un bloc de
     **44 lignes** (10 constats + les tests : structures de phrases, vitesse par
     fiche, préchargement et « réserve à bloc », phrases-fleuves, pause, réseau,
     états, mobile, navigation, tiroir).*
     *Session du 23/09/2026 (le soir de la même journée) — sujet fait :
     **« modules/tts.py — Synthèse vocale »**, un bloc de **60 lignes**
     (9 constats + les tests : les sept moteurs et l'aiguillage par préfixe, les
     services à part et leurs 503, le nettoyage du texte, les phonèmes de Kokoro,
     vitesse et hauteur, le niveau de la parole, le cache, les catalogues), et
     **deux vraies dérives corrigées** : le sujet annonçait « les **quatre**
     moteurs de voix » alors que le module en porte **sept** (le tableau du Rôle
     ne listait ni **NeuTTS** ni **Pocket**), et trois comptes de voix étaient
     périmés — Kokoro **84 → 94** (les voix allemandes du 20/09), XTTS **60 → 79**,
     NeuTTS et Pocket **absents**. Les comptes sont maintenant **mesurés**
     (`_essais/_mesurer_voix_tts.py`) **et contrôlés** : la **section 9** du
     vérificateur de faits lit le tableau du Rôle et compare chaque nombre au
     catalogue du code. **Preuve** (`_essais/_preuve_controle_tts.py`) : le
     contrôle **crie 5 fois** sur la copie d'avant la session, et **se tait** sur
     le document d'aujourd'hui. Le sujet passe de 347 à **410 lignes** (sous le
     seuil de 500).
     *Session du 23/09/2026 (fin de soirée) — sujet fait : **« frontend/ —
     Interface »**, un bloc de **48 lignes** (9 constats + les tests : les quatre
     vues, les trois fichiers, le service worker, la PWA et ses icônes, le bouton
     d'installation, la grille de la bibliothèque, le chargement d'un chapitre,
     l'accès), et **deux vraies dérives corrigées** :
     - le sujet annonçait « **Deux vues dans une seule page** » (bibliothèque et
       lecteur) alors que la page en porte **quatre** : `view-profile` (« Qui
       lit ? », arrivé avec les profils familiaux) et `view-rsvp` (le mode RSVP)
       n'étaient jamais comptés ici — chacun documenté dans sa partie, mais le
       sujet qui décrit la page disait faux depuis le 20/08 ;
     - le bouton « Installer l'application » a une **troisième** raison de
       disparaître, jamais écrite : `_majBoutonInstaller()` le cache aussi **sur
       ordinateur** (`_appareilMobile()`) depuis le 20/09/2026.
     **Nouveau contrôle** : la **section 10** du vérificateur de faits lit le bloc,
     compte les vues réelles dans `index.html`, les retrouve dans `showView()`,
     compare `CHARGEMENT_ESSAIS` / `CHARGEMENT_PAUSE_MS` au code et exige que les
     quatre fonctions du bouton soient nommées. **Preuve**
     (`_essais/_preuve_controle_vues.py`, lecture seule) : le contrôle **crie
     4 fois** sur la copie d'avant la session, et **se tait** sur le document
     d'aujourd'hui. Le sujet passe de **228 à 300 lignes** (sous le seuil de 500).
     ⚠️ **La leçon de ce sujet** : **aucun test ne couvrait les vues** — c'est le
     trou qui a laissé passer la dérive pendant cinq semaines. Le contrôle neuf ne
     teste pas la page (ce n'est pas son rôle), il empêche le **document** de
     raconter autre chose que le code.
     *Session du 23/09/2026 (la suite de la suite) — sujet fait : **« 🎒 Moteur de
     voix Pocket TTS »**, un bloc de **58 lignes** (onze constats + les tests : le
     service et ses quatre routes, la double préparation du texte, le verrou et
     les cœurs, l'auto-extinction, le catalogue et ses fichiers de voix, le tic
     corrigé à la source, le niveau, la cohabitation et le veilleur, l'arrêt
     volontaire, la page, le modèle), et **trois dérives corrigées** :
     - **« 100 M de paramètres »** — c'est le chiffre des variantes **légères** de
       Pocket TTS (`config/english.yaml` : **6 couches**). Le modèle que NIMM ePub
       utilise, `french_24l`, en porte **336 M** (**24 couches**), mesuré le
       23/09/2026 dans l'en-tête de `model.safetensors` (358 tenseurs, BF16,
       641 Mo) — **sans rien charger** : l'outil lit l'en-tête du fichier de poids ;
     - **« Sixième moteur »** — le lecteur en compte **sept** (Edge compris), et
       Pocket est le **quatrième « lourd »**, après Kyutai, XTTS et NeuTTS, comme
       le disent les sujets voisins ;
     - **« la vérification de l'accent des 18 voix »** (« Ce qui reste ») — le
       catalogue est passé à **28 voix** le 23/09/2026, et les dix nouvelles ont
       le **même** trou : un accent `neutre` posé par l'outil, jamais entendu.
     Deux endroits portaient le même « 100 M » et ont été corrigés au passage : le
     tableau du Rôle du sujet `modules/tts.py` et `pocket_tts_service/LIRE_MOI.md`.
     **Nouveau contrôle** : la **section 11** du vérificateur de faits vérifie le
     **nombre de voix** du catalogue, que **chaque voix a son WAV**
     (`pocket_tts_service/voix/` : 28 fichiers, **aucun manquant, aucun
     orphelin**), les **cinq constantes** du service (`NIVEAU_MINI`, `ESSAIS_MAX`,
     `PORT`, `COEURS`, `INACTIF_MIN`), le drapeau **`cohabite`** de `MOTEURS_VOIX`,
     l'ancien nom `_sans_fenetre` (le sujet l'écrit « ex- ») et le **nombre de
     paramètres** lu dans le poids. **Preuve**
     (`_essais/_preuve_controle_pocket.py`, lecture seule) : le contrôle **crie
     6 fois** sur la copie d'avant la session et **se tait** sur le document
     d'aujourd'hui. Le sujet passe de **173 à 254 lignes** (sous le seuil de 500).

     *Session du 23/09/2026 (fin de soirée) — sujet fait : **« Report des notes
     d'écoute dans les catalogues »**, le plus utile de la série parce qu'il
     prolonge le travail de Laurent sur ses notes d'écoute.* Il s'ouvre par un
     bloc « Aujourd'hui » de **57 lignes** (le report, l'outil, la barre d'état,
     les voix libres, la recherche) et il a demandé **quatre corrections** —
     deux chiffres et deux affirmations :
     - **« les trois boutons »** de la barre d'état : il y en a **quatre** depuis
       le 19/09/2026 (« 🔓 Voix libres ») — et `test_ids_ecran.py` vérifiait déjà
       les quatre : c'est le **document seul** qui était en retard ;
     - **« 175 personnages »** pour le livre de référence : **176** aujourd'hui
       (relevé en base), et le test disait déjà 176 ;
     - **« Jake Epping (3 634 répliques) »** : **3 615** (relevé en base) ;
     - **« une voix portée par dix-huit personnages dans 22/11/63 »** : la plus
       grande famille **hors voix génériques** en porte **3** (`kokoro:fm_papi`) ;
       les 67 porteurs de `piper:upmc:1` sont la voix générique des petits rôles,
       comptée à part. Le chiffre vivait **aussi dans un commentaire du code**
       (`frontend/app.js`) : corrigé là également, et **sans chiffre** — un
       chiffre écrit dans un commentaire redevient faux au re-cast suivant.
     **Ce que la mesure a trouvé** (`_essais/_mesurer_faits_notes.py`, lecture
     seule) : **360 voix annotées**, **356 reportées** (l'aperçu répond « TOUT EST
     À JOUR »), **une seule** voix du catalogue jamais annotée — `pocket:JEAN_EDGAR`
     (Edgar), laissée à l'oreille de Laurent — et **quatre notes Piper** hors
     catalogues (`piper:siwis:0`, `piper:tom:0`, `piper:upmc:0`, `piper:upmc:1`) :
     rien à reporter pour elles. **Détail sans conséquence** : dix notes Pocket
     portent `M` (convention des catalogues) au lieu de `H` — la conversion ne
     connaît que H/F, donc le genre du catalogue est conservé tel quel, et la page
     lit `M` comme « homme ».
     **Nouveau contrôle** : la **section 12** du vérificateur de faits tient les
     faits **stables** du sujet (l'outil de report et ses garde-fous, les **six**
     catalogues balayés, le **nombre de boutons** de la barre d'état, les **deux**
     seuils et les **deux** voix génériques, le **plafond de six noms**, et le
     nombre de contrôles annoncé pour les **trois** tests JavaScript). **Preuve**
     (`_essais/_preuve_controle_notes.py`, lecture seule) : le contrôle **crie
     neuf fois** sur la copie d'avant la session — dont une fois sur les « trois
     boutons » — et **se tait** sur le document d'aujourd'hui. Le sujet passe de
     **162 à 239 lignes** (sous le seuil de 500).

     *Session du 23/09/2026 (le neuvième sujet, le plus gros des restants) —
     sujet fait : **« 🎭 Distribution de voix par personnage (IA) »**, un bloc
     « Aujourd'hui » de **60 lignes** (les quatre moteurs et le défaut, le repli
     automatique, l'estimation avant paiement, les deux passes, les paquets de
     150 phrases, la reprise qui ne repaie jamais un chapitre, le découpage avant
     l'IA, les huit colonnes de `voices`, la voix décidée à la lecture, les onze
     routes, les clés et la configuration du moteur local, les tests). C'est le
     sujet qui portait **le plus de dérives de tout l'audit** — cinq :
     - **« DeepSeek par défaut »** était faux : depuis le 23/08/2026, c'est
       **Gemini** le défaut et le bouton « recommandé » — et le sujet voisin
       « 🔀 Système multi-moteur » le disait déjà : deux pages du **même**
       document se contredisaient ;
     - **le modèle local (Ollama)** — arrivé le **13/09/2026** — n'était **nulle
       part** dans `ARCHITECTURE.md` (zéro occurrence du mot « Ollama ») : le
       sujet annonçait un système à **trois** moteurs qui en compte **quatre** ;
     - **une seule route** décrite là où le code en porte **onze**
       (`/cast/estimate`, `/cast/voice`, `/cast/lock`, `/cast/reassign`,
       `reassign_ia`, `autogroup`, `ungroup`, `group`, `propagate-saga`…), plus
       `GET /api/llm/local` ;
     - la table `voices` annoncée à **quatre** colonnes : elle en porte **huit**
       (`genre`, `line_count`, `rate` et `locked` en plus) ;
     - des attributs `data-voice` / `data-pitch` posés « sur chaque `<span>` » qui
       n'existent **nulle part** dans la page — la voix d'une phrase se décide
       **à la lecture** (`_voiceForSentence`), seul `data-idx` est gravé.
     **Nouveau contrôle** : la **section 13** du vérificateur de faits tient ces
     faits-là (les quatre moteurs et leur aiguillage, le défaut, le repli
     `MOTEURS_DE_SECOURS`, les **onze** routes comparées une par une, les **huit**
     colonnes de `voices`, l'absence de `data-voice`, le seuil des petits rôles,
     les tests cités et leur nombre de contrôles). **Preuve**
     (`_essais/_preuve_controle_casting.py`, lecture seule) : le contrôle **crie
     17 fois** sur la copie d'avant la session et **se tait** sur le document
     d'aujourd'hui. Copie datée :
     `ARCHITECTURE.md.bak_avant_etat_casting_20260923`. Le sujet passe de **159 à
     282 lignes** (les 60 lignes du bloc, plus les notes de correction) — sous le
     seuil de 500.
     ⚠️ **Le sujet voisin reste à corriger, et c'est noté ici exprès** :
     « 🔀 Système multi-moteur — Gemini / Mistral / DeepSeek » (62 lignes) porte
     le même retard dans son **titre** (« Gemini / Mistral / DeepSeek » : le
     moteur local manque) et dans son paragraphe « Choix du moteur » (il décrit
     **trois** boutons, la fenêtre en porte **quatre** depuis le 13/09/2026).
     **Vérifié le 23/09/2026 : aucun autre document ne renvoie à ce titre** — la
     règle « on ne renomme jamais un titre de cette page sans corriger les
     renvois » s'applique donc sans risque ; à faire quand ce sujet passera, le
     sommaire recalculé au passage.

     *Session du 23/09/2026 (le dixième sujet) — sujet fait : **« Symboles ♀️ / ♂️
     de genre devant les prénoms »**, un bloc « Aujourd'hui » de **57 lignes** qui
     tient les quatre morceaux d'un même sujet composite (les symboles de genre du
     19/09, les icônes des moteurs, la mise à l'échelle des boutons de la barre du
     lecteur et le bouton « Vider le cache », tous du 20/09). **Trois dérives**,
     toutes dans le même sujet :*
     - **un tableau d'icônes qui s'arrêtait à six moteurs** : `FAMILLES_VOIX` en
       porte **sept** depuis l'arrivée de **Pocket TTS** (**🎒**) le 21/09/2026 —
       et son icône n'était contrôlée par **aucun** test (`test_ids_ecran.py`
       vérifie les six autres, une par une) ;
     - **un exemple de libellé périmé le jour même** : le sujet annonçait « ♀️ Eva
       🇩🇪 **Allemagne (NIMM Voix)** … — **Kokoro** » là où le code écrit
       « ♀️ Eva 🇫🇷🇩🇪 adulte médium — 🎎 » — les **drapeaux** remplacent le pays
       en toutes lettres, la provenance ne s'écrit plus, et le moteur est réduit à
       son **icône seule** ;
     - **une règle de style annoncée « les trois »** alors qu'elle en porte
       **six** (`#multivoice-btn`, `#voices-open-btn`, `#bookmarks-open-btn`,
       `#rsvp-open-btn`, `#cache-open-btn`, `#incises-btn`) — et le bouton du cache,
       annoncé « le prochain concerné », l'avait rejointe **le jour même**.
     Et une **quatrième dérive, dans le code cette fois** : `modules/tts_cache.py`
     annonçait « défaut : **20 Go** » dans son en-tête alors que la valeur est
     **2 Go** depuis le 17/09/2026 (le commentaire de la constante, lui, disait
     juste) — **corrigé**, et désormais **contrôlé**. Deux détails sortis en
     écrivant le contrôle : l'icône **⚡** du tableau s'écrivait **sans** son
     sélecteur emoji (le code porte `\u26A1\uFE0F`) — corrigé aux deux endroits du
     sujet ; et le **défaut `H`** de la colonne `genre` se vérifie à la **source**
     (`main.py`, la déclaration de la table), pas dans la base.
     **Nouveau contrôle** : la **section 14** du vérificateur de faits — la
     fonction des symboles et ses deux conventions `M`/`H`, les trois emplacements,
     le libellé exact, **les sept icônes comparées une par une** (c'est ce contrôle
     qui aurait attrapé Pocket), le nombre de boutons de la règle commune, les deux
     routes du cache, son quota, et les **six** tests cités avec leur nombre de
     contrôles. **Preuve** (`_essais/_preuve_controle_symboles.py`, lecture seule) :
     **10 écarts** sur la copie d'avant, **0** sur le document d'aujourd'hui. Copie
     datée : `ARCHITECTURE.md.bak_avant_etat_symboles_20260923`. Le sujet passe de
     **145 à 229 lignes** (sous le seuil de 500).

     *Session du 23/09/2026 (le onzième sujet) — sujet fait : **« 🔒 Lire écran
     verrouillé : la « réserve à bloc », et le lecteur »**, un bloc « Aujourd'hui »
     de **50 lignes** qui tient les huit constats du sujet et les tests (la vraie
     cause, qui est la batterie d'Android ; la réserve « à bloc » et ses quatre
     constantes ; les huit actions du lecteur du système ; le lecteur intégré et
     ses sept télécommandes ; le collage des phrases ; la pause venue d'ailleurs).
     **Une dérive, de la même famille que celle du casting** : le sujet annonçait
     « **160 contrôles** au total » pour `test_voix/test_ids_ecran.py` alors que la
     **même page** écrivait **168** vingt lignes plus haut — et le test en
     **exécute 168** (dont **25** dans sa seule section « 3 sexies », celle du
     lecteur). Le chiffre faux est parti ; la chronique renvoie maintenant au
     compte tenu par le bloc « Aujourd'hui ».*
     **Nouveau contrôle** : la **section 15** du vérificateur de faits — les
     quatre constantes du préchargement avec leur valeur, le déclencheur de la
     réserve « à bloc », les **huit** actions du lecteur du système, les **sept**
     télécommandes du lecteur intégré, les fonctions du collage et son filet, la
     pause venue de l'extérieur, **et le nombre de contrôles des quatre tests
     cités**, compté **par exécution** (les sections 12 et 14 comptaient les
     `verifier(` **écrits** : 22 au lieu de 42 pour le lecteur intégré).
     **Preuve** (`_essais/_preuve_controle_ecran.py`, lecture seule) : **13 écarts**
     sur la copie d'avant, **0** sur le document d'aujourd'hui ; copie datée
     `ARCHITECTURE.md.bak_avant_etat_ecran_20260923`. Le sujet passe de **130 à
     183 lignes** ; audit documentaire **78 alertes avant, 78 après** (les mêmes),
     plus grosse section **471 lignes** (sous le seuil de 500), suite complète
     **« TOUT EST OK »**.
     *Session du 23/09/2026 (le douzième sujet) — sujet fait : **« ✂️ Rognage des
     silences de bord »** (113 lignes au départ), avec un bloc « Aujourd'hui » qui
     tient les constats et les tests. C'est le sujet le plus **dépassé** de la
     série après le casting : il parlait d'un monde à **deux** rognages (Edge et
     XTTS) alors que le code en compte **trois**, dans trois fichiers différents,
     plus un moteur qui règle sa respiration au lieu de rogner. **Trois dérives** :
     - **« ~0,15 s en fin » était faux** : `modules/audio_trim.py` porte **0,35 s**
       depuis le 17/09/2026 (0,15 s au départ, 0,25 s le 15/09, puis 0,35 s le
       17/09 après l'écoute de Kyutai) — la chronique, elle, était restée au
       08/09/2026 ;
     - **« 12 contrôles »** pour `test_voix/test_rogner_babil_xtts.py` : il en
       **exécute 11** (compté en le lançant — 14 et 16, eux, étaient justes) ;
     - **NeuTTS et Kyutai manquaient au sujet** : NeuTTS **rogne** depuis le
       16/09/2026 (`rogner_queue()`, même marge de 0,25 s qu'Edge et qu'XTTS, plus
       un filet anti-dérive très large, `duree_max_derivee()`) ; Kyutai, lui, règle
       sa **respiration** de fin de phrase (`SILENCE_QUEUE_S`, ajoutée puis retirée
       le 17/09/2026 — donc **0** par défaut) ; et Pocket, qui ne rogne rien,
       **régénère** une prise trop faible (`NIVEAU_MINI` = 0,05, `ESSAIS_MAX` = 4).
     **Une quatrième correction, de vérité celle-ci** : le sujet annonçait que
     « le rognage change la **clé du cache audio** » — la clé porte en réalité
     `VERSION_CACHE` (**17** aujourd'hui) + le texte + la voix + la vitesse + la
     hauteur, et le rognage n'y apparaît nulle part : ce qui invalide un rendu,
     c'est la **version**, incrémentée à la main. Reformulé.
     **Nouveau contrôle** : la **section 16** du vérificateur de faits — les marges
     réelles du filtre d'Edge (-45 dB, 0,08 s / 0,35 s), le rognage en place
     **avant** la mise en cache, les constantes du service XTTS et ses **deux**
     filets (les bornes de longueur **recalculées** avec le code du service), le
     rognage de NeuTTS, la respiration de Kyutai, ce que Pocket fait à la place, la
     version du cache, et les **quatre** tests cités, comptés **par exécution**
     (14 / 16 / **11** / 46).
     **Preuve** (`_essais/_preuve_controle_rognage.py`, lecture seule) : **17
     écarts** sur la copie d'avant, **0** sur le document d'aujourd'hui ; copie
     datée `ARCHITECTURE.md.bak_avant_etat_rognage_20260923`. Le sujet passe de
     **113 à 164 lignes** ; audit documentaire **78 alertes avant, 78 après** (les
     mêmes), plus grosse section **471 lignes**, suite complète **« TOUT EST OK »**.
     - **Un fait à ne pas perdre** : **aucun des quatre tests** du rognage n'est
       dans la liste du **lanceur** `test_voix/lancer_tous_les_tests.py` — ils ne
       tournent que si on les appelle à la main (le piège du 21/09/2026, noté ici
       plutôt que corrigé : la liste des tests hors lanceur est un chantier à part).
     - **Mesure** : `_essais/_mesurer_faits_rognage.py` (lecture seule) refait tous
       ces relevés. ⚠️ **Piège de parcours, appris à ses dépens** : les quatre
       dossiers `*_service` embarquent chacun leur environnement Python —
       **42 626 fichiers `.py`** dans tout l'arbre. Un script qui balaie le projet
       doit s'arrêter aux dossiers de **code** (une mesure y a perdu dix minutes).
     - *Détail de méthode* : les deuxième et troisième mesures du script ont montré
       que **lire une constante ne va pas de soi** — celles des services s'écrivent
       aussi sur deux lignes (`float(os.environ.get("NIMM_...", "0.0"))`), et il a
       fallu **écrire un vrai script** plutôt qu'un `findstr` : la mesure d'un
       sujet est un outil, pas une commande jetable.


     - **Leçon de comptage, gardée avec le onzième sujet** : le nombre de contrôles
       d'un test ne se lit pas dans son texte. `test_lecteur_media.js` écrit **22** appels
       `verifier(` et en **exécute 42** (les boucles des sept télécommandes et des
       quinze identifiants de la fenêtre) ; `test_ids_ecran.py` passe de **70** à
       **168**. C'est la raison du contrôle par exécution de la section 15. Les
       chiffres du sujet se remesurent avec `_essais/_mesurer_faits_ecran.py`
       (lecture seule : il lance les quatre tests et compare au document).
     - ~~*Point signalé, non tranché*~~ **TRANCHÉ le 24/09/2026** : le document
       annonçait `test_ids_ecran.py` **70** dans le sujet « Symboles de genre »
       (les **écrits**) et **168** dans « frontend/ — Interface » (les
       **exécutés**) — deux conventions pour le même test. C'est la session du
       24/09/2026 qui a tranché, en le faisant : ce test a gagné des contrôles (la
       modale des voix, puis ses filtres), donc les deux chiffres étaient périmés
       et le vérificateur `_verifier_faits_architecture.py` l'a **vu et dit**
       (« 2 écarts à lire »). La convention est maintenant **écrite sur place**,
       dans chaque phrase : `**187** pour le fichier entier` = les **exécutés**
       (c'est ce que le vérificateur mesure), et un chiffre de section = les
       **écrits**, sauf quand la phrase s'appuie sur l'exécution (section « 3
       sexies »). Les deux phrases le disent désormais — plus de convention
       implicite.

     *Décision de Laurent, le soir du 23/09/2026* : **on reste à UN sujet par
     session** (« on va rester prudent, 1 par session »), chaque sujet étant
     traité dans une **session propre**. **Douze** sujets sont **faits** :
     « Logique TTS — app.js », **« modules/tts.py — Synthèse vocale »**,
     **« frontend/ — Interface »**, **« 🎒 Moteur de voix Pocket TTS »**,
     **« Report des notes d'écoute dans les catalogues »**,
     **« 🎭 Distribution de voix par personnage (IA) »**, **« Symboles ♀️/♂️ de
     genre devant les prénoms »**, **« 🔒 Lire écran verrouillé »** et **« ✂️
     Rognage des silences de bord »** (les quatre derniers sont décrits ci-dessus),
     plus les trois de la première heure (le narrateur, le changement de moteur et
     le mode dialogue) — la liste complète est à l'**étape 3** ci-dessus.
     La suite est **nommée ici**, pour que la prochaine session reprenne sans
     chercher : *Extraits de voix libres de droits pour XTTS* (**110 lignes**),
     puis *🛠️ Réparer les moteurs de voix* (101). Les tailles se
     remesurent avec `_essais/_mesurer_sujets_architecture.py`.
     - ⚠️ **UNE VRAIE DÉRIVE TROUVÉE, ET CORRIGÉE le 23/09/2026** : la page
       annonçait `PARAGRAPH_PAUSE_MS` **passé à 0** (15/09/2026) alors que le code
       portait **300** depuis le **17/09/2026** — un retour arrière raconté dans le
       commentaire du code, jamais écrit dans la page. **Six jours de faux** sur la
       pause entre paragraphes (soit, à l'oreille, 0,3 s qui existaient bel et
       bien). La chronique du sujet porte désormais le fait daté, et la valeur est
       **contrôlée** par `_verifier_faits_architecture.py` (section 4) ;
       **preuve** que ce contrôle *aurait* attrapé l'ancien état :
       `_essais/_preuve_controle_pause.py` (lecture seule).
     - **Attention au plafond** : ce sujet passe de **416 à 471 lignes** et le
       seuil de l'audit est de **500 lignes par section** — toute addition à
       « Logique TTS — app.js » devra être courte, sinon l'audit alertera (c'est
       son rôle).
     - **Mesurer avant de choisir le sujet** : `_essais/_mesurer_sujets_architecture.py`
       (lecture seule) classe les 61 sujets par taille. Tailles du **23/09/2026
       (le douzième sujet)** : `Logique TTS — app.js` (471, fait), `modules/tts.py`
       — Synthèse vocale (422, fait), `frontend/` — Interface (300, fait),
       **Distribution de voix par personnage (IA) (282, fait)**, **Moteur de voix
       Pocket TTS (254, fait)**, **Report des notes d'écoute (239, fait)**,
       **Symboles ♀️/♂️ de genre (229, fait)**, **Lire écran verrouillé (183,
       fait)** et **Rognage des silences de bord (164, fait)** ; les gros qui
       restent : Extraits de voix libres de droits pour XTTS (110), Réparer les
       moteurs de voix (101), En-tête compact de la fenêtre du casting (95).
  4. **outils** (racine, cités dans `test_voix/LIRE_MOI.md`) :
     `_restructurer_architecture.py` (titres + sommaire),
     `_regrouper_architecture.py` (parties),
     `_demenager_pistes_architecture.py` (déménagement),
     `_corriger_separateurs_architecture.py` (les séparateurs en double),
     `_analyse_structure_architecture.py` (mesure),
     `_verifier_faits_architecture.py` (les faits) — à garder tels quels, ou à
     déplacer dans `test_voix/` avec un lanceur double-clic (à trancher).
  *Rappel des autres chantiers ouverts* : les **35 tests Python hors lanceur**
  (item « Suite de tests automatisés + CI », priorité 3) — le piège du 21/09 :
  un test absent de la liste du lanceur **ne tourne jamais**.

---

## 🔴 Priorité 1 — Lecture audio (confort immédiat)

- [ ] **🎧 LA PONCTUATION DU LIVRE, DONNÉE TELLE QUELLE AU MOTEUR — LIVRÉ POUR QWEN le 23/10/2026 ; DEUX SUITES À TRANCHER.** Constat de Laurent à l'écoute de « Dialogues désaccordés » : « *Parfois, le texte est traité de façon étrange. Pour les virgules, parfois elles « sonnent » comme si c'était un point. La voix tombe comme pour une fin de phrase.* » Le diagnostic a séparé **deux causes** : (1) le **deux-points changé en virgule** (et `;` et parenthèses aplatis) venait de **nos règles** du 17/09/2026, écrites du temps d'Edge et Kokoro ; (2) la **virgule qui tombe** venait du **moteur**, sur une longue chaîne de virgules — la phrase de **398 caractères** part en **une seule requête**, et le service n'a posé **aucune étiquette** `derivee` / `coupee_en_deux` : ni la règle « virgule finale → point », ni la coupe en deux n'étaient en cause.
  **LE BANC (livré)** : `test_voix/_banc_qwen_ponctuation.py` + lot **`test_voix/ecoute_ponctuation_libre_20261023_1109/`** — **6 écoutes** du **même passage**, voix **Naulleau**, moteur **sur la carte** (Q8_0, aucun repli) : A le texte d'aujourd'hui et B la ponctuation du livre (**2 tirages** chacun, le moteur est à température 0,9), C sans guillemets, D coupé au deux-points, E la fin seule avec sa virgule, F la même fin avec un **vrai point**. L'outil est inscrit dans `test_voix/LIRE_MOI.md`. *Mesure au passage* : la hauteur des 100 dernières millisecondes avant la pause, contre la médiane de la phrase, donne **+8,6 demi-tons sur la virgule du livre** (« reste en l'air ») et **−6,0 sur un vrai point** (elle tombe) ; et la version du livre dure **1,5 à 2 s de moins** (17,6 et 18,2 s contre 20,8 et 19,4 s) avec **une** chute au milieu contre **quatre**.
  **✅ VERDICT DE LAURENT (23/10/2026)** : « *Le passage B est très bon. On prend celui-ci comme référence.* » Et sur l'extrait court, il préfère **F (le vrai point)** à la virgule de l'auteur — cas isolé, **aucune règle n'en est tirée**.
  **✅ LIVRÉ** : le drapeau `_clean_text(..., ponctuation_libre=True)`, **activé seulement dans `synthesize_qwen`**. Défaut `False` : **Edge, Kokoro, Piper, Kyutai, XTTS, NeuTTS et Pocket ne changent pas d'un caractère**. `test_nettoyage_tts.py` passe de 41 à **48 contrôles** (les sept nouveaux verrouillent le drapeau). Copie datée avant la bascule : `modules/tts.py.bak_avant_ponctuation_libre_qwen_20261023`. Le texte envoyé change, donc les phrases déjà lues **se régénèrent** d'elles-mêmes (la clé du cache porte le texte — rien à vider).
  **SUITE 1 — les autres moteurs** : ils gardent les règles du 17/09/2026 **sans avoir été réécoutés**. Le même banc, avec une voix d'un autre moteur, dira si `;`, `:` et les parenthèses doivent rester aplatis chez eux (rien ne prouve aujourd'hui que ces règles leur soient inutiles).
  **SUITE 2 — deux vrais défauts vus en chemin** : (a) les **parenthèses** laissent une ponctuation bancale — « … il entra (sans bruit). » ressort en « … il entra, sans bruit**,.** » (virgule **puis** point), à corriger indépendamment du drapeau ; (b) la **coupe à 500 caractères** de la page reste le seul endroit où une phrase est coupée en plein milieu — c'est là qu'une virgule devenait un point. Le drapeau ne l'annule pas (la virgule reste, mais la requête s'arrête quand même) : à réécouter.

- [ ] **🎧 LES PRÉNOMS ANGLAIS PRONONCÉS « À L'ANGLAISE » — chantier ouvert le 16/10/2026 : le BANC D'ÉCOUTE est livré, tes verdicts sont attendus.** Demande de Laurent, mot pour mot : « *Je voudrais me pencher sur la prononciation des prénoms. Il faudrait trouver quelque chose pour que la prononciation se fasse "à l'anglaise" quand ce sont des noms ou des prénoms anglais. J'ai pensé à un "dictionnaire de phonèmes", mais je ne connais pas la phonétique.* »
  **LES TROIS PORTES SONT FERMÉES CÔTÉ MOTEUR (vérifié le 16/10/2026, dans le code)** : (1) le moteur en service, **Qwen3-TTS**, reçoit **UNE SEULE langue pour TOUTE la phrase** (`lang='french'`, `qwentts_service/servir_qwentts_cpp.py`) et la liste de **ses 10 langues** (dont `english`) **vit dans le fichier du modèle** — une seule à la fois, **pas de « auto »** ; (2) le champ `instruct` de l'API (« dis-lui comment prononcer ») est **REFUSÉ** par le moteur : « *--instruct is not supported for base models* » (chaîne lue dans `qwen.dll`) ; (3) Qwen **n'accepte pas de phonèmes** — seuls **Kokoro et Piper** en prennent (`is_phonemes=True`, espeak-ng), et ce ne sont plus les moteurs de service. → **LE SEUL LEVIER EST CE QU'ON ÉCRIT**, donc **pas de dictionnaire IPA** (inutile pour Qwen, illisible pour Laurent) : une **table de graphies**, le patron exact de `modules/prononciation.py`, **mais dans l'autre sens**. *Constat à ne pas oublier* : cette table-ci n'est branchée que sur **Kokoro et Piper** ; **`synthesize_qwen` ne l'appelle pas** — sur le moteur en service, la table actuelle est **inerte**.
  **CE QUI EST LIVRÉ (16/10/2026)** : le banc `test_voix/ecouter_prenoms_22_11_63.py` + lanceur **`ECOUTER_LES_PRENOMS_ANGLAIS.bat`** (tous deux inscrits dans `test_voix/LIRE_MOI.md`). Il fait dire **12 noms de 22/11/63** — Jake Epping, Al Templeton, Deke Simmons, Harry Dunning, Mimi Corcoran, Bill Turcotte, Ellen Dockerty, Mike Coslaw, Marguerite Oswald, Beverly Marsh, Freddy Quinlan, Jacqueline Kennedy, **les mieux castés et TOUS lus par Qwen, avec LEUR voix** — de trois façons, dans une **même phrase porteuse** : `1_CIBLE_anglaise` (le nom seul dit par une **vraie voix anglaise** Edge `en-US`, gratuit — le **repère** de l'oreille), `2_AUJOURD_HUI` (le nom tel que le livre l'écrit) et `3_B1, 4_B2…` (les **graphies candidates**, 2 à 3 par nom). L'audio passe par **le même chemin que la lecture** (`synthesize_qwen`, avec rognage, vitesse, hauteur, niveau, fondu). Lot du **16/10/2026, 17 h 03** : `test_voix/ecoute_prenoms_22_11_63_20261016-1703/` — **12 noms, 49 fichiers**, moteur **sur la carte** (Q8_0, aucun repli), avec LISEZ-MOI (la table des candidats) et RECAP (les **textes exacts** envoyés et la durée de chaque audio). **Aucune graphie n'est entrée dans le projet.** *Note utile* : la clé du cache porte sur le **texte parlé** (`modules/tts_cache.py`), donc une graphie corrigée se **réentendra toute seule** — rien à vider, pas de `VERSION_CACHE` à monter.
  **PREMIERS VERDICTS DE L'OREILLE (16/10/2026, quatre noms sur douze)** : *Jake Epping* — « *Le Jake AUJOURD'HUI est ok. Epping aussi.* » → **rien à faire**, et mes candidats `Djeïk` ont été **entendus « Jik »** (ils ont **abîmé** un nom que le moteur disait déjà bien) ; *Al Templeton* — « *Bien prononcé aujourd'hui.* », B2 refusé (« trop déformé ») → **rien à faire** ; *Deke Simmons* — le **prénom** doit sonner **« Dîke »** (il entend « Déké » dans la version française lue à l'oreille, et veut l'anglais) : le **nom** reste à juger ; *Harry Dunning* — **aujourd'hui il entend « Dinning »** (un i au lieu du u) et les **deux** candidats du lot 1 sont **refusés** (mais ils changeaient **aussi** le prénom : le verdict ne dit donc pas ce qui a déplu). **⭐ LA LEÇON DU LOT 1, VALABLE POUR TOUT LE CHANTIER** : le moteur **reconnaît les noms anglais tout seul** (Jake, Epping, Al, Templeton sortent justes **tels quels**) → **on ne réécrit QUE ce qui rate, et UNE SEULE CHOSE à la fois**. `VERDICTS_DE_LAURENT.txt` garde ses mots, dans le dossier du lot. **LOT 2 FABRIQUÉ le même jour** : `test_voix/ecoute_prenoms_22_11_63_lot2_20261016-1719/` — **4 cas, 16 fichiers** : *Deke — le prénom* (`Dîke Simmons`), *Deke — le nom* (`Simeunz` / `Simmins`), *Dunning — la voyelle* (`Deunning` / `Danning` / `Denning`) et *Dunning — la fin du mot* (`Dunnigne` / `Dunnin`), **chaque candidat ne changeant qu'UNE chose** (et la notice dit laquelle). Le banc gère désormais les **lots** : `--lot 2` est le défaut, `--lot 1` rejoue le premier.
  **CE QUI RESTE** : (1) **ton oreille**, nom par nom (« ça me va » / « c'est B2 » / « aucune ») — c'est le juge, et **une graphie fausse s'entendrait dans tout le livre** ; (2) écrire la table des graphies validées **et la brancher sur Qwen** (une ligne dans `synthesize_qwen`) — **niveau 3, à valider** ; (3) le **choix PAR LIVRE** : dans *Monte-Cristo* « Andrea » est français (validé le 21/09/2026) alors que dans *22/11/63* « Jake » est anglais — on ne peut donc pas faire une règle en bloc (deux cas **mixtes** sont dans le lot exprès : *Marguerite Oswald*, *Jacqueline Kennedy*) ; (4) la suite du chantier : le **scanner de prononciation d'un livre** (item « étape 2 ») et, si besoin, la **proposition des graphies par l'IA** à partir du casting — puisque le casting **lit déjà** les noms du livre.
  **🔤 LA PISTE AUTOMATIQUE — « la bonne formule » (demande de Laurent, 16/10/2026, ESSAI MESURÉ le soir même).** Ses mots : « *ca serait de prendre la prononciation des noms anglais "a l'anglaise", qui ferait une transcription automatique sur les noms lus en francais. Est-ce qu'un outil existe pour ca ? Je sais qu'il y a des phonetiseurs qui tournent en python… Sinon je vais devoir passer par ici pour corriger tous les noms mal prononces. Il faut juste trouver la bonne formule.* » **Réponse mesurée, pas promise** (`test_voix/_essai_prononciation_anglaise.py`, rapport chiffré dans `_essai_prononciation_anglaise.txt`) :
  **(1) LE PHONÉTISEUR EST DÉJÀ DANS LE PROJET** — **espeak-ng**, par le paquet `phonemizer` (celui qui sert à **Kokoro** depuis le 21/09/2026) : il parle **l'anglais ET le français**, hors ligne, gratuitement — **rien à installer**.
  **(2) L'OUTIL TOUT FAIT N'EXISTE PAS** : ce qui manque est la conversion « phonèmes anglais → **graphie française** », et c'est **LA FORMULE**. Prototype écrit et mesuré : **une table de ~50 lignes + 2 leviers globaux** (`u_bref`, `fin_ing`) → **aucun cas par cas**. La boucle tourne : nom → phonèmes anglais (la cible) → graphie automatique → re-phonémisée en français → **score de proximité** (Levenshtein sur les phonèmes, voyelle/voyelle moins coûteux que consonne/consonne).
  **(3) RÉSULTAT DU SOIR (16 noms)** : la formule **bat la lecture française actuelle sur 7 noms**, égale sur 3 — **ce n'est donc pas encore gagné, et c'est écrit noir sur blanc**. Deux choses comptent : elle **donne raison à l'oreille de Laurent sur « Jake »** (formule 90 % contre 100 % pour la lecture actuelle → **ne pas y toucher**), signe que **le score peut être étalonné** ; et **deux bugs de la formule ont été trouvés PAR la mesure** (des symboles d'anglais américain recopiés tels quels → « Dockerty » à **23 %**, corrigé à **78 %** ; puis les consonnes « qui s'écrivent pareil » perdues). **Le score reste INDICATIF : il n'est pas étalonné, et c'est l'oreille qui l'étalonnera.**
  **(4) LA TROUVAILLE QUI CHANGE TOUT — UN DÉTECTEUR GRATUIT** : lu en français, espeak-ng **bascule TOUT SEUL en anglais** sur les noms qu'il reconnaît (marque `(en)` dans sa sortie — le même mécanisme que le défaut établi le 20/09/2026). C'est un **détecteur automatique** de « ce nom est anglais », **gratuit, instantané, et il marche par livre** : c'est lui qui décidera QUELS noms la formule touche, au lieu d'une liste à tenir à la main.
  **(5) LA LIMITE HONNÊTE** : le phonétiseur mesure la lecture **idéale**, pas ce que fait **Qwen** (autre moteur : espeak sort « Harry Dunning » à **96 %** parce qu'il le lit **en anglais**, alors que Qwen dit « Dinning »). Le juge reste donc **l'audio de Qwen + l'oreille**.
  **(6) UN PIÈGE À NE PAS OUBLIER** : espeak-ng **garde un ÉTAT entre les appels** — en mélangeant anglais et français dans la même session, il ne rendait plus que « h » sur « Harry Dunning » (graphie vide, essai qui tombe). D'où **un moteur propre à chaque appel** et un **garde-fou de stabilité** vérifié avant chaque mesure.
  **CE QUE ÇA PROMET POUR LA SUITE** : détecteur + formule + tri automatique → Laurent **ne juge plus que les cas douteux** (les 1-2 meilleurs candidats par nom) au lieu de tout un livre. L'étape naturelle qui suit est la **CALIBRATION** : ses verdicts du **lot 2** (Deke, Dunning — déjà fabriqué) **fixent les leviers de la formule, une fois pour toutes**.
  **🚀 LE PREMIER LOT AUTOMATIQUE EST FABRIQUÉ (16/10/2026, sur son « Let's go ! »).** `test_voix/ecouter_noms_got_auto.py` + lanceur **`ECOUTER_LES_NOMS_ANGLAIS_AUTO.bat`** — lot du soir : **13 noms, 39 fichiers**, `test_voix/ecoute_noms_got_auto_20261016-1752/`, moteur **sur la carte**. Les **13 noms les plus bavards du *Trône de Fer***, **avec LEUR voix du casting** (*Eddard Stark* 968 répliques, *Robert Baratheon*, *Catelyn Stark*, *Tyrion Lannister*, *Jon Snow*, *Petyr Baelish*, *Arya Stark*, *Sansa Stark*, *Jaime Lannister*, *Cersei Lannister*, *Daenerys Targaryen*, *Sandor Clegane*), **plus le TÉMOIN « Jake Epping »** — dont l'oreille a déjà dit qu'il était bien lu, donc **si la formule le change, c'est qu'elle a un défaut**. **Aucune graphie écrite à la main** : elles sortent de la formule, calculée **hors ligne en quelques secondes** (le lot ne coûte rien à la machine ni en API). Trois fichiers par nom, **même phrase** : `1_CIBLE_anglaise` (une **vraie voix anglaise** — le repère), `2_FRANCAIS` (tel que le livre l'écrit) et `3_ANGLAIS` (la graphie de la formule) ; **Laurent répond, nom par nom : mieux en français, mieux en anglais, pareil, ou ni l'un ni l'autre.** *Premiers indices chiffrés, à confronter à son oreille* : la formule **bat** la lecture actuelle sur *Catelyn* (**80 %** contre 72 %), *Jaime* (78/76), *Cersei* (74/72) et *Eddard* (76/72) ; elle **perd** sur *Sandor* (73/82), *Sansa* (71/80), *Robert* (**59/80**), *Daenerys* (71/78), *Jon Snow* (69/77) et *Petyr* (76/80) ; et elle **touche au témoin** (90 contre 100) — ce qui est déjà une information : **sur les noms que le moteur sait déjà dire, la formule ne doit RIEN toucher.** ⚠️ **Le score n'est PAS l'oreille** : il sert à trier et à s'étalonner, jamais à trancher. **Ce qui reste : son verdict, nom par nom.** *Détail utile* : la formule est **répétable** (deux processus séparés donnent la même graphie — vérifié sur « Jaime Lannister » après une fausse alerte due à l'affichage de la console). L'outil **réutilise** la formule et les outils du banc précédent (`ecouter_prenoms_22_11_63.py`) : **aucune divergence possible**.
  **🎧 ET LE CONFORT D'ÉCOUTE, RÉPARÉ LE MÊME JOUR (16/10/2026) — à retenir, c'est une leçon.** Retour de Laurent, mot pour mot : « *Alors tu me donnes des chemins de fichiers .py, mais je n'ai pas les liens pour les écouter* ». Le reproche est juste et la cause est claire : **le lot avait été fabriqué en tâche de fond, donc RIEN ne s'était ouvert chez lui**, et **39 fichiers à cliquer** pour comparer trois prises d'un même nom, c'est pénible. **Correctif livré** : `test_voix/_grouper_un_lot.py` + lanceur **`OUVRIR_UN_LOT_POUR_ECOUTER.bat`** (double-clic = **le dernier lot** ; **glisser-déposer** d'un dossier de lot = celui-là) → il **recolle les prises de chaque nom en UN fichier** (0,70 s de silence entre elles, le nom du fichier **redit l'ordre** : `01_Eddard Stark__CIBLE-ANGLAISE-FRANCAIS-ANGLAIS.wav`), écrit dans `POUR_ECOUTER/` avec **A_LIRE.txt** (quoi écouter, quoi répondre) et **00_ECOUTER_DANS_L_ORDRE.m3u** (tout le lot d'affilée dans VLC/Media Player), puis **ouvre le dossier et la notice**. *Deux défauts trouvés et corrigés au passage, tous les deux de Cline* : le libellé disait « ANGLAISE… » au lieu de « CIBLE-ANGLAISE… », et le nettoyage de ses propres fichiers ne fonctionnait pas (le motif était trop strict) → l'outil considère désormais `POUR_ECOUTER` comme **son** dossier et le refait à chaque passage (les **prises d'origine ne sont jamais touchées**). **LA LEÇON, POUR LES PROCHAINES FOIS** : un lot fabriqué **en tâche de fond** doit **finir par ouvrir le dossier** — c'est exactement ce que fait un lanceur double-clic, et c'est ce qui manquait ici.
  **🏁 LE VERDICT QUI SIMPLIFIE TOUT (16/10/2026, l'oreille de Laurent sur le lot automatique du Trône de Fer).** Ses mots : « *C'est à chaque fois 2_FRANCAIS — le nom tel que le livre l'écrit — qui est le meilleur. C'est l'Anglais lu à la Française. C'est étrange parce que les noms comme « Jaime » étaient prononcés « j'aime » au lieu de « Jèmy ». Maintenant c'est parfait si c'est lu « Jèmy ». »*
  → **SUR LES 12 NOMS DU TRÔNE DE FER, RIEN À CORRIGER** : le moteur en service (**Qwen**) lit **déjà** les noms anglais « à la française », et **c'est ce que Laurent préfère** ; la graphie de la formule **n'a jamais gagné**. Le témoin (*Jake Epping*) disait déjà la même chose le même jour — **la formule a donc « raison de ne pas exister » là où le moteur réussit**.
  **ET LA CAUSE EST MESURÉE, PAS SUPPOSÉE** : le phonétiseur **ne peut pas modéliser Qwen**, et il est même **moins bon que lui**. Preuve du 16/10/2026 — *Jaime Lannister* : espeak-ng lu en français sort **`ʒɛm`** (« j'aime », **le mot français !**) alors que **Qwen dit « Jèmy »**, que Laurent trouve parfait. Idem *Jon Snow* (espeak : `ʒɔ̃`, un « John » français) et *Robert Baratheon* (espeak : « Robère » français + « Baratheon » anglais). **Conséquence** : le score de la formule compare deux lectures qui **ne sont pas celles du moteur** → il sert à **trier**, pas à juger, et ce **n'est pas** un détecteur de défauts (il donnait « Harry Dunning » à **96 %** alors que Qwen dit « Dinning »).
  **CE QUI CHANGE POUR LA SUITE** : (1) **la table « à l'anglaise » n'est PAS nécessaire pour le moteur en service** — on la garde **en réserve** (pour les rares ratés, et pour Kokoro/Piper si un jour on y revient) ; (2) **le problème n'est plus « comment écrire les noms » mais « quels noms le moteur rate »** — le seul raté connu est **« Dunning » → « Dinning »** (22/11/63), auquel s'ajoutent les **8 noms du lot 1 jamais écoutés** et le **prénom de Deke** (« Dîke ») ; (3) **le dépistage devient le bon outil** : au lieu de comparer **3 prises pour 100 noms**, on fait écouter **la lecture telle quelle, une seule fois, sur les noms les plus fréquents du livre** (un seul fichier, tout à la suite, numéroté) — Laurent ne signale que les **numéros qui sonnent mal**, et **on ne corrige que ceux-là**. Le verdict est gardé mot pour mot dans le dossier du lot (`VERDICTS_DE_LAURENT.txt`).
  **🔧 AU PASSAGE : UN TEST QUI ÉTAIT ROUGE DEPUIS LE 03/10/2026, RÉPARÉ LE 16/10/2026.** La batterie maison annonçait **1 échec** — `test_prononciation_kokoro.py`, au contrôle « *aucun autre fichier ne l appelle* » — parce que `modules/nombres.py` (arrivé le **03/10/2026**) **définit sa PROPRE fonction `pour_lecture`** (les nombres en lettres) et que le contrôle cherchait le **mot** `pour_lecture` au lieu de l'**appel à la table de prononciation**. Simple **homonymie**, donc faux positif : **le test était rouge depuis le 03/10**, et un test rouge ne dit plus rien (il cache les vrais). Corrigé : le contrôle exige désormais le motif `...prononciation.pour_lecture(`, donc un **vrai** appel reste attrapé. Batterie relancée : **TOUT EST OK**. *À retenir : un contrôle qui cherche un NOM au lieu d'un APPEL finit par crier au loup.*

- [x] **🔌 EDGE TTS EST BLOQUE PAR MICROSOFT (13/10/2026) — REPARE LE 16/10/2026 par la mise a jour 7.3.1.** *Ce que Laurent a vu* : en ecoutant le **Chevalier Errant**, la **narration n'etait pas lue** (des passages entiers sautes) alors que les **repliques sortaient** — il a cru que le chantier du narrateur par chapitre etait en cause. *La cause, prouvee* : la voix du narrateur de ce livre etait **`fr-CH-ArianeNeural`**, une voix **Edge**, et son journal montrait `edge_tts` -> **`WSServerHandshakeError: 403`**. Un **test direct** a confirme le 403 sur la version installee (**7.2.8**). Microsoft a **durci son jeton** `Sec-MS-GEC` : c'est exactement ce que corrige **`edge-tts` 7.3.0 (13/10/2026)** — « add Sec-MS-GEC v2 token support » —, et **7.3.1** ajoute « Fix locale-dependent server date parsing » (le jeton depend de la date, et son format dependait de la LANGUE du systeme : d'ou la panne en francais). *La portee, mesuree* : **8 livres** ont un narrateur Edge (tomes 1, 2, 5 et 6 de Monte-Cristo, *Dialogues desaccordes*, *Notre-Dame de Paris*, *Lazarille de Tormes*, *Le Chevalier Errant*) -> **leur narration etait muette depuis le 13/10**, sans que rien ne le dise. *Le correctif* : `python -m pip install --upgrade edge-tts` (**7.2.8 -> 7.3.1**, accord de Laurent), **redemarrer NIMM ePub** (le serveur garde la bibliotheque en memoire), puis un **test direct** qui a rendu **29 morceaux audio** (20 880 octets) au lieu du 403. *Depannage immediat applique au passage* : le narrateur du **Chevalier Errant** a ete mis sur **la voix de Dunk** (`qwen:1406_1028_000009-0003`, une voix **Qwen locale**) — c'est **sa voix de personnage**, donc la narration et ses dialogues ne font qu'un, comme la regle « une seule voix » le demande.
  **⚠️ CE QUI RESTE, ET C'EST UN VRAI DEFAUT** : quand une synthese echoue, le lecteur **saute en silence** — aucune phrase, **aucun message**. C'est ce qui a fait croire a une panne du chantier POV. Il faut que le lecteur **DISENT** qu'un moteur refuse (le lecteur a deja `_ttsFatalError` et le message « pas de reseau » : la place existe), et il faudrait un **garde-fou au lancement** : une voix de narrateur dont le moteur est injoignable (Edge bloque, service eteint) devrait etre annoncee AVANT que l'auditeur ne decouvre des trous. **Non fait.**
- [ ] **🎭 LE NARRATEUR D'UN CHAPITRE EST LE PERSONNAGE DU CHAPITRE (*Le Trône de Fer*) — chantier ouvert le 15/10/2026 ; la CARTE DES POV est livrée (étape 1).** Demande de Laurent, mot pour mot : « *Je vais me lancer dans l'écoute de "Game of Thrones". Il y a un style d'écriture auquel je n'ai pas pensé avant […] tous les chapitres sont organisés comme ça, c'est une personne qui "raconte" tout le long du chapitre. Du coup, 1 narrateur n'a pas trop de sens ici, il faudrait que le narrateur du chapitre soit le personnage du chapitre. Et changer de narrateur pour chaque chapitre, avec la voix de son personnage.* » Il apportait un topo de Gemini (troisième personne à focalisation interne, détection du POV au début du chapitre, repli sur le narrateur socle pour les prologues et les titres non reconnus).
  **⭐ DÉCISION DE LAURENT, 15/10/2026 (elle clôt un débat)** : **une seule voix, la même, pour la narration ET pour le dialogue du personnage qui raconte**. Ses mots : « *J'ai un peu écouté un livre où le narrateur a aussi du dialogue, ça n'est pas nécessaire de faire varier la voix. J'ai essayé, le rendu n'est pas aussi bon que lorsque le narrateur raconte ou parle. On fait bien la distinction entre du dialogue et de la narration.* » → la variante « **narrateur teinté** » (mélange de timbres) est **écartée**, et le banc d'écoute A/B devient inutile : ses essais sur *Shantaram* (narrateur légèrement différencié) avaient déjà tranché. À retenir pour de bon : **la distinction dialogue / narration se fait par l'ATTRIBUTION des phrases, pas par le timbre.**
  **⚠️ DEUX CORRECTIONS AU TOPO DE GEMINI** (vérifiées dans le code, pas supposées) : **(1)** son dictionnaire de POV codé en dur est inutile **et faux ici** — ses entrées sont anglaises (`NED`, `CAT`) alors que les tomes français portent `EDDARD`, `CATELYN` ; chez nous le rapprochement se fait avec **le casting du livre**, qui existe déjà (`voices`, `cast_fiche`, `character_aliases`) et qui est **partagé entre les tomes** par `books.saga`. **(2)** son « Approche B » (mélange de **vecteurs Kokoro**) ne s'applique plus : Kokoro est débranché des menus depuis le 29/09, et le moteur en service (`qwentts.cpp`, Qwen3-TTS) **clone une voix à partir d'un extrait audio** — il n'y a pas de vecteur de timbre à additionner.
  **📐 MESURE DU 15/10/2026 — les 15 tomes français, 404 chapitres** (outil `_voir_pov_chapitres.py`, lecture seule ; rapport détaillé `test_voix/sortie_pov_chapitres.txt`) :
  - **tomes 01 → 09 : le PRÉNOM EST LE TITRE** du chapitre (`BRAN`, `CATELYN`, `EDDARD`, `ARYA`, `SANSA`, `TYRION`, `JON`, `DAENERYS`, puis `THEON`, `DAVOS`, `JAIME`, `SAMWELL`) — **19 à 37 chapitres reconnus par tome** ;
  - **tomes 10 → 12 : mélange** de prénoms et de **surnoms** (`LE PROPHÈTE`, `LE CAPITAINE DES GARDES`, `LA FILLE DE LA SEICHE`, `LE NOYÉ`, `LE RAVISSEUR`, `LE FAISEUR DE REINES`) → un surnom **ne se devine pas** : à relier à la main ;
  - **tomes 13 → 15 : le titre est « Chapitre N », mais le PRÉNOM OUVRE LE TEXTE** (`Tyrion Il passa tout le détroit à boire.`) — **22** chapitres reconnus au tome 13, **17** au 14, **12** au 15. On y trouve aussi de vrais POV **décrits** (`Le lord perdu` = Jon Connington, `Le domestique du marchand` = Quentyn) et **un surnom** : **`SCHLINGUE` = Reek / Theon** (2 chapitres au tome 13, 1 au tome 14) ;
  - **tome 00 « Le Chevalier Errant »** (déjà importé, livre 35, saga « Trone de fer ») : **aucun nom nulle part**, POV unique (**Dunk**, 1 144 répliques) → se règle **à la main**, pas par détection ;
  - chaque tome commence par **3 à 5 « chapitres » de bruit** (page de garde, liste des personnages, prélu/résumé, remerciements) : la carte les montre, pour qu'ils ne passent jamais pour une scène.
  **✅ LIVRÉ (étape 1, la carte seule)** : `test_voix/_voir_pov_chapitres.py` + lanceur double-clic **`VOIR_LES_POV_DES_CHAPITRES.bat`**, référencés dans `test_voix/LIRE_MOI.md`. Il lit les chapitres avec le **vrai parseur du lecteur**, classe chaque titre (POV par le titre / POV par la première ligne / titre générique), **croise avec le casting** quand le livre est déjà dans la bibliothèque, et écrit un rapport chapitre par chapitre. **Lecture seule : aucune base touchée, aucun moteur à allumer, rien de facturé.** Deux pièges trouvés et corrigés le jour même : les paragraphes du **tome 13 sont séparés par des `\r`** (donc « la première ligne » était le chapitre entier → **26 chapitres muets** avant correction), et la **page de l'auteur** (« George R.R. Martin ») passait pour un POV ; les **initiales** et le **dialogue en tête de chapitre** sont désormais écartés.
  **✅ ÉTAPES 2 ET 3 LIVRÉES le 15/10/2026 (la même journée)** :
  - **`modules/pov.py` (fichier neuf) porte LA RÈGLE, écrite une seule fois** : normalisation, détection par le titre puis par la première ligne, rapprochement avec le casting (alias compris), carte d'un livre. `main.py` **et** l'outil de l'atelier l'**importent tous les deux** ; l'outil a été vidé de sa copie, et son rapport est **identique au caractère près** avant/après (1 065 lignes — preuve de non-régression).
  - **`GET /api/books/{id}/pov`** : la carte des POV d'un livre (`{chapitre: {nom, voice_id, pitch, rate}}`), calculée à la demande, **sans cache** (donc jamais périmée par un re-cast) et **sans aucune écriture** ; elle ne renvoie rien si le livre n'est pas casté. **`PUT /api/books/{id}/narrateur_par_chapitre`** : le réglage, **par livre**, frère de celui des incises — vérifié pour de vrai (la valeur passe à 1 puis revient à 0, test fait sur une **copie** de la base).
  - **`books.narrateur_par_chapitre`** : colonne ajoutée **au démarrage du serveur** (elle apparaîtra au prochain lancement de NIMM ePub), **défaut 0** → aucun livre déjà casté ne change (vérifié après migration : **0 livre** à 1).
  - **La page** : bouton **« 📖 Narrateur : unique / 🎭 Narrateur : par chapitre »** dans la barre du lecteur (même motif que « Incises ») ; la carte n'est demandée **QUE si le réglage est allumé** ; et **un seul point de passage** est modifié — `_voixDuNarrateur()` — d'où suivent la narration, les incises confiées au narrateur, le repli des petits rôles, l'aperçu d'un personnage sans voix et le panneau « Voir la voix ». **Sans la carte, la lecture est exactement celle d'avant** : le repli est le menu du haut.
  - **Deux tests de la page ont signalé la modification** (`test_vitesse_personnage.js`, `test_voix_phrase.js`) : ils **extraient** `_voixDuNarrateur` du fichier réel et l'évaluent hors navigateur, donc ils ne connaissaient pas les nouvelles variables. Rétabli par la convention maison du **`typeof`** (celle de `loadChapter`) : les deux repassent, et la suite complète ne laisse que l'échec **antérieur et sans rapport** de `test_prononciation_kokoro.py` (`modules/nombres.py` appelle la table de prononciation, le test date d'avant — item à part).
  **CE QUI RESTE** : **(1)** **l'écoute de Laurent** — le réglage est éteint par défaut, il n'a donc rien à craindre pour ses livres actuels ; **(2)** les cas à la main : tome 00 (narrateur = Dunk) et les surnoms des tomes 10 à 15 ; **(3)** ✅ **FAIT le 15/10/2026** : le panneau « Voir la voix » s'aligne sur ce qu'on **ENTEND** — sur une narration de chapitre POV, la liste des voix change **celle du personnage qui raconte** (décision de Laurent : « ce que tu changes, c'est ce que tu entends »), le libellé le **DIT** (« Changer la voix de Bran, qui raconte ce chapitre : sa voix sert à la narration et à ses dialogues »), et la **porte vers le casting** s'affiche enfin sur ces phrases (elle était cachée pour la narration) en visant ce personnage. Une **fonction unique**, `_cibleDeLaPhrase()`, décide de la cible — le panneau, l'aperçu ▶, la porte et la lecture suivent la même règle. Deux contrôles de `test_voix_phrase.js` ont été **mis à jour** (ils vérifiaient que le bouton était caché pour la narration), et le contrôle de la cible est ajouté ; **(4)** ✅ **FAIT le 15/10/2026** : le sujet est écrit dans `ARCHITECTURE.md` (« 🎭 Le narrateur d'un chapitre est le personnage qui raconte — 15/10/2026 »), sommaire et plan du dossier compris (`modules/pov.py`, plus `nombres.py` et `diagnostic.py`, que le plan avait **oubliés depuis le 03/10**) ; la **vérification des faits** est repassée de **7 écarts à 0**, et l'audit ne signale **aucune** alerte venue de ce chantier (l'alerte sur les voix génériques venait d'un **contrôle périmé** : il cherchait `piper:upmc` en dur, alors que les génériques sont chez Qwen depuis le 01/10 — le contrôle a été corrigé) ; deux surprises du filet, à retenir : un **cache-busting oublié** (`?v=` monté à `20261015-1` — sans lui, la page aurait servi l'ancien `app.js` et **le bouton n'apparaîtrait jamais**), et la version du cache citée dans un autre sujet (23 → **25**, la valeur du code). **Une seule valeur de `?v=` pour toute la page**, c'est la règle ; **(5)** ✅ **FAIT le 15/10/2026 — la TABLE DES SURNOMS est livrée.** `pov_surnoms` (table neuve, **vide au départ**) relie un **surnom de chapitre** au **personnage du casting** qui raconte : `portee` = `saga:…` quand le livre a une saga (les tomes partagent leur casting : **une ligne sert les 15 tomes**), `livre:…` sinon ; `source` dit d'où vient la ligne et `preuve` la garde. Sa définition vit dans `modules/pov.py` (`creer_table_surnoms`), appelée par `init_db()` **et** par l'outil — **une seule définition, donc aucune dérive** ; la carte la lit **avec les alias**, donc tout le reste suit (repli, `sans_voix`, outils). L'**outil** `test_voix/_proposer_surnoms_pov.py` (double-clic **`PROPOSER_LES_SURNOMS.bat`**) propose et écrit : **le texte d'abord** (au-dessus de **3 mentions** du nom dans le chapitre, c'est **prouvé**), les **pistes** ensuite (jamais appliquées seules), le LLM en dernier recours. Il **n'écrit rien** sans `--ecrire "SURNOM=Personnage"`, **refuse** un personnage absent du casting, fait une **copie datée** de la base et **relit**. *Vérifié pour de vrai* : une ligne écrite pour le livre 35 est allée à la portée **`saga:Trone de fer`**, la carte l'a vue, puis la ligne de test a été supprimée. ⚠️ **Deux limites mesurées** : (a) un **titre muet** (« Chapitre N », le cas du **Chevalier Errant**) n'a **aucun candidat** à rattacher — ce livre se règle par le **menu du narrateur** (la voix de **Dunk**, prouvé à **211 / 170 / 209 / 175 mentions**) ; (b) la table ne devine rien : **`SCHLINGUE` ne s'appuie sur rien** dans son chapitre (« Theon » **une seule** mention) et devra donc être écrit **à la main** — c'est prévu. **Ce qui reste pour la remplir** : les tomes du Trône de Fer **ne sont pas encore importés ni castés**, et un surnom doit pointer sur un personnage **du casting** : la table se remplira donc **au premier tome casté**. L'outil est prêt, et ses pistes sur les tomes non castés sont déjà justes (`BRAN` → Bran **31** mentions, `CATELYN` → Catelyn **18**, `ARYA` → Arya **16**).
  **🔎 LA VERIFICATION, FAITE LE 15/10/2026 — 29 surnoms, 27 nets.** Laurent a demande de controler la liste. Elle est **longue** parce qu'elle liste tous les chapitres d'un livre **pas encore caste** : les **PRENOMS** (`BRAN`, `CATELYN`…) seront reconnus **tout seuls** au casting — pour eux, **rien a ecrire**. L'outil range desormais sa sortie en **trois familles** (les **surnoms** en detail, les **prenoms** COMPTES, les **titres muets** COMPTES), ce qui ramene l'ecran de ~700 a **291 lignes**. Le document **`test_voix/POV_VERIFIES_Le_Trone_de_Fer.md`** porte la **verification croisee** : la **mesure dans le chapitre** (preuve interne, gratuite, reproductible) **et** la liste officielle des POV d'AFFC sur **Wikipedia FR** — d'ou **11 confirmations a la source** et un departage utile : **`LE NOYE` = Aeron Greyjoy**, et non Balon, parce que Wikipedia donne **2 chapitres** a Aeron et **2** a Victarion (qui prend « Le Capitaine de fer » et « Le Ravisseur »), et que le « pretre noye », c'est Aeron. **27 des 29 sont nets** (mesures de 20 a 55 mentions du nom dans le chapitre). Les **deux** qui restent : **`SCHLINGUE`** (le texte ne nomme **jamais** « Theon » — c'est le suspense du livre, et le cas d'ecole de la table) et **`LA LAIDERONNE`** (mesure faible : la lecture le dit, ce n'est pas prouve). **Deux acquis techniques du jour, mesures** : (a) la reconnaissance d'un **TITRE DESCRIPTIF** (`surnom_du_debut`) — **5** chapitres des tomes 13 a 15, tous de **vrais POV**, qui ne pouvaient **jamais** etre relies sans elle (la table a besoin d'un **candidat** : un titre comme « Le lord perdu » n'en produisait aucun) ; (b) la borne des titres ouverte de **4 a 5 mots** (30 a 34 caracteres) : **deux** titres de plus sur 404 chapitres, et ce sont **deux vrais POV** (`LA FILLE DE LA SEICHE` = Asha Greyjoy, `LA PRINCESSE EN LA TOUR` = Arianne Martell). Un faux positif ecarte au passage (« Une argutie », une note de l'auteur, desormais dans les titres generiques). **Ce qui reste** : la table se remplit **au premier tome caste** (l'outil est pret et refuse un personnage absent du casting).
  **🔍 AUDIT DE CLAUDE.AI (15/10/2026) : UN DÉFAUT RÉEL, CORRIGÉ LE JOUR MÊME.** Son mot pour mot : « *la voix de la narration ne suit pas quand tu changes la voix du personnage* ». C'est **exact** : les répliques lisaient le casting **en direct**, mais la narration lisait une **copie** de la carte prise à l'ouverture du livre — donc changer la voix de Catelyn s'entendait tout de suite dans ses répliques et **pas** dans la narration de ses chapitres, jusqu'à ce qu'on rouvre le livre. **Deux voix pour la même personne**, en contradiction directe avec la décision du matin. **Corrigé** : la carte ne porte plus que **QUI raconte** (`nom`, `source`) et `_voixDuNarrateur()` relit la voix, la hauteur et la vitesse dans le **casting**, à chaque phrase, exactement comme `_voiceForSentence` — un seul chemin, une seule voix. Le module et l'API suivent (`carte_pour_api` ne renvoie plus la voix ; `sans_voix_pour_api` apparaît).
  **Ses deux limites, traitées aussi** : **(1)** un POV **reconnu mais sans voix au casting** (personnage qui ne parle jamais dans le livre) est lu par le narrateur du livre — c'est une **limite, pas une panne**, donc le lecteur le **DIT** maintenant sous les menus (« ⚠️ N noms de chapitre sans voix au casting (…) : ces chapitres sont lus par le narrateur du livre — relie-les au casting »). **(2)** la **frontière entre deux chapitres** : vérifiée dans le code (`_currentChapter = index` est posé **avant** `_startTTS()`, et l'enchaînement passe bien par `loadChapter`), et **désormais sous test**.
  **✅ DEUX TESTS LIVRÉS, QUI VERROUILLENT TOUT ÇA** : `test_voix/test_voix_narrateur_chapitre.js` (**24 contrôles**, code **extrait du vrai** `app.js` : éteint/allumé, la voix qui **suit le casting en direct** — le défaut de l'audit —, la **première unité** de la playlist après une **bascule de chapitre**, l'ordre du câblage, les deux replis) et `test_voix/test_pov_carte.py` (**28 contrôles**, base SQLite **en mémoire** : la règle de reconnaissance, les alias, l'homonymie tranchée par **le plus bavard**, le piège des **retours chariots** du tome 13, et surtout **« la carte ne porte que qui raconte »**). Le test Python est **inscrit dans la liste** de `lancer_tous_les_tests.py` (sinon il ne tournerait **jamais** — l'erreur que ce BACKLOG signale déjà pour un autre test), le test JS est ramassé automatiquement ; les deux sont référencés dans `test_voix/LIRE_MOI.md`.
  ⚠️ **Leçon retenue, à ne pas reperdre** : une **carte** (ou un cache, une copie) qui transporte un **réglage** le **fige**. On y met un **fait** (« qui raconte ce chapitre »), jamais une **valeur qui peut changer** (« quelle voix ») — sinon la valeur périmée se retrouve à côté de la valeur fraîche, et la contradiction s'entend.
  **À savoir avant d'écouter** : quand le réglage est allumé, le menu « voix du narrateur » ne sert plus qu'aux **prologues, pages de garde et surnoms non reliés** ; et la **première phrase d'une voix Qwen coûte ~9,5 s** — le préchargement l'absorbe, mais un tome utiliserait jusqu'à ~10 voix de narration au lieu d'une. **Le vrai filtre, ce sera le CASTING** : les noms lus dans le texte ne sont fiables qu'une fois confrontés aux personnages déjà castés. **Pour les SURNOMS** (`SCHLINGUE`, `Le lord perdu`…), la mécanique existe déjà et sa mesure du 15/10 est consignée à l'**item 6** de « 🟠 Priorité 2 — Voix & casting » : le modèle **propose**, la table `character_aliases` reçoit, le **✂ détache** — jamais rien d'appliqué sans validation.

- [ ] **🪶 Les blancs de lecture : le moteur en service n'a aucune marge — moteurs plus légers à l'étude — chantier ouvert le 30/09/2026.** Retour de Laurent, mot pour mot : « la qualité est très bonne mais il y a beaucoup de blancs encore et parfois carrément la lecture s'arrête complètement, donc on doit être à la limite de mon processeur […] un modèle encore plus léger si ça existe et sinon il va falloir se tourner vers autre chose […] je ne cherche pas une qualité exceptionnelle, la qualité Kokoro convient tout à fait dans la mesure où j'aurais des voix françaises correctes, parce que uniquement des voix avec accent, ça ne va pas. »
  *La cause est un chiffre, déjà mesuré* : le moteur en service (`qwentts.cpp`, Qwen3-TTS 0.6B en **Q4_K_M**) tourne à **×1,04 à ×1,20 le temps réel** sur 6 cœurs (banc du 29/09), et le lecteur lui demande d'avancer sur une **fenêtre de 5 000 caractères** (≈ 5-6 min d'audio) avec **2 requêtes en parallèle** (`frontend/app.js`, `PREFETCH_CONCURRENCY`, `PREFETCH_MAX_AHEAD_CHARS`) : avec 4 % de marge, **toute** sollicitation du PC se paie en blancs. Ce n'est donc pas un réglage à trouver, c'est une marge qu'il faut.
  *Côté Qwen, il n'y a rien à prendre* : 0.6B est **le plus petit modèle de la famille** (il existe 0.6B et 1.7B, pas en dessous) ; un quant plus bas (Q3) ne gagnerait que ~15-20 %, ce qui ne sort pas de la zone des blancs (et n'a pas été mesuré : à ne pas annoncer comme acquis).
  *Piste n°1, la plus prometteuse — et elle est déjà chez nous* : **Pocket TTS** (Kyutai, **clonage**, français, processeur) tourne aujourd'hui en `french_24l` (**672 Mo**, 336 M paramètres, **×1,2** le temps réel mesuré le 20/09) alors que Kyutai publie un **français LÉGER `french` : 6 couches, 219 Mo** (vérifié le 30/09 sur le dépôt `kyutai/pocket-tts` et dans la config officielle du paquet 3.3.0 ; les variantes 24 couches sont annoncées « plus belles mais plus lentes »). Notre paquet installé (**3.1.0**) refuse `language='french'` (« for technical reasons, only a larger 24-layer model is available »), **mais il accepte un chemin de configuration local** : d'où le fichier neuf **`pocket_tts_service/configs/french_leger.yaml`** (écrit le 30/09, **vérifié chargé par le paquet** : 6 couches, poids et tokenizer du français léger, révisions figées). Les **28 voix françaises déjà clonées** de l'atelier servent telles quelles : rien à reconvertir.
  *L'outil est prêt, il ne manque que l'oreille* : **`test_voix/LANCER_MESURE_DEBIT_POCKET.bat`** (banc `_mesurer_debit_pocket.py`) fait dire les **mêmes phrases réelles de livre** qu'au banc du Qwen (livre 28, chapitre 20 — donc comparable au ×1,04), dans les conditions du service (4 cœurs, température 0,3, `max_tokens 200`), au modèle **A = 24 couches** et au modèle **B = 6 couches**, mesure le **× le temps réel** de chacun (moyenne, le plus lent, le plus rapide) et pose les WAV **côte à côte pour l'oreille**. ⚠️ **Le modèle B se télécharge au premier passage (219 Mo**, cache Hugging Face — le 24 couches y est déjà ; rien n'est installé ailleurs) ; 3 à 6 minutes en tout ; le service Pocket doit être éteint (le banc refuse sinon).
  *Essai de contrôle du 30/09/2026 (1 prise, lancé pour valider l'outil)* : le banc a fait tourner la **variante A** seule → **Pocket 24 couches = ×1,56 le temps réel** (×1,44 sur la phrase la plus lente, ×1,64 sur la plus rapide), à comparer au **×1,04 du Qwen** et au ×1,2 mesuré le 20/09 à 6 cœurs. Traduction : **le moteur Pocket déjà en service a 56 % de marge là où le Qwen en a 4 %** — et le modèle 6 couches doit faire mieux encore : c'est ce que le banc dira.
  *Ce qu'il faut faire, dans l'ordre* : (1) Laurent double-clique, écoute **A puis B, phrase par phrase** ; (2) lire le verdict de marge — **si le léger est à ×2,5 ou plus**, les blancs sont réglés par construction (et on le compare au Qwen ×1,04) ; (3) si l'oreille suit, **mettre le français léger en service** dans `pocket_tts_service/servir_pocket_tts.py` (copie datée obligatoire, `LANGUE`/config réglable) puis **banc d'écoute dans un chapitre** (un modèle ne se juge jamais sur des phrases isolées) ; (4) si la qualité du 6 couches ne suit pas, il reste : la **mise à jour du paquet** (`pocket-tts` 3.1.0 → **3.3.0**, où le léger est officiel — c'est une installation, donc à valider), le **Pocket int8** (`--quantize`, **+27 %** annoncé par l'atelier, **−48 % de mémoire**, exige `torchao` : dépendance à installer), ou l'**export ONNX int4** communautaire (222 Mo, `prasadvittaldev/pocket-tts-french-onnx-int4`, bâti sur `KevinAHM/pocket-tts-onnx-export`).
  *Veille du 30/09 sur les autres moteurs légers français avec clonage* (vérifiée sur le Hub, pour ne pas la refaire) : **NeuTTS Nano French** (`neuphonic/neutts-nano-french`, **228 M**, clonage, variantes **GGUF q4/q8** donc exploitables sur le processeur — **gated** et licence « other » à lire ; la chaîne NeuTTS existe déjà dans l'atelier) ; **Kokoro v1.0 n'a QU'UNE voix française** (`ff_siwis`, déjà au catalogue, notée 2★, et **pas de clonage** — donc « la qualité Kokoro en français » ne peut pas habiller un livre) ; **VibeVoice-Realtime-0.5B** = **anglais seulement** (écarté) ; **OmniVoice** (k2-fsa, multilingue, clonage) = **612 M paramètres et 3,2 Go** (pas léger).
  **🎧 RETOUR D'ÉCOUTE DE LAURENT (30/09/2026) — A préféré pour les voix, B pour les raccords.** Ses mots : « Le B est mieux dans la mesure où les raccords sont meilleurs. Mais A est de meilleure qualité. Le A a un problème de coupure/collage/raccord de phrases : soit il fait une pause au moment de la coupure, soit il répète 2 fois le même mot. Je crois que c'est le souci qu'on avait déjà remarqué. […] Qwen a 2 défauts : il est extrêmement lent, et il coupe trop souvent encore. Je suis prêt pour une journée de test sur Pocket, mais je commence à perdre espoir. Je dirais A, parce que les voix sont quand même meilleures, mais il faut réussir à coller les morceaux de phrases correctement. »
  **🔎 SON ÉCOUTE, PHRASE PAR PHRASE (30/09/2026)** — c'est cette liste qui a fait tomber la comparaison « A meilleur que B » : **A** (24 couches) : phrase 1 « première personne que j'ai… **l'ai** appelé fut… **Hélène** Dokerty » (un mot redit **et** le prénom **Ellen** lu « Hélène ») · phrase 2 « relativement bon, prosodie un peu monotone » · phrase 3 « pas fou, problèmes de prononciations ». **B** (6 couches) : phrase 1 « **beaucoup plus fluide** » · phrase 2 « …mais ne sachant, **mais ne sachant comment**… » (**répétition**) · phrase 3 « **bien** ». Bilan honnête : **3 défauts sur 3 pour A, 1 sur 3 pour B** — et **les deux modèles répètent des mots**, ce qui est le propre des moteurs génératifs, pas une faiblesse d'un modèle en particulier.
  *Ce que ça change dans la stratégie (écrit ici pour ne pas l'oublier)* : le moteur **n'est pas déterministe**, donc une répétition ou un trou n'appartient qu'à **une prise** — **re-tirer** est le remède naturel, et il faut alors choisir la bonne prise **sans oreille** : la piste essayée est le **débit de parole** (caractères par seconde, silences exclus) — voir plus bas, cette hypothèse a été **démentie** le même jour. *Mais la marge commande* : **B (×4,12)** peut se payer 2 tirages (×2,06) ou 3 (×1,37) ; **A (×1,40)** ne peut pas re-tirer à la volée (2 tirages = ×0,70, la zone des blancs) → **A + re-tirage = pré-génération obligatoire**, ou recousu seul. *Premier essai de tri automatique (banc du 30/09, 2 tirages sur B à 0,30)* : **le tirage multiple marche** — sur les 3 phrases, il y avait 3 prises propres sur 6, et chacune des 3 phrases a trouvé sa prise propre (phrase 1 : les DEUX tirages gardaient un silence de 0,52 et 0,60 s → il en faudrait un troisième, ou le recousu). ⚠️ **Hypothèse démentie le même jour** : on croyait qu'une **répétition rallonge** la prise, donc que le **débit de parole** la dénoncerait ; la prise où Laurent a entendu « mais ne sachant, mais ne sachant comment » a un débit **plus bas** (20,3 car./s) que ses camarades (23,4). Le débit dit la **variabilité** d'un tirage, pas la répétition : **aucune de nos mesures ne détecte les répétitions de façon fiable** — la vraie solution serait une **transcription automatique** du WAV pour le comparer au texte (piste à ouvrir, rien n'est installé). *Outil mis à jour le 30/09* : le banc de réglages compte les répétitions, affiche le **débit** par prise et la liste des « **tirages les plus sains** ». *Honnêteté technique* : les détecteurs de répétition de `_analyser_raccords_audio.py` **ne sont pas fiables** (ils ont raté la répétition de B phrase 2 et crié au loup sur B phrase 1) — les **trous**, eux, sont mesurés sans ambiguïté ; c'est dit dans le mode d'emploi.
  *Item à ouvrir un jour* : **les prénoms étrangers** (« Ellen » → « Hélène »). Le projet a déjà une table de prononciation pour Kokoro et Piper (`modules/prononciation.py`), mais **Pocket lit le texte tel quel** : il faudra soit une graphie française imposée dans le texte envoyé au moteur, soit une table par langue d'origine — à trancher avec Laurent, et à mesurer avant.
  **📊 LE BANC DE RÉGLAGES, RÉSULTATS (30/09/2026, 72 prises** — 2 modèles × 4 températures × 3 tirages × 3 phrases réelles, `test_voix/banc_reglages_pocket_20260930_1612/RAPPORT.txt`) :
  - **A (24 couches) fait des trous à TOUTES les températures.** Silence le plus long : **1,62 s** à 0,30, **1,74 s** à 0,50, **1,22 s** à 0,70, **1,18 s** à 0,90 ; prises fautives : **9/9, 8/9, 8/9, 8/9**. Sur 36 prises, **4 seulement** étaient propres. **La température ne répare donc PAS A** : c'est structurel, et le **recousu** (ou la pré-génération avec tirage multiple) reste obligatoire pour ce modèle.
  - **B (6 couches) devient presque impeccable à 0,70 et 0,90.** Silence le plus long : **0,90 s** à 0,30, 0,72 s à 0,50, **0,56 s à 0,70**, **0,58 s à 0,90** ; prises fautives : **7/9 à 0,30** (le réglage actuel du service !), 6/9 à 0,50, **2/9 à 0,70**, **1/9 à 0,90**. Autrement dit : **le réglage du service (0,30) est le PIRE pour B sur les vraies phrases**, et 0,70-0,90 en fait le moteur le plus propre qu'on ait mesuré (17 prises propres sur 18, avec ×4,12 de marge).
  - ⚠️ **Point de vigilance à lever AVANT de changer la température du service** : le 27/09, sur des **répliques courtes**, 0,70 donnait des mauvaises prises à **pic élevé** (12 à 40 %) que le garde-fou anti-« tic » (seuil 5 %) n'attrape plus — c'est la fin de phrase coupée et le « tic ». Les deux mesures ne portent pas sur les mêmes phrases : **essai lancé le 30/09** avec `_essais/_test_repliques_courtes_pocket.py` (« Non. », « Oui. », « Merci. », « dit-il. », « Attends-moi ici. » × 3 températures × 3 tirages, pic + dérapage mesurés, WAV à écouter dans `_essais/repliques_courtes_*`). **Tant que ce point n'est pas levé, on ne touche pas à la température du service.**
  - ✅ **POINT DE VIGILANCE LEVÉ le 30/09 (même journée, 45 prises)** : sur ces cinq répliques courtes, à **0,30 / 0,70 / 0,90**, trois tirages chacune → **0 alerte sur 45** : **aucun quasi-silence** (le « tic » n'est pas revenu), **aucune durée anormale** (1,1 à 1,7 s selon la réplique), pics normaux (33 à 72 %). *Réserve honnête* : **un seul essai, une seule voix** (Femme001), et le moteur **n'est pas déterministe** — ce n'est donc pas une garantie, mais **rien ne s'oppose à 0,70-0,90 sur les répliques courtes** dans cet échantillon. *Leçon d'outillage, gardée* : la première version du script annonçait « DÉRAPAGE » sur « Merci. » — un seuil **sans plancher** comptait le **coût fixe** d'une réplique (≈ 1,3 s, mesuré le 20/09 : « les phrases courtes ont un ratio proche de 1 ») comme un dérapage. Le **plancher de 3 s** du filet du service (`duree_max_derivee()`) a été repris, et le verdict est devenu propre. Un contrôle qui se trompe sur toutes les répliques courtes ne sert à rien.
  - 🎯 **CE QUE ÇA DONNE, en une ligne** : **le chemin le plus propre jamais mesuré est B (6 couches) à 0,70 + recousu à 0,45 s + 2 tirages** — marge ×4,12, presque toutes les prises saines, et un plafond de silence sous contrôle ; **A (24 couches) reste possible** (ses voix), mais avec **recousu obligatoire** et **pré-génération** pour se payer un second tirage.
  - ❌ **A (24 COUCHES) EST ÉLIMINÉ — écoute de Laurent, 30/09 au soir.** Son verdict, mot pour mot : « **Ce moteur fait n'importe quoi. Je suis pas là pour déboguer un moteur moi.** » Ce qu'il a entendu sur les 36 prises : des pauses **au milieu des mots** (« avec joie **l…** adresse de Sadie », sur les trois tirages à 0,30, 0,50 ET 0,70), des mots mangés, une **conjugaison cassée** (« sachant que **je… avait** pris » pour « j'avais »), des **mots inventés** (« m'astiger à », « m'arr »), et **à 0,90 : aucune phrase correcte**. Cela recoupe les trois autres mesures du jour (trous à toutes les températures, 4 prises propres sur 36, transcription automatique) : **ce n'est pas un réglage à trouver, c'est le modèle** (le français 24 couches est annoncé « aperçu » par Kyutai). *Décision* : **on ne débogue pas un modèle** — on **retient B (6 couches) à 0,70**, et **on ne demandera plus à Laurent d'écouter des séries de prises**.
  - 🤖 **Contrôle automatique par TRANSCRIPTION — la réponse au « je ne veux pas déboguer »** : `openai-whisper` est **déjà installé** dans le Python du projet (v20250625), le modèle `base` (139 Mo) est **déjà en cache** et **ffmpeg** est présent → **rien à installer**. Essai du 30/09 (`_essais/_essai_transcription_whisper.py`, 3 fichiers) : **0,8 à 1,4 s par prise**, et il **voit** les défauts entendus par Laurent (« que j'ai, **il y a** appelé » = l'insertion ; « avec joie **l… adresse** » = la pause dans « l'adresse »). ⚠️ **Mais il n'est pas fiable mot à mot sur les noms propres** (« Ellen Dockerty » → « Elendokerti », « d'ocerties ») : il repère des **anomalies** (mots ajoutés, hésitations, répétitions), il ne juge **pas** la prononciation. *Conséquence* : les prochaines prises seront **triées par machine** (transcription + trous mesurés) **avant** d'arriver à l'oreille de Laurent.
  - 🎧 **PROCHAINE ÉTAPE — une seule écoute, un seul fichier** : un banc « chapitre » qui fabrique **UN SEUL WAV** — 10 à 12 phrases réelles d'un chapitre, lues par **B (6 couches) à 0,70**, **recousu à 0,45 s**, avec les **pauses du lecteur** (300 ms entre phrases, 800 ms entre paragraphes) — les prises fautives étant **remplacées par machine** (transcription + trous) avant l'assemblage. Laurent écoute **un fichier, une fois**, et dit oui ou non. Si oui → **mise en service du français léger à 0,70** dans `pocket_tts_service/servir_pocket_tts.py` (avec sa validation), puis écoute finale dans l'application.
  - ✅ **LE BANC « CHAPITRE » EST FAIT ET A TOURNÉ (30/09/2026 au soir)** : `test_voix/LANCER_CHAPITRE_POCKET.bat` (+ `_banc_chapitre_pocket.py` et `_generer_chapitre_pocket.py`). Il a produit **UN WAV de 83 s** (12 phrases de Monte-Cristo, tome 4, chapitre « Le télégraphe »), lu par le **6 couches à 0,70**, chaque phrase **tirée deux fois**, la meilleure retenue par machine (trous mesurés + transcription Whisper), **recousue** à 0,45 s, avec les **pauses du lecteur**. *Sur 24 prises, les pires ont été écartées* (jusqu'à **6 trous** sur une prise) : les prises montées en ont 0 ou 1.
  - 🔎 **DEUX DÉCOUVERTES AU PASSAGE, à garder** : (1) **le lecteur envoie au moteur des morceaux trop longs** — son découpage va jusqu'à ~500 caractères, or **au-delà de ~350 ce moteur avale du texte** : la première version du banc l'a prouvé (une phrase de **355 caractères** est sortie en **22,1 s avec 6 trous**) ; le banc découpe donc maintenant à **200 caractères** aux virgules, et **c'est un vrai défaut à corriger dans le lecteur** (il vaut pour tous les moteurs lents) ; (2) **la transcription de Whisper est un indice bruité** — il écrit « Montecristos » pour « Monte-Cristo », « compte » pour « comte », donc le compteur d'« anomalies » mélange les défauts du moteur et ses propres erreurs. Le tri privilégie donc les **mots EN TROP** (une insertion = répétition ou hésitation, signe le plus sûr) et traite les **mots disparus** comme un indice plus faible. *Conséquence* : le « 0 parfaite sur 12 » du premier rapport est **trop sévère**, il faut lire le détail phrase par phrase, pas le compteur.
  - ⛔ **VERDICT DE LAURENT SUR CE FICHIER (30/09/2026 au soir) : « non c'est pas bon. Je dirais que 5 % du texte c'est un mot mâché, oublié, bégayé. Pocket n'est pas ce qu'il me faut. »** → **POCKET TTS EST ÉCARTÉ, DÉFINITIVEMENT, dans ses DEUX variantes** (24 couches et 6 couches). 5 % de mots abîmés sur un livre, c'est **une phrase sur vingt** à jeter : ce n'est pas une question de réglage. *Ce que ça clôt* : la piste « français léger à 0,70 » (`configs/french_leger.yaml`, le banc de réglages, le recousu, le banc chapitre) reste dans l'atelier comme **outillage et comme mesures**, mais **on ne la remet pas en service**. *Leçon de la journée, à garder* : les chiffres (×4,12 de marge, 17 prises saines sur 18, zéro trou après recousu) **ne suffisent pas** — **l'oreille a toujours le dernier mot**, et c'est elle qui a raison.
  - 🧭 **CE QUI RESTE APRÈS CE VERDICT — il y a une évidence** : **le seul moteur qui a passé l'oreille de Laurent sur un vrai chapitre est KYUTAI** (« **tout est propre** », 17/09/2026, 24 fichiers, face au même lot NeuTTS qui donnait « gargouillis, répétitions de mots et pauses parasites »). On l'avait quitté le 29/09 **par commodité** (`START.bat` allumait qwentts.cpp, Kyutai n'était plus démarré, ses 187 voix étaient passées chez Qwen), **pas parce qu'il était mauvais**. Or il est **prêt à tourner** — vérifié le 30/09 : **venv présent**, **141 fichiers de voix** dans `kyutai_service/voix_fr/`, **modèle 1,6 B en cache** (367 Mo) —, il tourne sur la **carte graphique** (donc **indépendant du processeur** : aucun blanc de charge processeur), et il clone. Ses limites : **lourd** (1,6 B sur la carte, ≈ **×2,3 le temps réel**) et il **occupe la carte**. *Marche arrière documentée* : `_kyutai_pool()` conservée dans `modules/voice_casting.py`, copie datée `voice_casting.py.bak_avant_pool_qwen_20260929`, et les « jumelles Qwen » des 35 voix Kyutai partagent le même extrait (donc même timbre). → **piste n°1 pour retrouver une lecture confortable**.
  - Pistes restantes, par ordre de sérieux : **Kokoro** (les deux chemins de `MOTEURS_DE_VOIX.md` — clonage sans entraînement, puis entraînement français) ; **Fish Audio S1-mini** (0,5 B, clonage dès 10-30 s, français, licence recherche/hobby — noté au BACKLOG depuis le 19/09, **jamais essayé**) ; **NeuTTS Nano French** (228 M, variantes GGUF q4/q8, licence à lire).





   *Les chiffres de son essai* (`test_voix/mesure_pocket_20260930_1139/RAPPORT.txt`) : **A (24 couches) = ×1,40 le temps réel** (43 min de calcul pour 1 h d'audio, le plus lent ×1,32) ; **B (6 couches) = ×4,12** (15 min pour 1 h, le plus lent ×3,98). Rappel : Qwen = ×1,04. **B règle donc les blancs par construction ; A a une marge modeste mais réelle.**
  *Ce que la MESURE dit de ses 6 WAV* (`test_voix/_analyser_raccords_audio.py`, lecture seule) : **A = 18 silences internes**, dont un de **2,02 s** — la phrase 1 dure **13,36 s avec 4,72 s de silence**, découpée en 11 morceaux de parole ; **B = 7 silences internes, aucun au-delà de 0,60 s** (phrase 1 : 8,32 s, un seul silence de 0,44 s). **1 suspect de mot redit** trouvé dans la phrase 2 de A (vers 6,02 s, ressemblance 0,92) ; **0 reprise après un silence**. ⚠️ **Point capital** : ces WAV viennent d'**UN SEUL appel au moteur** (le banc ne recolle rien) — le défaut est donc **dans le modèle 24 couches**, pas dans notre montage. Test à blanc du banc de réglages : **A à la température du service (0,30) = 3 prises sur 3 fautives** (un silence de **2,30 s** dans la phrase 1).
  *L'idée qui peut tout régler, et elle est déjà éprouvée* : **un silence trop long n'est pas de la voix, c'est du temps mort — on le recoud**. `test_voix/_banc_resserrage_silences.py` relit un lot d'écoute et réécrit chaque WAV avec un **plafond de silence interne** (S45 / S35 / S25 = 0,45 / 0,35 / 0,25 s), en gardant le milieu du silence et un fondu de 10 ms aux jonctions. *Mesure du 30/09 sur les WAV de Laurent* : la phrase 1 de A passe de **13,36 s à 10,44 / 10,04 / 9,64 s** selon le plafond, et son silence le plus long de **2,02 s à 0,48 / 0,38 / 0,28 s** ; **le 6 couches, qui n'a pas de trous, ne bouge presque pas** (contrôle : le traitement ne massacre pas une prise saine). L'écoute de Laurent décidera du plafond. Lanceur : `test_voix\LANCER_RECOUSU_SILENCES.bat`.
  *Ce qui reste à faire, dans l'ordre* : (1) **son écoute du recousu** (S45/S35/S25 contre l'original) → le plafond est choisi par l'oreille ; (2) **le banc de réglages** (`LANCER_BANC_REGLAGES_POCKET.bat` : 2 modèles × 4 températures × 3 tirages, chaque prise mesurée) → dit si une température calme A tout seul ; (3) selon les deux réponses, **porter le resserrage dans le service Pocket et/ou le lecteur** (`modules/audio_queue.py` sait déjà rogner une queue : c'est le même geste sur les silences internes) — **modification du comportement audio, donc à valider par Laurent** ; (4) **le mot redit** — le seul cas que le resserrage ne répare pas : piste du **re-tirage de la prise** quand la mesure le détecte (le service sait déjà re-tirer un quasi-silence : c'est le même garde-fou, élargi) ; (5) enfin **un banc d'écoute DANS UN CHAPITRE** (12 phrases réelles à la suite, lit par le lecteur, pauses de 300/800 ms comprises) — c'est la vraie écoute, celle qui a révélé le problème.



- [x] **⏸️ Respiration après un point : allongée de 100 ms (200 → 300 ms) — ✅ FAIT le
  29/09/2026** — retour d'écoute de Laurent, **29/09/2026** (« peut-être encore allonger la
  pause après un point de 100 ms. À tester sur plusieurs phrases dans un chapitre »).
  *Où c'est* : `frontend/app.js`, `SENTENCE_PAUSE_MS` = **200** ; elle s'ajoute entre deux
  PHRASES seulement (les 800 ms de `PARAGRAPH_PAUSE_MS` sont à part, et une phrase redécoupée
  ne reçoit rien). Valeur choisie **à l'oreille** le 29/09 sur un banc de **trois** phrases
  (`_essais/_banc_respiration.py`) — donc sur des phrases **isolées**, jamais dans le fil d'un
  chapitre : c'est précisément ce que Laurent veut éprouver maintenant.
  *Ce qu'il faut faire* : un banc d'écoute **dans un chapitre** (plusieurs phrases à la suite,
  avec les sauts de paragraphe), 200 ms contre 300 ms (250 et 400 si le doute persiste), et son
  oreille tranche. Attention : la pause ne doit pas **s'ajouter** à une respiration que le
  moteur a déjà produite — c'est la cause des pauses irrégulières relevées le 24/09 (item
  ouvert juste en dessous).
  **🎧 BANC PRÉPARÉ le 29/09/2026** : `_essais/_banc_respiration_chapitre.py` (double-clic
  **`_essais/ECOUTER_LE_BANC_RESPIRATION.bat`**), dossier daté
  `_essais/_banc_respiration_chapitre_*`. Il prend un **vrai chapitre** (Monte-Cristo,
  livre 15, chapitre 4 « Le télégraphe »), **12 phrases dans l'ordre**, génère chaque phrase
  par le **lecteur** (donc nettoyage, normalisation et rognage compris, comme en lecture) et
  assemble quatre versions : **A 200 ms** (aujourd'hui), **B 250**, **C 300** (la demande),
  **D 400**. Les 800 ms entre paragraphes ne changent pas.
  *Deux pièges rencontrés en le fabriquant, à retenir* : (1) le **chapitre 0** d'un EPUB est la
  **page de titre** (« Alexandre Dumas », « 1845 ») — les vrais chapitres commencent au 4 ici ;
  (2) dans ce roman, **beaucoup de paragraphes ne font qu'UNE phrase** (les répliques), donc la
  respiration entre phrases ne s'applique presque nulle part : la première version du banc ne
  testait que **2 respirations** au lieu de 7 (les quatre fichiers ne différaient que de 0,4 s
  au lieu de 1,4 s — c'est ce qui l'a fait voir). Le banc ne garde donc que les paragraphes de
  **plusieurs phrases**, et il affiche la durée de chaque version : **c'est le contrôle qui dit
  si le banc teste vraiment quelque chose**.
  **VERDICT DE LAURENT (29/09/2026)** : « **C_300ms.wav c'est bien** » → la valeur passe de
  **200 à 300 ms** (`frontend/app.js` ligne de `SENTENCE_PAUSE_MS`, copie datée
  `frontend/app.js.bak_avant_respiration_300ms_20260929`), commentaire du code et
  `ARCHITECTURE.md` mis à jour. *La leçon gardée* : une respiration se juge **dans le fil
  d'une lecture**, jamais sur des phrases isolées — la valeur de 200 ms, choisie le matin même
  sur trois phrases, a tenu **une demi-journée**.

- [x] **🔊 Le VOLUME des voix Qwen — ✅ CLOS le 29/09/2026 : il n'y a rien à régler.** Retour
  d'écoute de Laurent, 29/09/2026 : « voir si on peut lisser le volume, qui a tendance à un
  peu plus varier que les autres moteurs ». *Où c'est* : `modules/audio_gain.py` — la parole
  est ramenée dans une **fourchette de ±3 dB autour de 8,5 %** (règle du 21/09/2026, qui
  remplace l'ancien réglage « on ne fait que remonter »), **phrase par phrase**.
  *Ce qu'il faut faire, dans cet ordre* : (1) **MESURER** la dispersion du niveau, phrase par
  phrase, sur le **même passage** lu par Qwen et par un autre moteur — seule façon de savoir si
  Qwen est vraiment plus dispersé, et de combien ; (2) décider ensuite : resserrer la
  fourchette, ou changer de méthode (lissage dans le temps plutôt qu'un gain par phrase).
  **Ne rien régler avant la mesure** : « ça varie plus » à l'oreille ne dit pas encore quel
  réglage bouger.
  **✅ MESURÉ le 29/09/2026 — et l'oreille de Laurent avait raison.** Outil
  `test_voix/_comparer_volume_moteurs.py` (les phrases passent par le LECTEUR, donc avec la
  normalisation, comme en lecture ; `qwen:af_nicole` et `kokoro:af_nicole` sont **le même
  extrait**, donc le même timbre lu par deux moteurs) :
  | moteur | niveau médian | écart mini-maxi | variation interne |
  |---|---|---|---|
  | **qwen** | **5,96 %** | 4,05 dB | 21,3 dB |
  | kokoro | 6,08 % | 3,54 dB | 20,7 dB |
  | edge | **9,29 %** | 2,97 dB | 17,1 dB |
  **LA CAUSE EST TROUVÉE** (`test_voix/_diag_niveau_qwen.py`, brut du service contre lecteur) :
  Qwen rend **~6 %** au lieu des **8,5 %** visés parce que ses phrases portent des **PICS**
  (crête brute **~70 %** pour une parole de 5 à 6,5 %). Or `normaliser_wav_parole` borne le gain
  pour que la crête ne dépasse pas `CRETE_MAX_POURCENT` (98 %) : **le plafond de crête mange la
  correction**. Vérifiable au centième sur la 2ᵉ phrase — gain voulu **+4,77 dB** (pour 8,5 %),
  gain réel **+2,86 dB**, soit **6,8 %** calculés contre **6,83 %** mesurés.
  *Piste de correction (à valider, non appliquée)* : traiter les **pics AVANT de normaliser** —
  un **limiteur doux** qui abaisse les transitoires sans toucher à la parole : la crête
  redescend, le gain normal peut alors monter jusqu'à la cible, **et** la dispersion entre
  phrases devrait se resserrer (aujourd'hui elle est bloquée par ces pics). *Effet de bord
  probable à surveiller* : le « tic » d'attaque traité le 29/09 fait partie de ces transitoires
  — le fondu d'entrée et le limiteur doivent s'accorder, sinon on écrase le début des mots.
  *À SAVOIR (relevé en mesurant)* : seuls **Kyutai, Qwen et Pocket** passent par
  `audio_gain` ; **Kokoro et Piper ne sont pas normalisés du tout** (d'où leur ~6 %, eux aussi
  sous Edge).
  **🎧 BANC D'ÉCOUTE PRÉPARÉ le 29/09/2026** (`_essais/_banc_volume_qwen.py` ; dossier daté
  `_essais/_banc_volume_qwen_*`, double-clic **`_essais/ECOUTER_LE_BANC_VOLUME.bat`**) : cinq
  phrases, chacune en **deux versions** — **A** = la normalisation d'aujourd'hui, **B** = la
  même phrase avec un **limiteur doux** (tangente hyperbolique, seuil 60 %) appliqué AVANT la
  normalisation. Les deux partent du **même audio brut** du moteur : seule la retouche change.
  **Ce que le banc mesure, dit franchement** : B **rapproche du niveau cible**
  (**médiane 7,09 % contre 5,57 %**, soit +2,1 dB) mais **ne resserre pas la dispersion**
  (4,36 dB contre 4,42 dB), et les **crêtes remontent quand même à 98 %** : le limiteur
  **libère du gain**, il ne supprime pas le plafond. Ce n'est donc **pas la solution
  complète**, et le vrai risque est ailleurs — si ces pointes font partie de la **voix**
  (consonnes, explosions), les écraser **déforme**. C'est l'oreille de Laurent qui tranche.
  *Piste suivante si l'oreille ne conclut pas* : regarder **OÙ** sont ces pointes dans la
  phrase (début ? fin ? partout ?) avant de choisir un remède — un pic isolé au tout début
  n'appelle pas le même traitement qu'une parole inégale du début à la fin.
  **✅ CONTRE-MESURE DEMANDÉE PAR LAURENT, ET ELLE CHANGE TOUT (29/09/2026)** — il a fait
  remarquer, très justement, que la voix du premier test (`af_nicole`) est **MURMURÉE** :
  « les pointes doivent ressortir plus sur ce genre de voix ». Mesure refaite
  (`_comparer_volume_moteurs.py --voix …`, trois voix, les mêmes phrases) :
  | série | médiane | écart mini-maxi |
  |---|---|---|
  | **qwen:fm_lucas** (3 étoiles, voix normale) | **8,32 %** | **0,74 dB** |
  | **qwen:ff_siwis** (voix neutre) | **8,09 %** | **0,55 dB** |
  | kokoro:fm_lucas | 9,47 % | 2,25 dB |
  | kokoro:ff_siwis | 9,83 % | 3,50 dB |
  | qwen:af_nicole (murmurée) | 5,96 % | 4,05 dB |
  | kokoro:af_nicole (murmurée) | 6,08 % | 3,54 dB |
  | edge (le repère) | 9,29 % | 2,97 dB |
  **CONCLUSION : il n'y a RIEN à régler sur le volume de Qwen.** Sur les voix normales il est à
  **8,1-8,3 %** (cible 8,5 %) et c'est **le plus RÉGULIER des trois moteurs** (0,55 à 0,74 dB,
  contre 2,97 dB pour Edge). Le défaut entendu vient d'une **voix murmurée** : le moteur y
  produit peu d'énergie, les pointes dominent, et la normalisation ne peut pas monter — et
  **Kokoro se comporte pareil sur la même voix** (6,08 %), donc c'est **la voix**, pas le
  moteur.
  *Leçon de méthode (à ne pas oublier)* : le premier test ne portait que sur `af_nicole` —
  **une seule voix, et un cas extrême** — d'où une conclusion fausse. Une mesure de moteur se
  fait sur **plusieurs voix**, dont au moins une « normale ».
  **La piste du limiteur doux est ABANDONNÉE** : elle n'aurait servi qu'à ces voix
  particulières, et elle ne resserrait pas la dispersion. **Rien n'a été écrit dans le
  module** (le banc est resté dans `_essais/`).
  *Reste à savoir, si Laurent réentend le défaut* : **quelle voix** il écoutait — les voix
  murmurées ou très âgées existent dans le catalogue et n'ont pas le même rendement sonore.

- [ ] **🔤 Majuscules : les faire lire comme des mots CLASSIQUES** — retour d'écoute de
  Laurent, **29/09/2026**. *Ce qui existe* : `modules/majuscules.py` (décision du 19/09/2026)
  remet en casse normale les mots TOUT EN MAJUSCULES **qui apparaissent aussi en casse normale
  ailleurs dans le livre** ; un mot qui n'apparaît **que** en capitales est considéré comme un
  **SIGLE** et **laissé tel quel**, donc **épelé par le moteur** (« JFK », « FBI »). C'est
  voulu… mais Laurent entend des mots **épelés** là où il attend une lecture normale.
  *Ce qu'il faut trancher* : ne plus jamais épeler ? Et si non, comment reconnaître un vrai
  sigle (longueur, absence de voyelles, sigles connus) ? *À lui demander au moment de le
  faire* : **le mot exact** qu'il a entendu — c'est ce qui permettra de cibler la règle au lieu
  de la deviner.


- [ ] **🎚️ Les pauses restent IRRÉGULIÈRES : tous les moteurs ne rognent pas leur
  queue** — **diagnostiqué le 24/09/2026**, à partir du retour d'écoute de Laurent
  (« les pauses ont l'air un peu aléatoires avec Kyutai, parfois ça enchaîne vite,
  parfois non ; à l'oreille, la pause des sauts de ligne et des points est
  sensiblement identique »). **Décision de Laurent le même jour : on ne touche à
  rien pour le moment** (« ça fluidifie un peu mieux qu'avant l'écoute ») — l'item
  reste ouvert pour que le diagnostic ne se reperde pas.
  *Ce qui marche déjà* : le rognage de Kyutai du 23/09/2026 fait son travail.
  Mesure sur les fichiers produits depuis le changement
  (`_essais/_mesurer_bords_cache.py --recent 304`, lecture seule) :
  **203 fichiers sur 303** ont une queue **≤ 0,25 s**, **médiane 0,19 s** — la
  queue médiane est bien passée de 0,37 s à 0,19 s.
  *La cause de l'irrégularité, mesurée* : **les livres mélangent les moteurs** —
  relevé du 24/09/2026 (`_essais/_repartition_moteurs_voix.py`, lecture seule) :
  **682 personnages en Piper, 203 en Kyutai, 161 en Kokoro, 78 en Edge**, 2 en
  Pocket. Or seuls **Kyutai** (0,20 s depuis le 23/09), **Edge** (0,35 s) et
  **XTTS / NeuTTS** (0,25 s) rognent leur queue : **Piper, Kokoro et Pocket ne
  rognent rien**. Dans un même chapitre, une phrase du narrateur (Kyutai) et une
  réplique en Piper n'ont donc pas la même respiration — c'est ça, le « hasard ».
  Deuxième cause, plus discrète : le silence de **tête** va de 0,00 à **1,77 s**
  (médiane 0,08 s), et la pause entendue est `queue + tête` (on peut voir le
  profil de fin d'un fichier : `_essais/_mesurer_bords_cache.py --profil <début
  du nom>`).
  *Le remède, si Laurent le décide un jour* : rogner aussi Piper, Kokoro et
  Pocket — la fonction existe déjà (`modules/audio_queue.py`,
  `rogner_queue_wav`) et travaille sur un WAV, donc sur tous ces moteurs ; il
  faudrait la brancher dans `synthesize_piper` / `synthesize_kokoro` /
  `synthesize_pocket` et incrémenter `VERSION_CACHE`. **À mesurer avant** : la
  variabilité réelle de chaque moteur, moteur par moteur
  (`test_voix/_mesurer_pause_phrases.py`, lecteur et moteurs allumés).
  **INFO DE LAURENT, 24/09/2026 — c'est Pocket TTS qui lit chez lui** : « il y a
  aussi Pocket TTS qui est en moteur actif ». Vérifié dans le code, et c'est
  cohérent : `data/moteur_voix.txt` ne porte que le moteur **LOURD** (il dit
  « kyutai »), tandis que **Pocket TTS cohabite** (processeur) et n'y figure
  jamais ; il est donc disponible en permanence, et le narrateur du livre d'essai
  37 est bel et bien `pocket:Homme87976454321` (`books.narrator_voice`).
  Or **`synthesize_pocket` ne rogne rien** (vérifié : vitesse, hauteur, niveau —
  c'est tout), et Pocket est un moteur **génératif** : sa queue de silence
  **varie d'une prise à l'autre**. C'est très plausiblement ÇA, le « parfois ça
  enchaîne vite, parfois non » entendu le 24/09 — un moteur qui ne rogne rien, et
  qui en plus ne redonne jamais deux fois le même silence.
  ➡️ **Cible prioritaire du remède : POCKET TTS** (le moteur d'écoute de Laurent),
  avant Piper et Kokoro.
  *Leçon à garder* : le 23/09, l'hypothèse était « la queue non rognée de Kyutai
  explique les pauses trop longues ». Le test terrain l'a **partiellement
  démentie** — la queue est bien rognée, mais une **deuxième** source de
  variabilité (les autres moteurs) se cachait derrière. C'est écrit ici pour
  qu'on ne la redécouvre pas.
  *Piste examinée le 24/09/2026* (idée de Laurent : « est-ce que ça peut venir du
  contexte glissant ? Peut-être en le supprimant pour essayer ? ») :
  **non, pas pour les sauts de ligne** — `_buildPlaylist` ne donne un contexte
  qu'aux suites de phrases du **même locuteur dans le même paragraphe** : jamais
  après un saut de ligne, jamais quand la voix change. Et sa **suppression a déjà
  été essayée** le 21/09/2026 (lot d'écoute
  `test_voix/ecoute_contexte_20260921_1835` : phrase seule / 3 mots / 8 mots) —
  verdict de Laurent, écrit dans `app.js` : sans contexte, « l'attaque est
  écrasée », le premier phonème part avalé ; le **3 mots** est retenu, et le
  contexte n'agit donc que sur le **début** des phrases (la coupe du service peut
  y laisser un mot du précédent : 4 cas sur 6 avec 8 mots, **aucun** avec 3).
  *Et une part de variabilité qui ne se règle pas* : **Kyutai n'est pas
  déterministe** (mesuré le 21/09/2026 par `test_voix/_mesurer_contexte_mots.py` :
  deux demandes identiques donnent deux audios différents) — le moteur explique
  donc lui-même qu'un défaut « n'arrive que de temps en temps ».
  *Un interrupteur a été posé le 24/09/2026* pour pouvoir refaire l'essai en
  conditions réelles : `CONTEXTE_MOTS = 0` (`frontend/app.js`) **désactive** le
  contexte, avec un garde-fou contre le piège `slice(-0)` (qui aurait donné le
  contexte le **plus long** au lieu d'aucun). L'essai est **sans perte** : le
  contexte entre dans la clé du cache, donc l'aller (sans contexte) et le retour
  (avec les 3 mots) sont immédiats et se font dans les deux sens.

  **MESURE DU 27/09/2026 — le compte est fait, et les références Pocket sont
  réparées.** Deux choses, dans l'ordre :
  1. **les mots mangés ne venaient pas de l'orchestration, mais des RÉFÉRENCES
     Pocket** : sur les 28 extraits en service, **23 avaient au moins un bord
     sale**, dont **21 avec une tête à 0 ms** — la voix était coupée en plein mot.
     L'atelier NIMM Voix les a recoupés (bornes posées au milieu d'un vrai
     silence) et ils sont **installés ici** : `pocket_tts_service/voix/`, copie
     datée `voix.bak_avant_bords_propres_20260927/`, `VERSION_CACHE` 18 → **19**
     (sans quoi le chapitre d'essai aurait été resservi à l'ancienne coupe).
     Verdict de Laurent sur le test A/B du 27/09 : « **aucun mot n'est mangé en
     début de phrase** ». Mesure : `_essais/_etat_pocket_27_09.py` (lecture seule).
  2. **l'irrégularité des pauses, elle, est mesurée sur le cache réel** (89
     fichiers, `_essais/_mesurer_bords_cache.py`) : la **queue** va de **0,00 à
     0,63 s** (médiane **0,46 s**) et la **tête** de **0,00 à 1,62 s** (médiane
     **0,44 s**), soit une **pause perçue entre 0,15 s et 1,70 s** d'une phrase à
     l'autre — quand Kyutai est rogné à 0,20 s, Kokoro et Piper sortent ~0,10 s et
     Edge ~0,35 s. **C'est la cause chiffrée du « parfois ça enchaîne vite, parfois
     non »**, et elle est dans `synthesize_pocket` (qui ne rogne rien).
     *Le remède, en deux gestes, **à décider*** : (a) rouler `rogner_queue_wav`
     (`modules/audio_queue.py`, déjà écrit et éprouvé) dans `synthesize_pocket` ;
     (b) ajouter une **marge de tête** fixe (la piste de Laurent : « laisser un peu
     plus de blanc avant que Pocket ne lance une réplique ») — donc une fonction de
     plus dans le même module, appliquée aux moteurs qui ne rognent pas (Pocket
     d'abord, puis Piper et Kokoro). Les deux font bouger `VERSION_CACHE`, et **les
     valeurs sont à faire écouter avant de les figer** (0,20 s de queue comme
     Kyutai, ~0,10 s de tête comme Kokoro — ou plus, à l'oreille de Laurent).

- [ ] **🎒 Pocket TTS : la FIN des phrases part par morceaux — le garde-fou
  regarde le PIC, pas la PAROLE** (retour d'écoute de Laurent, 27/09/2026, après
  l'installation des références recoupées). Ses mots : « *Oui. Je sais.* » entendu
  « **Oui. Je.** », « *m'annonça-t-il.* » entendu « **mii** », « *Du moins ici.* »
  entendu « **Du moins i.** », « *Ce serait un laser.* » entendu « **Ce serait
  un** » — plus des « **tic** » légers.
  *La cause est MESURÉE (`_essais/_mesurer_tirages_pocket.py`, 4 phrases × 8
  tirages, deux références, le python du service)* : le moteur n'est
  **pas déterministe**, et sur les phrases **courtes** il rend parfois un
  **fragment** — pour « Oui. Je sais. », les tirages vont de **0,72 s à 3,44 s**
  (parole utile **0,10 s à 0,80 s**), et **4 tirages sur 8 ont sauté du texte**.
  Un fragment a un **pic élevé** (12 à 40 %) : le garde-fou du service
  (`NIVEAU_MINI = 0,05`, qui ne regarde QUE le pic) le **laisse donc passer**,
  alors qu'avant la recoupe ces mauvais tirages étaient des **quasi-silences à
  0,7 %**, que le garde-fou **attrapait** et faisait régénérer. **La recoupe n'a
  pas créé le défaut : elle a rendu ses mauvais tirages plus forts, donc
  invisibles au contrôle** — c'est écrit ici pour qu'on ne cherche pas la faute
  dans les références (mesure : parole moyenne **1,09 s** avec les recoupées
  contre **1,08 s** avec les anciennes, aucune différence sur les phrases
  longues, qui ne sautent jamais).
  *Le « tic » est le même défaut* : un tirage fragmentaire commence par un
  **transitoire de quelques millisecondes** (mesuré : une bouffée de **10 ms à la
  position 0** dans la sortie du lecteur, absente de celle du moteur), que la
  normalisation de niveau **amplifie**.
  ➡️ **Le remède est mesuré, en trois morceaux** (à décider par Laurent) :
  1. **température du moteur à 0,3** (la config française ne la règle pas : elle
     prend le défaut du paquet, **0,7** — le double de ce que Kyutai recommande
     pour l'anglais, 0,3). **APPLIQUÉE le 27/09/2026 au soir** (`TEMPERATURE`,
     `NIMM_POCKET_TTS_TEMPERATURE`, exposée par `/sante`). *Mesuré au niveau du
     MOTEUR* : à 0,3 les mauvaises prises redeviennent des quasi-silences
     (**pic 0,7 %**) que le garde-fou attrape — **aucune** acceptée sur 32 prises.
     ⚠️ **Mais au niveau du SERVICE, ce n'est pas suffisant** : mesure du même
     soir, 8 appels par phrase (`_essais/_verifier_service_pocket.py`), le service
     rend encore **4 fragments sur 24 appels (17 %)**, presque tous sur la phrase
     la plus courte (« Oui. Je sais. » : 3 sur 8) — parce qu'il finit par garder
     « le meilleur essai » quand ses 4 tentatives n'ont rien donné de propre. **Le
     correctif utile reste donc le n° 2** ;
  2. **un garde-fou qui regarde la PAROLE, pas le pic** : régénérer quand la
     prise contient nettement moins de parole que la meilleure déjà tirée
     (et garder la meilleure) — **À FAIRE, et c'est le vrai correctif** ; piste
     complémentaire : `ESSAIS_MAX` de 4 à 6 (chaque essai supplémentaire divise
     le risque résiduel) ;
  3. **`VERSION_CACHE` 19 → 20** : **APPLIQUÉ le 27/09/2026 au soir** — sans lui,
     les mauvaises prises déjà en cache auraient été resservies telles quelles et
     Laurent aurait réentendu les mêmes phrases cassées (la leçon du 17/09/2026,
     encore une fois).
  *Piste gardée pour la suite* : `eos_threshold` (défaut **−4,0** : plus haut, le
  modèle « continue plus volontiers ») — non testé ce soir, il vise directement
  les fins prématurées. Outils : `_essais/_mesurer_tirages_pocket.py` (avec
  `--temperature`, `--eos`, `--tokens`, `--reference`),
  `_essais/_analyser_fin_phrase.py`, `_essais/_profil_wav.py`.

  🔴 **VERDICT DE LAURENT, 27/09/2026 au soir — « J'ARRÊTE AVEC POCKET ».** Ses
  mots, après une journée entière passée sur ce moteur : « *Ce moteur il est pas
  bon pour l'utilisation que je veux en faire. Voix caverneuses, bruits
  parasites, mots ou phrases absentes, rognage des mots… Trop de problèmes dans
  tous les sens. J'arrête avec Pocket, on verra demain quelle décision je
  prends.* » **Aucune décision n'est prise ce soir** : le moteur reste
  **installé, branché et endormi** — même règle que Qwen le 26/09, on ne supprime
  rien, et rien ne peut l'allumer par accident (la page n'offre aucun geste pour
  changer de moteur). *Trois choses à trancher demain, à tête reposée* :
  (1) le sort du moteur (laissé branché-endormi comme Qwen, ou retiré) ; (2) le
  sort de ses **28 voix** au catalogue et des **12 voix Pocket du chapitre
  d'essai** (livre 37) ; (3) l'item **n° 2** ci-dessus (juger la prise sur la
  **parole**) — il reste la vraie serrure, mais il ne se fait plus ce soir.
  *Ce que la journée a appris, en une ligne* : Pocket ne « rend » pas une phrase,
  il en **tire** une (moteur génératif, aucune graine) — chaque défaut mesuré un
  jour peut donc disparaître le lendemain et revenir le surlendemain. C'est la
  même famille de problème qu'XTTS, et c'est **structurel** : ce n'est pas un
  réglage qu'on a raté, c'est la nature du moteur.

- [ ] **✂️ Découpage : séparer la NARRATION des RÉPLIQUES (mode dialogue, livre
  par livre)** — demandé et commencé le **21/09/2026**. Laurent : « j'aimerais
  bien avoir des marqueurs nets sur "dialogue" et "narrateur". Que dans un
  passage où narrateur et dialogues sont présents, les voix soient cohérentes
  avec le texte. […] C'est vraiment la seule chose qui manque cruellement pour
  une immersion totale. »
  *Ce qu'il faut savoir* : le découpage n'est **pas** fait par l'IA. Il est fait
  par une **règle locale** (`modules/decoupage.py`, recopiée à l'identique dans
  la page), et Gemini ne fait qu'**étiqueter** des morceaux déjà découpés : il ne
  peut donc pas « découper » quoi que ce soit. Le levier, c'est **notre règle** —
  et elle ne coûte rien.
  *Le défaut, mesuré* (livre 28, « 22/11/63 », 24 841 morceaux) : **606**
  morceaux contiennent du texte avant un `«`. Trois variantes de règle ont été
  comparées ; la retenue (le texte avant la citation finit par **deux-points**
  ET contient un **verbe de parole**) vise **166 morceaux, dont 159 sont
  aujourd'hui attribués à un personnage** : c'est le personnage qui lit la
  narration (« Avant que j'aie pu répondre, Richie est intervenu : »). Une
  variante plus large (298 morceaux) attrapait des citations racontées
  (`Le sujet que j'avais donné était : …`), d'où le choix prudent.
  *Livré le 21/09/2026 (testé, pas encore éprouvé à l'oreille)* :
  - `modules/decoupage.py` : `REGLE_DIALOGUE`, `VERBES_DE_PAROLE`,
    `introduit_une_replique()`. La coupe ne s'applique **jamais** à une citation
    racontée (`J'ai jamais eu « la larme facile », comme on dit.`), qui doit
    rester d'un seul morceau sous peine d'être lue en deux fois ;
  - `frontend/app.js` : la même règle, **mot pour mot** — les deux listes de
    verbes sont comparées par le test, et chaque radical commence par une lettre
    ASCII (sinon `\b` ne se comporte pas pareil en Python et en JavaScript) ;
  - **un mode PAR LIVRE** (`books.decoupe_dialogue`, ajout non destructif) : les
    13 livres déjà castés gardent le découpage d'origine, caractère pour
    caractère. C'est indispensable : leurs numéros de phrases sont ENREGISTRÉS
    (`speaker_attribution`), un découpage différent décalerait leurs voix ;
  - `test_voix/MODE_DIALOGUE.bat` (+ `regler_mode_dialogue.py`) : liste des
    livres, puis activer/désactiver, avec **copie datée de la base** avant
    d'écrire ;
  - `test_voix/test_decoupage_phrases.py` : **36 contrôles** (la règle, ses trois
    garde-fous, les positions exactes — la migration en dépend —, aucun texte
    perdu, et les verbes de parole identiques côté page).
  *Livre de test choisi par Laurent* : **« Lazarille de Tormes »** (anonyme,
  1554, domaine public ; 13 chapitres, 155 000 caractères) — **64 cas** à
  corriger pour un casting estimé à **0,07 $**. Le choix d'un livre NEUF est
  volontaire : on ne touche à **aucun** livre casté.
  *Protocole d'essai* : castage du livre en mode **origine**, on note 3-4
  passages ; puis **mode dialogue** + re-cast ; on réécoute **les mêmes**
  passages. Coût total ≈ **0,15 $** (mesure du journal : 0,0047 € par appel IA ;
  un livre entier va de **0,06 €** — Lazarille — à **1,41 €** — Shantaram ;
  chiffres **corrigés le 22/09/2026**, voir « Prix d'un re-cast » plus bas).
  *ESSAI RÉEL, fait le 21/09/2026 (protocole tenu)* : le livre de test a été
  casté **deux fois** — une fois en mode **origine**, puis (après activation du
  mode dialogue et remise à zéro de son attribution) une fois en mode
  **dialogue**. Chaque castage a coûté les 0,07 $ annoncés (16 puis 18 appels).
  *Résultat mesuré dans la base* : le découpage passe de **912 à 986 morceaux**
  (+74), et sur les **75 beats de narration** du livre, **73 sont maintenant lus
  par le NARRATEUR** avec la réplique attribuée au PERSONNAGE (les 2 restants :
  un beat dont la réplique est restée « narration », à écouter). Exemples :
  - AVANT : `Alors Frère Girolamo, sentant le moment venu d'opérer le faux
    miracle…` → locuteur enregistré = **Frere Girolamo** ;
  - APRÈS : le beat = **narration**, et « Jésus-Christ, mon Seigneur… » =
    **Frere Girolamo** ;
  - AVANT : `Et le More, riant, répondit : « Hi…` → **Zaide** ;
  - APRÈS : `Et le More, riant, répondit :` = **narration**, « Hi… » = **Zaide** ;
  - AVANT : `La foule, voyant ce nouveau miracle… cria à son tour : « Jésus !` →
    **Foule** ; APRÈS : le beat = **narration**, « Jésus ! » = **Foule**.
  *Preuves* : `_comparer_decoupage_livre.py 36 origine|dialogue` (lecture seule),
  et les relevés conservés dans `_avant_origine_36.txt` / `_apres_dialogue_36.txt`.
  *Défauts trouvés par Laurent le 21/09/2026, en écoutant le livre de test* — il a
  entendu « quelque chose qui cloche » sur un passage précis, et il avait
  raison : **trois symptômes, deux vrais défauts**.
  1. **Apostrophe typographique** (vrai bug de la règle) : le livre écrit
     `s’écria` avec l'apostrophe **courbe**, la liste de verbes utilisait
     l'apostrophe **droite** → ces beats n'étaient **pas reconnus**, donc **pas
     coupés** : `Frère Mariano, …, s’écria : « Jésus !` restait **un seul
     morceau**, et le personnage lisait la narration. *Corrigé* : les deux
     apostrophes sont traitées pareil (`introduit_une_replique`, dans
     `modules/decoupage.py` **et** dans la page), avec un test de
     non-régression (`test_decoupage_phrases.py`, désormais **39 contrôles**).
     **Même famille, trouvée juste après par Laurent** : la liste contenait
     `cria` mais pas **`crier`** (l'infinitif) → `… se mit à crier, le montrant
     du doigt avec terreur : « Maman, la bête !` n'était pas coupé, et le beat
     était lu par **Frère de Lazarillo**. *Corrigé* : radicaux ajoutés (`crie`,
     `soupir`, `balbuti`, `bredouill`, `prononç`, `chuchot`, `articul`), test de
     non-régression à l'appui → **41 contrôles**. Effet mesuré : le livre de test
     passe de 987 à **989 morceaux**.
  2. **Beats attribués au personnage malgré la coupe** : l'IA voit une réplique
     dans un morceau qui finit par un verbe de parole **et commence par le nom
     du personnage** (mesure : 2 cas dans le livre de test). Une règle
     **déterministe** a été écrite pour ce cas (`_forcer_beats_en_narration` :
     un beat hors citation ouverte remis au narrateur, aucun appel IA, aucune
     facture) — puis **RETIRÉE du pipeline le 21/09/2026, après mesure** : ses
     deux seules trouvailles dans « Lazarille de Tormes » se trouvaient **dans**
     le long discours d'un personnage qui rapporte ses propres paroles (citation
     imbriquée), et les forcer au narrateur aurait coupé sa voix au milieu de sa
     tirade. Le passage est devenu correct **sans elle**, par les deux correctifs
     ci-dessus (apostrophe typographique, cris). La fonction **reste dans le code
     comme MESURE** (elle sert à `_corriger_livre.py`), elle n'est **plus
     appelée**. *(Texte corrigé le 22/09/2026 : le BACKLOG annonçait ici un
     correctif qui n'est pas appliqué — le dire, sinon la croyance revient.)*
  3. Le troisième symptôme (« La foule, … cria à son tour : » lu par *Foule*)
     était un **état transitoire** : la page avait le nouveau découpage (986
     morceaux) mais les **anciennes** attributions (912 lignes) → voix décalées.
     Une simple **relecture** de la page remet les voix justes — c'est écrit en
     clair dans la sortie de `regler_mode_dialogue.py`.
  *Corrigé aussi* : les **cris coupés** par leur propre ponctuation
  (« « Jésus ! Jésus ! » » — 12 cas dans le livre de test) dont la seconde
  moitié restait au narrateur. La citation ouverte garde désormais son locuteur
  quand la suite reprend par une majuscule après un `!`, un `?` ou une ellipse
  (`LONGUEUR_CRI`, morceau court, sans beat).
  *Second re-cast après redémarrage (0,07 $), et **vérification morceau par
  morceau*** : le passage exact entendu par Laurent est devenu **correct** —
  « Frère Mariano, … s'écria : » au **narrateur**, les deux « Jésus ! » au
  **personnage**, « La foule, … cria à son tour : » au **narrateur**. Le
  troisième symptôme (beat de la Foule lu par *Foule*) venait d'un **état
  transitoire de la page** (nouveau découpage + anciens index, page restée
  ouverte pendant le re-cast) : une relecture suffit.
  *Deux pistes explorées, puis ÉCARTÉES — c'est le plus important à garder* :
  mesurées sur ce livre, elles étaient **fausses**, et seule la lecture du texte
  l'a montré.
  1. une règle « un beat de narration est toujours du narrateur » proposait
     **13 corrections**, dont **11 étaient des phrases de NARRATION**
     (« Je m'approchai et lui montrai le pain. ») et **2 des citations
     imbriquées** dans le long discours de l'écuyer : appliquée, elle aurait
     abîmé le livre. La règle est **retirée du pipeline** ; elle reste comme
     **mesure**, dans un outil qui n'écrit jamais (`_corriger_livre.py`) ;
  2. les détecteurs « beat apparent » et « fragment orphelin »
     (`_mesurer_fragments_36.py`) **sur-signalent** : ils comptent sans lire le
     texte. *Leçon consignée* : **un chiffre ne vaut rien sans la lecture des
     morceaux concernés**.
  *Coût total de l'essai* : trois castages du livre de test, **≈ 0,13 $**
  (0,09 $ mesurés pour les deux premiers).

  *Laboratoire d'essai (même soir, idée de Laurent)* : plutôt qu'un livre entier
  pénible à lire, **un chapitre d'un livre qu'il connaît** — chapitre 28 de
  **« 22/11/63 »** (« Sadie »), le plus dialogué du livre (14 beats, 137 `«`,
  144 tirets). Un **EPUB d'un seul chapitre** est fabriqué et importé par l'API
  (`_creer_epub_chapitre.py` + `_importer_epub.py`) → **livre n°37**
  « 22/11/63 - chapitre d'essai (Sadie) - decoupage », en **mode dialogue**.
  Le livre n°28 de Laurent n'est **jamais** touché. *Leçon* : Lazarille, pénible
  à lire, reste au tiroir comme « piège à typographie » (il a révélé les deux
  bugs ci-dessus), mais **22/11/63 est le bon terrain** : personnages connus,
  oreille de Laurent fiable.
  *Résultat de la passe 1 (prompt d'aujourd'hui, 0,06 $)* : **14 beats sur 14
  lus par le NARRATEUR**, et les **14 répliques** attribuées aux bons personnages
  (Dr Ellerton, George de Mohrenschildt, Sadie Dunhill, Jake Epping…). Autrement
  dit : **après les deux correctifs de code, ce chapitre ne présente plus aucun
  défaut mesurable**. Le détail est dans `_passe1_37.txt`.
  *Mesure complémentaire* : `_mesurer_sans_signe.py` trouve **284 morceaux**
  attribués à un personnage « sans signe de dialogue » — mais la **lecture** des
  textes montre que ce sont des **suites de répliques** (« Et endormie. »,
  « Chez toi. », « Je sais. », « CHapel 5-6323. »), donc **légitimes**. C'est la
  confirmation que ce filtre (déjà désactivé dans `voice_casting`) sur-signale :
  **284 sur 1243**, soit 23 % du chapitre.
  *Pistes de PROMPT, prêtes mais NON testées* (aucun défaut mesurable sur ce
  chapitre pour les éprouver — on ne les testera que si l'oreille de Laurent
  trouve quelque chose) : (1) « un morceau qui annonce une réplique est du récit,
  **sauf** dans une citation » (la règle que le code ne savait pas juger) ;
  (2) fournir le **numéro de paragraphe** de chaque morceau ; (3) demander à l'IA
  une liste **`melange`** signalant les morceaux qui mélangent récit et réplique
  — un thermomètre de notre découpage. Coût d'un essai : ~0,06 $ la passe.
  *Pourquoi un chatbot semble réussir et pas notre prompt* (question de Laurent,
  consignée) : l'IA reçoit des morceaux **déjà découpés par nous** et doit donner
  **un seul** nom à chacun (un morceau mixte n'a pas de bonne réponse) ; elle
  répond **130 étiquettes** par appel, en JSON compact, et doit rester cohérente
  sur ~25 000 morceaux ; un chatbot lit le passage entier, peut hésiter et
  s'expliquer, une seule fois, sans contrainte de coût. **Le levier principal
  reste donc le découpage (notre code, gratuit) — pas l'intelligence de l'IA.**

  *Trois nouveaux cas, trouvés par Laurent à l'oreille le même soir, sur le
  chapitre d'essai* — et **aucun n'est un problème de prompt** :
  1. **Beat sans verbe de parole** : « Puis : « D'accord, j'ai pu le faire. » »
     restait **un seul morceau**, donc lu par le personnage. Les quatre cas du
     chapitre, **lus un par un**, montrent que le signal est le **deux-points**
     juste avant la citation, pas le verbe (« Puis : », « …deux secondes de
     répit, puis : », « …crié : » — et « crié », participe, n'était pas reconnu
     non plus, « …une seconde tentative : »). *Livré le 21/09/2026* : la règle
     devient **deux-points OU verbe de parole** (`introduit_une_replique`,
     Python **et** page) ; **44 contrôles** au vert. Effet mesuré : **+5
     morceaux** dans le chapitre d'essai, **+46** dans Lazarille (lus : des
     phrases de récit ou d'appareil critique séparées de leur citation, toutes
     légitimes), et 24 841 → **25 216** dans « 22/11/63 ».
  2. **Incise isolée sans virgule** : « m'a-t-elle demandé. » occupe **tout un
     morceau** (`modules/incises.py` attend « , dit-il, » : la forme sans
     virgules, et les participes comme « demandé », lui échappent) → c'est le
     personnage qui la lit. **Mesuré** : 3 cas dans le chapitre, 2 dans
     Lazarille (« lui dis-je. », « s'écria-t-il. »). *À FAIRE* : étendre
     `incises.py` (délicat : ce module a ses propres tests, et retirer du texte
     est risqué). **Sans re-cast** : l'incise est retirée à la synthèse.
     *Mesure à l'échelle du livre (22/09/2026)* : **134 phrases** dans 22/11/63
     (0,53 %), dont **114 terminales** ; **697** dans Shantaram (2,30 %), 6 dans
     le tome 5. Un **prototype de règle est prêt et validé sur les phrases de
     Laurent** (voir « Retours d'écoute du 22/09/2026 », ci-dessous) : la forme
     composée est le trou le plus rentable des règles d'incises.
  3. **Acronymes** : « URSS » (et « TSBD ») ne sont pas prononcés comme « FBI »
     et « CIA ». *À FAIRE* : entrées dans la table de `modules/prononciation.py`
     — **validées à l'oreille de Laurent** (la règle du module : une graphie
     fausse serait pire que le défaut). **Sans re-cast** non plus : la table
     s'applique à la synthèse.
  *Verdict d'ensemble de Laurent, à mi-écoute* : « c'est nettement mieux
  qu'avant. C'est même excellent ! »

  *À faire* : **l'écoute par Laurent**, puis la décision pour ses autres
  livres — **migration gratuite** des index (les étiquettes existantes sont
  recollées sur le nouveau découpage) ou **re-cast** (≈ **0,06 €** pour un petit
  livre, ≈ **1,14 €** pour le plus gros de la bibliothèque — barème vérifié le
  22/09/2026, plus bas). Les 13 livres déjà castés sont restés en
  mode origine pendant tout l'essai : aucun n'a été touché.
  *Relevé du 22/09/2026 (Cline), pour préparer cette décision* : la
  bibliothèque compte **15 livres**, dont **13 sont castés** — et **11 de ces 13
  sont encore en mode origine** (Lazarille et le chapitre d'essai sont les deux
  seuls en mode dialogue), soit **105 984 phrases attribuées** à migrer. Un
  re-cast complet coûterait donc **≈ 4 €** (mesure du 22/09/2026 — et non 24 €
  comme écrit d'abord, voir « Prix d'un re-cast » plus bas) contre **0 €** pour
  une migration des index : c'est la migration qu'il faut instruire en premier.
  ⚠️ **Point dur à trancher avant d'écrire quoi que ce soit** : les morceaux de
  narration **nés de la coupe** hériteraient de l'étiquette du personnage
  (c'est exactement le défaut n° 2 ci-dessus, dont la règle a été retirée). Une
  migration **sans règle** ne ferait donc pas gagner ce que le mode dialogue
  apporte ; **avec** une règle, elle ne doit viser que les **morceaux nés de
  notre propre coupe** et **jamais** ceux qui se trouvent dans une citation
  ouverte (les 2 cas de Lazarille). À mesurer avant d'écrire.
  *Retour d'écoute de Laurent, 22/09/2026 (matin)* : « les écoutes que j'ai
  faites au sujet de la découpe du texte et de l'attribution des voix, incises
  lues par le narrateur, les passages qui sont bien détectés selon les
  personnages […] pour ce que j'ai écouté le résultat est très bon ». Écoute
  approfondie prévue dans l'après-midi. **C'est ce verdict qui décide de la
  suite** : migration des index (0 €) ou re-cast des livres restés en mode
  origine.
  *Prix d'un re-cast — CORRIGÉ le 22/09/2026 après vérification*. Le premier
  chiffre écrit ici (« 0,23 € les 1 000 phrases », d'où **5,71 €** pour
  « 22/11/63 ») venait d'une **ligne du BACKLOG jamais recalibrée** (« ~1,15 €
  pour un gros tome ») : elle datait d'**avant** la calibration sur facture du
  14/09/2026. Le vrai barème est celui de `modules/voice_casting.py`
  (0,42 $/M en entrée, 3,50 $/M en sortie, **calibré sur la facture Google** de
  Shantaram : 30 293 phrases → **0,98 €** facturés). Estimations de
  l'application, marge de prudence comprise : « Lazarille » (912 phrases)
  ≈ **0,06 €** ; un tome du Comte de Monte-Cristo (≈ 5 000) ≈ **0,26 €** ;
  « Dialogues désaccordés » (1 779) ≈ **0,12 €** ; « Notre-Dame de Paris »
  (12 066) ≈ **0,60 €** ; « 22/11/63 » (24 841) ≈ **1,14 €** ; « Shantaram »
  (30 285) ≈ **1,41 €**. **Les 10 livres encore en mode origine ≈ 4 € au total.**
  ⚠️ **Réponse à la question de Laurent (« le mode dialogue coûte-t-il moins cher
  à caster ? »)** : **non, le prix est le même** — mesuré, à la formule de
  l'appli : « 22/11/63 » 1,141 € → 1,150 € (**+0,8 %**, moins d'un centime),
  Monte-Cristo T5, Shantaram et Lazarille : **écart nul**. C'est logique : le
  découpage fin **ajoute** des morceaux (375 de plus sur 24 841), et l'IA en
  étiquette un de plus, mais chacun est plus court. **Ce que le mode dialogue
  apporte n'est donc pas le prix, c'est la justesse** : sur un livre **jamais
  casté**, il fait faire la bonne attribution **du premier coup** — donc pas de
  second passage à payer, et rien à corriger à la main. **Pour un livre neuf,
  activer le mode dialogue AVANT le casting.**
  ⚠️ **Piège à connaître avant de payer** : le **re-cast « gratuit »** du bouton
  (12/09/2026) ne redistribue que les **voix** dans le catalogue courant — il ne
  refait **pas** le « qui parle ». Il ne dit donc **rien** du nouveau découpage.
  Le seul essai qui parle vraiment du découpage est la **migration des index
  (0 €)**, ou un re-cast **payant**.
  **MIGRATION DU 22/11/63 — FAITE le 22/09/2026** (décision de Laurent : « on
  écrit sur 22/11/63 […] si tu peux faire tout le livre je suis preneur »).
  Outil neuf `test_voix/_migrer_index_dialogue.py` : il **simule** par défaut,
  n'écrit qu'avec `--ecrire`, et accepte `--base` pour **répéter sur une copie**.
  Ce qui a été fait, dans cet ordre : répétition sur une **copie** de la base,
  contrôle, puis écriture sur la vraie base — qui a pris sa **copie datée**
  avant : `data/nimm_epub.db.bak_avant_dialogue_20260922_1311`.
  *Mesuré* : 24 841 → **25 216** morceaux (+375 répliques détachées, qui gardent
  leur personnage) ; **593** beats détectés, dont **257 remis au narrateur**
  (1,03 % des phrases) et **99 laissés tranquilles** (dans une citation ouverte).
  *Étendue vérifiée le 22/09/2026* (question de Laurent : « tout le livre, ou
  seulement le chapitre 3 ? ») : la migration a touché **34 des 38 chapitres**
  (les 4 autres n'ont pas de dialogue à séparer), et la narration y a grandi de
  **+342 morceaux** au total. Le chapitre 3 n'était que **l'exemple lu** à
  Laurent, pas la limite du travail.
  *Contrôlé après écriture* : chaque voix pointe sur une phrase qui existe, tous
  les locuteurs sont dans le casting, et la comparaison de la base d'avant avec
  celle d'après montre que **`voices` est IDENTIQUE** (voix, hauteur, vitesse,
  **verrous**), comme `cast_fiche`, `character_aliases` et `books.narrator_voice`
  — seul `decoupe_dialogue` passe de 0 à 1, avec `line_count` recompté (20
  personnages sur 176). **Le casting de Laurent n'a pas bougé d'un iota.**
  *Exemple réel (chapitre 3)* : « Et moi, avec un sourire : » passe au
  **narrateur**, et « « Vous l'avez déjà fait… » » reste à **Jake Epping**.
  *Deux erreurs de l'outil, trouvées en LISANT les exemples* (leçon du 21/09) :
  la coupe met le **beat en premier** (c'est donc lui qui héritait du personnage,
  et non le morceau neuf), et un morceau qui **commence par `«`** n'est jamais un
  beat. Les deux sont corrigées, avec l'explication, dans le code.
  *À faire par Laurent* : **recharger la page du lecteur** (le navigateur garde
  le casting et le découpage en mémoire), puis écouter le chapitre 3.
  *Reste* : les **10 autres livres** encore en mode origine — même outil, 0 €.
  **DÉCOUPAGE AVANT L'IA — AUTOMATIQUE (22/09/2026)**, demande de Laurent :
  « Il faut que ce soit automatique, si je caste un nouveau livre, il doit être
  découpé avant envoi à Gemini. »
  *Livré dans `main.py`* : quand un casting démarre sur un livre **jamais
  attribué** (aucune ligne dans `speaker_attribution`), le mode dialogue est
  activé **avant** le premier appel à l'IA — le découpage fin est donc celui que
  l'IA étiquette. Un livre **déjà attribué** n'est jamais touché : ses numéros de
  phrases sont enregistrés, et c'est la migration qui répare les index.
  L'**estimation de coût** affichée avant lancement suit la même règle (sinon on
  annoncerait un prix pour un autre découpage).
  *Garde-fou* : `test_voix/test_decoupage_auto_casting.py` (**11 contrôles**),
  ajouté au lanceur global — il vérifie la condition, la règle annoncée, l'ORDRE
  (découper avant d'appeler) et l'accord du prix affiché.
  *Effet pour Laurent* : un livre neuf est découpé et attribué correctement **du
  premier coup** — le **Tome 1 du Comte** (jamais casté, 4 791 phrases ≈ 0,26 €)
  est le premier candidat.
  *Détails* : ARCHITECTURE.md, « Mode dialogue ».
  *Piste complémentaire (non retenue pour l'instant)* : dans « 22/11/63 »,
  **44 morceaux** de « citation racontée » sont attribués à un personnage — des
  erreurs d'étiquetage que la règle de découpage ne corrige pas, mais qu'une
  consigne plus précise du prompt pourrait viser.

### Retours d'écoute du 18/09/2026 (une demi-journée d'écoute, 6 h)

- [ ] **Clignotement de la modale entre deux morceaux — à trancher** (20/09/2026).
  Après le collage, Laurent voit encore la **modale de lecture clignoter** quand un
  morceau se termine : les **premiers** morceaux d'un chapitre sont **courts** (on
  ne colle que ce qui est **déjà téléchargé** à cet instant), donc Android range la
  modale puis la ressort. Il l'a jugé **pas dramatique** (« je passerais par
  l'application ouverte »), mais l'option proposée reste ouverte : **faire attendre
  la réserve** quelques secondes (avec un plafond) avant de lancer un morceau —
  sauf le tout premier, pour que la lecture démarre tout de suite. Question posée
  à Laurent (fréquence des clignotements) : **en attente de sa réponse**.

- [ ] **Réévaluer la surbrillance après rognage des silences**
  Le rognage devrait rendre le curseur synchrone. Si un résidu persiste,
  compenser côté client (pose du curseur légèrement différée après `play`).

- [ ] **Bascule chapitre → chapitre écran éteint (cas limite connu)**
  La fin d'un chapitre peut s'interrompre si le réseau est suspendu (il faut
  charger le texte + synthétiser le début du chapitre suivant). Piste :
  pré-synthétiser/précharger le chapitre suivant en approchant de la fin.
  *Amélioré le 20/09/2026* : la **réserve « à bloc »** (voir l'item livré plus
  haut) remplit tout le chapitre dès que la page passe en arrière-plan, donc la
  lecture arrive à la fin du chapitre avec **tout le chapitre en mémoire** — la
  coupure ne peut plus venir du chapitre en cours. Il reste le **début du
  suivant** (texte + premières phrases), qui n'est pas encore préchargé.

### Retours d'écoute du 19/09/2026 (chapitre 96, « Le contrat ») — les INCISES

Écoute du chapitre 96 du *Comte de Monte-Cristo* (tome 5, index 21). Verdict de
Laurent : « les incises ont énormément disparu déjà ; on affinera une prochaine
fois ». Ce qui reste se range en **trois causes distinctes**, chacune mesurée le
19/09/2026 par un nouvel outil (`test_voix/_mesurer_cas_tordus_20260919.py`,
lecture seule) sur les **5 105 phrases** du tome 5 :

- [ ] **Éprouver les règles d'incises par un TEST ADVERSE (idée de Laurent,
  19/09/2026)** — « Tu me listes les règles, et je les donne à un LLM qui va
  essayer de les contourner, pour voir quels cas de figure passeraient encore. »
  Le document à copier-coller est prêt : **`REGLES_INCISES_a_eprouver.md`**
  (racine du projet). Il contient le contexte, les **6 étapes** de la règle, les
  **5 garde-fous**, les exemples déjà connus (pour ne pas les voir reproposés) et
  la mission : chercher des phrases françaises **réalistes** où la règle
  (A) retire à tort, (B) rate une incise, ou (C) produit un texte bizarre.
  *Pourquoi ça vaut le coup* : deux formulations de tests se sont déjà révélées
  fausses aujourd'hui (voir l'item du point-virgule), et l'angle mort de
  `_diag_incises_reelles.py` n'avait été trouvé que par hasard. Une machine qui
  **cherche à casser** la règle trouvera ce que nos yeux habitués ne voient plus.
  *Suite à donner* : pour chaque cas trouvé et confirmé par Laurent, ajouter un
  **contrôle dans `test_nettoyage_tts.py`** (et `test_ponctuation_incises.py`),
  puis décider du correctif. Un cas non confirmé à l'oreille ne devient PAS une
  règle.
  *PREMIER RETOUR (Claude.AI, 19/09/2026)* : 40 cas proposés, **18 confirmés**
  dans le vrai code (outil `test_voix/_verifier_cas_test_adverse.py`). Ses
  phrases sont **inventées** (il le dit lui-même) : la fréquence réelle devait
  donc être mesurée — c'est fait pour la famille la plus grave (ci-dessous).
  **Défauts CONFIRMÉS, par gravité** :
  - **le RÉCIT mangé** (son cas A1) : « Il ouvrit la porte, appela la femme de
    chambre, et attendit. » → « Il ouvrit la porte et attendit. » Une **action
    disparaît** : un verbe de parole (« appela ») employé comme verbe ordinaire
    est pris pour une incise. **Mesuré : 8 phrases de NARRATION sur 1 344** dans
    le tome 5 (0,6 %), dont une **destructrice** : « Mais le comte, sans
    s'arrêter à ce cri, **continua de tordre le poignet du bandit jusqu'à ce
    que**, le bras disloqué, il tombât… » → le sens est détruit. Outil :
    `test_voix/_mesurer_narration_abimee.py`.
  - **la réplique TRONQUÉE par la relative** (A2, A3) : « — C'est lui, dit
    Morrel, qui l'a voulu. » → « — C'est lui ». L'étape D emporte une relative
    qui appartient à la **réplique**.
    ⏸️ **ANALYSE FINE faite le 19/09/2026** (l'outil
    `_mesurer_vague1_20260919.py` montre désormais **ce que le module FAIT**, et
    non plus seulement la présence du motif) : sur les **14 phrases**, **9 ont un
    problème réel**, en **trois familles** :
    1. **la relative appartient à la RÉPLIQUE** et part avec l'incise :
       ch.8 ph.110 « — Ce n'est pas moi, dit Caderousse, **qui ai voulu tuer le
       juif**, c'est la Carconte. » → « — Ce n'est pas moi » (la réplique perd sa
       fin) ; ch.11 ph.202 « , dit le président, **qui vous a conseillé cette
       démarche**… ». **Critère de tri trouvé** : ces relatives portent un
       **pronom de la 1ʳᵉ/2ᵉ personne** ou un **verbe au passé composé** (« qui AI
       voulu », « qui VOUS a conseillé »), tandis que celles qui décrivent le
       locuteur sont à l'**imparfait** ou au **passé simple** (« qui ne pouvait »,
       « qui sentit »).
    2. **l'emportement va TROP LOIN**, au-delà de la virgule qui ferme la
       relative : ch.13 ph.126 « — Hier, monsieur, dit le jeune homme, dont la
       tête s'embarrassait, **j'étais chez vous**… » → « — Hier, monsieur ».
    3. **la relative reste collée à la réplique** quand elle est trop longue pour
       être emportée (`LONGUEUR_MAX`) : le texte devient **bancal** —
       ch.6 ph.24 « — Mais, dit Danglars, qui, de son côté, ne s'apercevait
       pas… » → « — **Mais qui, de son côté, ne s'apercevait pas**… ». Correctif
       probable : **si on ne peut pas emporter la relative, ne pas retirer
       l'incise du tout** (mieux vaut une incise lue qu'un texte bancal).
    *Les 4 autres phrases sont correctes* : l'incise et sa relative qui décrit le
    locuteur partent ensemble, comme voulu (« dit Cavalcanti, qui se grisait… »,
    validé par Laurent le 18/09).
    ⏸️ **À faire dans une session à froid** : c'est la règle la plus subtile du
    module (trois sous-cas, chacun avec son garde-fou), et le correctif du même
    jour (C1) a montré qu'un motif « large » cache toujours un piège — le
    premier jet aurait emporté « , dit-il, **maintenant** il faut partir. »
  - **les IMPÉRATIFS de la liste** (A4, A5) : « — Parle, **dis la vérité**, et je
    t'écoute. » → « — Parle et je t'écoute. » Les formes de présent ou
    d'impératif (dis, demande, ajoute, répète…) déclenchent un faux retrait.
  - **le PARTICIPE orphelin** (C1) : « — Merci, dit Morrel, **se levant**. » →
    « — Merci se levant. » C'est le garde-fou « jamais de mot orphelin » qui
    tombe.
    ✅ **CORRIGÉ le 19/09/2026** : le geste qui suit une incise **fermée** part
    avec elle (`_etendre_participle`, `modules/incises.py`) — participe présent,
    forme pronominale (« se levant »), « en + participe », ou geste (« avec un
    col »). **Deux garde-fous ajoutés**, après avoir trouvé chacun son propre
    piège : (1) une **liste noire** des mots en « -ant » qui ne sont pas des
    participes (`maintenant`, `pendant`, `pourtant`…) — sans elle, « , dit-il,
    MAINTENANT il faut partir. » perdait la fin de la réplique ; (2) les groupes
    qui parlent de la **réplique** (pronoms et possessifs de la 1ʳᵉ/2ᵉ personne :
    « avec vous », « en me regardant ») ne sont **jamais** emportés.
    `VERSION_CACHE` 11 → **12**. **6 contrôles** ajoutés à
    `test_nettoyage_tts.py` (2 cas légitimes + 4 pièges) → **37 contrôles, 0
    échec**. Effet mesuré : la narration abîmée passe de **8 à 7** phrases dans
    le tome 5.
    *Complément du même soir (après écoute)* : une **énumération de gestes** part
    maintenant **en entier** (« avec un col, avec un habit, avec un gilet
    blanc… ») — sinon seul le premier morceau partait et le texte restait bancal
    (« voyez avec un habit ouvert… »), constaté à l'oreille au chapitre 90 du
    tome 5. `VERSION_CACHE` 12 → **13**, **2 contrôles** de plus (**39** au
    total, 0 échec).
    ⏸️ *Reste imparfait sur 2 phrases TRÈS longues* du tome 5 (énumérations et
    relatives imbriquées : chapitre 81 phrase 20 « …beau-père », dit Cavalcanti,
    se laissant entraîner… » et chapitre 90 phrase 252) : le geste part, mais le
    texte parlé reste bancal. Ces cas relèvent de la **même famille que A2/A3** —
    à traiter ensemble, à froid.
  - **les NOMS COMPOSÉS jamais reconnus** (B2) : « dit le comte de
    Monte-Cristo », « dit Valentine de Villefort », « dit M. Morrel père »,
    « dit l'abbé Faria », « dit le procureur du roi » → **l'incise reste LUE**,
    et c'est le personnage le plus bavard du roman.
  - **l'incise à PRONOM en tête de morceau jamais reconnue** (B1) : après un
    « ! » ou un « ? », le découpage isole « dit-il. » / « demanda-t-elle. » —
    `MOTIF_DEBUT` n'existe qu'en forme NOM, donc ces morceaux sont **lus**.
    C'est probablement **la plus grosse fuite** du dispositif.
  - **une incohérence confirmée** (B5) : « dit le comte gravement » **part**,
    alors que « répondit Morrel froidement » **reste**. Même famille, deux
    sorts — à traiter ensemble.
  *Faible priorité* : tirets fermants (B6), imparfaits pluriels (B7), adverbes
  (B5), réflexif avec un nom (B4), virgules de vocatif (C3).
  *Plan proposé, en 2 vagues* (à valider par Laurent) : **vague 1 — ne plus rien
  casser** (A1, A2, A3, A4, A5, C1) ; **vague 2 — ne plus rien laisser passer**
  (B1, B2, puis B3 à B7). Chaque vague : un **contrôle de test par cas**, une
  **mesure avant/après** sur le tome 5, et une **écoute** de Laurent.
  *DEUXIÈME RETOUR (Mistral, 19/09/2026, même document)* : 11 cas proposés,
  passés dans le vrai code → **2 vrais seulement**, dont un déjà connu, plus
  **1 vrai sur le fait mais à fausse cause**. Le reste est **faux** : trois de ses
  « défauts graves » sont en réalité le comportement **voulu** (« Je ne sais,
  murmura-t-il en baissant les yeux, si cela est juste. » → « Je ne sais si cela
  est juste. » est correct ; « Partons, dit-il, avant que la nuit ne tombe ! » →
  « Partons avant que la nuit ne tombe ! » est correct ; « Le comte, dit-il, est
  un homme dangereux. » → « Le comte est un homme dangereux. » est correct).
  ⚠️ **Son conseil le plus dangereux est à écarter** : il propose de **ne pas
  retirer** l'incise quand le mot suivant est le sujet de la phrase — cela
  supprimerait une foule de retraits légitimes. **Ne pas l'appliquer.**
  *Pourquoi cet écart* : Claude a **lu `incises.py` et fait tourner 100+ phrases**
  dans le vrai code ; Mistral a raisonné « au bon sens », sans tester. Leçon à
  garder pour les prochains tests adverses : **exiger du modèle qu'il exécute**,
  ou trier systématiquement par `_verifier_cas_test_adverse.py`.
  *Ce qu'il apporte quand même* : (1) il **converge avec Claude** sur les
  **verbes manquants** (« chuchota », « lança »…) et le **complément avant le
  nom** → ces deux cas passent en **priorité renforcée** ; (2) il confirme les
  **adverbes** (« de nouveau ») ; (3) il révèle une **incohérence réelle** : la
  relative part ou reste **selon le signe final** — « C'est lui, dit Morrel, qui
  l'a voulu. » perd la relative, alors que « C'est lui, s'écria-t-elle, qui a
  tout fait **!** » la garde (le garde-fou « proposition qui finit par ? ou ! »
  de `_etendre_relative` s'applique). À traiter avec les cas A2/A3 de Claude.
  *Croisement des deux retours* (ce que les DEUX ont trouvé, donc à faire
  d'abord) : **les verbes de parole absents de la liste** et **le complément
  avant le nom**.
  *Mesure de la VAGUE 1 dans le vrai tome 5 (19/09/2026, outil
  `test_voix/_mesurer_vague1_20260919.py`)* — ordres de grandeur, motifs simples :
  - **A2/A3** (incise + relative emportée) : **14 phrases**, dont 13 répliques.
    ⚠️ **À TRIER** : ces 14 incluent les BONNES relatives, qui décrivent le
    personnage et doivent partir (« … dit Mme de Villefort, **qui ne pouvait**… »).
    Le défaut de Claude ne concerne que celles qui appartiennent à la **réplique**
    (« , dit Morrel, **qui l'a voulu** »). Le tri se fera sur le **temps du
    verbe** : imparfait ou passé simple → décrit le locuteur, on emporte ;
    **passé composé** → appartient à la réplique, on ne touche pas.
  - **A4/A5** (impératif pris pour une incise) : **0 phrase dans le tome 5 !** Le
    défaut est réel **sur la phrase inventée** par Claude (« — Parle, dis la
    vérité… »), mais cette tournure **n'existe pas chez Dumas**. À revérifier sur
    un autre livre (Shantaram, King) avant d'y consacrer du travail :
    **fausse piste pour l'instant**.
  - **C1** (participe orphelin) : **2 phrases**, toutes deux des répliques
    (« dit Cavalcanti, **se laissant entraîner**… », « dit Beauchamp, **avec un
    col**… »).
  *Conclusion* : la vague 1 est **beaucoup plus petite** que le tableau de Claude
  ne le laissait croire. Priorités réelles : **C1** (2 phrases, correctif clair),
  puis **A2/A3** (14 phrases, avec un tri à faire). **A4/A5** en attente d'une
  vérification sur un autre livre.
  *Ordre validé par Laurent le 19/09/2026* : **vague 1 d'abord**, puis la
  **3ᵉ voie** (ne retirer les incises que dans les répliques) **en ceinture de
  sécurité** — rappel : la 3ᵉ voie ne protège que le **récit** (8 phrases du
  tome 5), jamais les répliques.
  *Aussi mesuré le 19/09/2026, pour mémoire* : l'heuristique « ne retirer les
  incises que dans les phrases qui commencent par un tiret » **ne marche pas** —
  elle sauverait 6 phrases de narration mais **raterait 162 incises de réplique**
  (239 répliques sans tiret sur 756, car le découpage coupe les longues
  répliques). C'est ce qui justifie la **3ᵉ voie par le locuteur**, et non par la
  forme.

- [ ] **Les civilités sans point coupent le motif** (`Mme`, `Mlle`, `Mgr`) —
  cause du « dit Mme Danglars en signant. » **lu**. Le motif prend « Mme » pour
  le nom et s'arrête là : il ne voit jamais « Danglars », donc l'incise n'est
  pas retirée. `CIVILITE` n'accepte aujourd'hui que la forme **avec point**
  (`M.`, `Dr.`), alors que `modules/decoupage.py` connaît déjà les
  `ABREVIATIONS_SANS_POINT`.
  *Mesure* : **4 phrases** dans tout le tome 5 (0,08 %) — Laurent est tombé sur
  un cas rare. Correctif minuscule, risque quasi nul.

- [ ] **Verbe + complément : le motif ne voit rien du tout** — cause du
  « dit **avec un imperceptible sourire de mépris** le comte » **lu**. Le motif
  attend le nom **juste après** le verbe ; ici un complément s'intercale.
  *Mesure* : **61 phrases** (1,2 %) — « dit alors Valentine au jeune homme qui
  la dévorait des yeux », « répondit le jeune homme ; », « dit rudement le
  docteur ».
  *Attention* : c'est le cas le plus **risqué** des trois (une règle trop large
  mange du texte). À mesurer avant/après sur 5 105 phrases, et à écouter, comme
  le banc du 18/09/2026 — **pas** d'adoption sans écoute.

- [ ] **Les incises à la 1ʳᵉ personne (« répondis-je », « fis-je ») — le récit
  au « je »** (constat de Laurent, 19/09/2026, à propos de Stephen King,
  *22/11/63* : le narrateur ET le personnage sont la même personne, la frontière
  est floue). Mesure faite le jour même, sur 8 tournures réelles :

  | Phrase | Ce que la règle fait |
  |---|---|
  | `— Ça m'étonne, dis-je.` | ✅ retirée |
  | `— Ça m'étonne, dis-je à voix basse, et je partis.` | ✅ retirée (complément emporté) |
  | `— Ça m'étonne, murmura-t-il.` | ✅ retirée |
  | `— Ça m'étonne, répondis-je.` | ❌ **non détectée** |
  | `— Ça m'étonne, fis-je en riant.` | ❌ **non détectée** |
  | `— Ça m'étonne, ai-je dit.` | ❌ **non détectée** |
  | `— Ça m'étonne, j'ai dit.` | ❌ **non détectée** |

  *Cause, précise* : la liste `VERBES` (`modules/incises.py`) contient « dis »,
  « répondit », « fit »… mais **pas les 1ʳᵉˢ personnes du passé simple**
  (« répondis », « fis », « murmurai », « m'écriai », « demandai »), ni les formes
  **composées** (« ai-je dit », « j'ai dit »). Or un récit au « je » en est plein :
  le tome de King les accumule, et Laurent les entend.
  *Piste de correctif* : compléter les formes en `-is` / `-ai` de la 1ʳᵉ personne
  (le motif `MOTIF_PRONOM` les acceptera tel quel : « , répondis-je » suit
  exactement la même forme que « , dis-je »). Les formes composées
  (« ai-je dit ») demandent, elles, un **motif séparé** — à mesurer.
  ✅ *Mesuré le 22/09/2026, à l'échelle du livre (22/11/63)* : les formes
  composées sont **le trou le plus rentable** des règles d'incises — **134
  phrases** dans ce seul livre (0,53 %), dont **114 terminales**, et **697** dans
  Shantaram (2,30 %). Le pronom « je » manquait aussi dans le motif (`ai-je`,
  `lui ai-je`), et les **participes accentués** (« répondu ») étaient absents de
  la liste. Un prototype est **validé sur les phrases exactes de Laurent**
  (« – Annette Founijello, m'a-t-elle répondu. » → « – Annette Founijello. »).
  Voir « Retours d'écoute du 22/09/2026 », ci-dessus.
  ⏸️ **EN ATTENTE du retour de Claude** (test adverse lancé le 19/09/2026, voir
  l'item correspondant) : Laurent a demandé à ne pas s'éparpiller. On regroupera
  les cas trouvés par Claude et celui-ci en **un seul chantier mesuré**.
  *À ne pas confondre avec un sujet de CASTING* : dans un récit à la 1ʳᵉ
  personne, la voix du **narrateur** devrait être celle du personnage principal
  — sinon l'écoute est bancale, indépendamment des incises. À vérifier le jour
  où on ouvrira *22/11/63*.

- [ ] **Les interjections tronquées : « Lèze » pour « Eh », « Nèk » pour
  « Ah »** — constat de Laurent (19/09/2026). Ce n'est **pas** un défaut

  d'incise, et ce n'est **pas** Kyutai (hypothèse de Cline, **démentie** par la
  base — à garder, sinon la croyance revient) : la base dit
  `Andrea Cavalcanti → kokoro:im_nicola` pour « Eh ! » et
  `Comte de Monte-Cristo → fr-FR-HenriNeural` (Edge) pour « Ah ! ».
  *Ce que le moteur reçoit* (`_clean_text`) : **5 caractères** —
  `« Eh,` et `— Ah,` : le **signe de dialogue est collé devant** et le `!` est
  devenu une **virgule** (règle des phrases courtes, `SEUIL_INTERJECTION`).
  *Mesure* : **379 phrases** du tome 5 font **8 caractères ou moins** (7,4 %).
  *Trois explications possibles, non tranchées* : (1) le signe de dialogue en
  tête ; (2) la virgule à la place du `!` ; (3) le texte trop court, sans
  matière. **Ne rien coder avant de les avoir départagées à l'oreille** : c'est
  le rôle d'un petit banc d'écoute (même méthode que
  `_banc_ponctuation_exclamation.py`), à fabriquer → item séparé ci-dessous.

- [ ] **Fabriquer le banc d'écoute des interjections courtes** — l'outil qui
  tranchera : la **même** interjection (« Eh ! », « Ah ! », « Oh ! », « Non ! »)
  passée aux voix réellement concernées (Kokoro `im_nicola` +15 %, Edge
  `fr-FR-HenriNeural` −5 %), en variantes : avec et sans le **signe de dialogue**
  en tête (`«` / `—`), avec `!`, avec `,`, avec `.`, et rattachée à la **phrase
  suivante**. Sortie : un dossier d'écoute daté + un lanceur double-clic, comme
  les autres bancs. **Le moteur doit être allumé.**

- [ ] **`_diag_incises_reelles.py` a un ANGLE MORT** — découvert le 19/09/2026.
  Son compteur « incises gardées pour une bonne raison » **saute** les phrases
  dès qu'une incise retirable y est détectée (`continue`, ligne 177) et son
  `MOTIF_LARGE` n'accepte que les incises **à pronom** et **à nom propre** ; il
  ne voit donc **pas** les incises à **nom commun** (« , dit le comte », « , dit
  le jeune homme »). Résultat : il annonce **19** incises gardées là où la mesure
  complète en compte **151**. Ses bilans sont donc **optimistes** — à corriger,
  sinon l'outil fait croire que le travail est fini.

- [ ] **Le scanner de prononciation d'un livre (étape 2)** — suite de l'item
  « syllabes inventées », livré le 21/09/2026. Aujourd'hui la table de
  `modules/prononciation.py` se remplit **à la main**, mot par mot, après mesure
  au phonémiseur et écoute. L'étape 2 est un **outil qui parcourt un livre** et
  rend la **liste des mots à corriger** — « 12 mots dans ce livre, voici
  lesquels » — avec leur fréquence : de quoi traiter un nouveau livre en quelques
  minutes au lieu de tout relire. **L'outil existe déjà côté NIMM Voix**
  (`scripts/tester_prenoms_kokoro.py`, sa partie scanner, et le lanceur
  `CHERCHER_PRENOMS_DUN_LIVRE.cmd` qui prend un EPUB par glisser-déposer) : il
  s'agit de le **rapatrier** — ou de reprendre sa méthode — et de le brancher sur
  les livres de la bibliothèque. Rien à décider, juste à faire : niveau 2.

- [ ] **Les prénoms prononcés « à l'anglaise », et des syllabes inventées autour**
  — chantier ouvert le **20/09/2026**, **cause trouvée** (question de Laurent :
  « quand Kokoro prononce un prénom, genre *Andréa*, j'entends `[énAndréafe]` — il
  invente des syllabes qui n'existent pas. De quoi ça vient ? »).
  *Cause, vérifiée de bout en bout le 20/09/2026* : pour `lang=fr-fr`, Kokoro n'a
  **pas** de phonémiseur français — il appelle **espeak-ng** (via `phonemizer`),
  un moteur **multi-langues** dont les dictionnaires de toutes les langues
  cohabitent. Quand un mot est reconnu dans le dictionnaire **anglais** (le cas de
  beaucoup de prénoms : `Andrea`, `Marthe`, `Arthur`, `Nathan`, `Ethan`,
  `Maëlys`, `Noah`, `Mathis` — **8 prénoms sur 48 testés**), espeak-ng **change de
  langue** et **marque la frontière** dans sa sortie : `(en)ˈandɹiə(fr)`.
  Le tokenizer de **kokoro-onnx 0.4.7** (appelé par `synthesize_kokoro`,
  `lang="fr-fr"`) **filtre la sortie caractère par caractère** au lieu de retirer
  cette marque : `"".join(filter(lambda p: p in self.vocab, phonemes))`. Or
  **`(`, `)`, `e`, `n`, `f`, `r` sont dans son vocabulaire** → la marque est
  **prononcée** : `(en)` ≈ « é-n » et `(fr)` ≈ « fe ». Voilà **les syllabes en
  trop**, juste avant et juste après le prénom.
  *Verdict d'oreille de Laurent (20/09/2026)*, sur le lot de NIMM Voix : « C'est
  toujours C qui prononce les prénoms correctement. Et A j'entends les syllabes
  ajoutées. B c'est la prononciation anglaise. Donc tous les C sont ok pour moi. »
  → **cause établie** : le code, le phonémiseur et l'oreille disent la même chose.
  *Dans NOS livres, mesure du 20/09/2026* : le **tome 5 de Monte-Cristo** écrit le
  prénom **sans accent** → le scanner y trouve **159 occurrences de `andrea`**, et
  **49 mots « anglais » pour 267 occurrences** au total (dont `d'Armilly` 16,
  `d'aujourd'hui` 3, `dos` 3, `assieds-toi` 2, `l'h` 2, `qu'hier` 2, et le
  filigrane `bibebook` 14). Le défaut **ne touche donc pas que les prénoms** :
  c'est **tout mot** que le dictionnaire anglais revendique. *Piper est touché
  aussi*, plus discrètement : son phonémiseur (`piper/phonemize_espeak.py`)
  **retire** les marques de langue, donc **pas de syllabes en trop**, mais il garde
  **la prononciation anglaise** (`Marthe` → *marth* avec le « th », mesuré le
  20/09/2026). *Réserve honnête* : Edge TTS, Kyutai, XTTS et NeuTTS ne passent
  **pas** par espeak-ng → non concernés (à confirmer à l'oreille).
  *Remède proposé (**niveau 3** : ça change ce qui est entendu)* : une **table de
  prononciation** (mot → graphie française : `Andrea → Andréa`, `Marthe → Marte`,
  `Arthur → Artur`, `Nathan → Natan`…), appliquée **au texte parlé seulement** —
  le texte affiché ne bouge pas, exactement le patron déjà en place pour les
  abréviations (`_expand_abbreviations`) et les capitales. À brancher pour
  **Kokoro et Piper** uniquement, dans `_clean_text()`. **Deux pièges connus à
  traiter** : (1) monter `VERSION_CACHE` (14 → 15), sinon les phrases déjà
  écoutées resservent l'ancien défaut — la leçon du 17/09 ; (2) chaque entrée de la
  table doit être **mesurée au phonémiseur** avant d'être gardée, puis validée par
  une **écoute A/B**.
  *Preuve, lot d'écoute et outil* : ils vivent dans l'atelier **NIMM Voix**
  (`sorties/diagnostic_prenoms_20260920/`, `scripts/tester_prenoms_kokoro.py`,
  lanceurs `TESTER_PRENOMS_KOKORO.cmd` et `CHERCHER_PRENOMS_DUN_LIVRE.cmd`) ; la
  démonstration complète est écrite dans son `ARCHITECTURE.md`, section « Défaut de
  prononciation des prénoms ».
  *Étape 2, après la table* : un outil qui **scanne un livre** et propose la liste
  des mots à corriger (« 12 mots à corriger dans ce livre, voici lesquels ») — le
  scanner existe déjà côté NIMM Voix.
  **Rappel de gouvernance** : Laurent a choisi le **20/09/2026** de **documenter
  d'abord, sans coder** — la correction n'est pas lancée.

- [ ] **RSVP — les mots longs débordent du cadre** (idée du 21/08/2026, portée ici
  le 22/09/2026 depuis `ARCHITECTURE.md`) : certains mots (« traitements »,
  « appréhendé »…) sortent légèrement du cadre sur mobile (`#rsvp-word`, police
  à `2.6rem`). À faire : réduire un peu la police, ou la réduire
  **dynamiquement** selon la longueur du mot affiché.

- [ ] **RSVP — le fondu de contexte à l'arrêt est confus** (idée du 21/08/2026,
  portée ici le 22/09/2026 depuis `ARCHITECTURE.md`) : le texte de fondu
  (`#rsvp-fade-text`) se superpose au chapitre visible derrière, plusieurs
  colonnes de texte se chevauchent, la lisibilité en souffre. À revoir : fond
  plus opaque derrière le texte de fondu, et/ou repositionnement pour ne plus
  recouvrir le texte du lecteur.

### Retours d'écoute du 22/09/2026 (22/11/63, chapitres 10 et 11) — la moisson

Laurent a écouté « quelques heures » du livre 28 (chapitres 10 et 11) : « voilà la
première moisson, mais à vrai dire ça se fait de plus en plus rare ». **Six causes
distinctes**, toutes **mesurées** le 22/09/2026 par des outils jetables en lecture
seule (`_moisson_22_11_63.py`, `_moisson_motifs.py`, `_moisson_incise_proto.py`,
`_preuve_candidat.py`, `_voix_narrateur.py`).

- [ ] **1. Incises de participe et d'auxiliaire — l'incise qui dit QUI parle est
  lue par le PERSONNAGE** (cas signalé : « – Annette Founijello, m'a-t-elle
  répondu. », dite par la fillette déguisée). C'est la famille de l'item
  « incise isolée sans virgule » du 19/09 (ci-dessus), mesurée ici **à l'échelle
  du livre** : **134 phrases** dans 22/11/63 (0,53 % du livre), dont **114
  terminales** ; **697** dans Shantaram (2,30 %), 6 dans le tome 5, 3 dans
  Notre-Dame de Paris, 8 dans le chapitre d'essai. *Cause* : la liste `VERBES`
  connaît « dit / répondit », mais **pas les participes** (« répondu »,
  « recommandé », « confirmé »), **pas l'auxiliaire** (« m'a-t-elle … »,
  « lui ai-je … ») et **pas le pronom devant le verbe** (« me dit Annette »).
  *Prototype mesuré le 22/09/2026* (règle candidate, **rien n'a été modifié**) :
  il retire exactement les deux phrases entendues → « – Annette Founijello. » et
  « « Merci, monsieur. », et rattrape au passage « – Baissez le ton », lui ai-je
  recommandé. » → « – Baissez le ton ». ».
  *Deux défauts PRÉEXISTANTS que la règle rendrait plus fréquents — à trancher* :
  (a) la **virgule de jonction** disparaît quand l'incise est coupée au milieu
  (« Hé, a-t-il dit en ricanant, on n'est jamais assez prudent ! » → « Hé on
  n'est jamais assez prudent ! ») ; (b) un **complément long** reste emporté avec
  l'incise (« …, a-t-elle dit d'une voix posée en me regardant tout en rêvant à
  autre chose. » → « … magnifique »). Ce sont **les comportements déjà validés le
  18/09** sur « , dit-il, » : la règle n'en invente pas de nouveaux, elle les
  applique à des formes qu'elle ratait. *À faire* : étendre `incises.py`,
  **incrémenter `VERSION_CACHE`** (le texte parlé change), rejouer le test adverse
  et un banc d'écoute. **Sans re-cast** : l'incise est traitée à la lecture
  (retirée, ou confiée au narrateur — voir l'item 1bis juste après).
  **✅ LIVRÉ le 24/09/2026 au soir, pour tout sauf une forme** : l'auxiliaire
  (« m'a-t-elle répondu », « ai-je répondu »), le participe (« a-t-il confirmé »),
  le **sujet « je »** et l'incise en tête à pronom (« demanda-t-elle. ») sont
  désormais reconnus — voir « LE CORRECTIF D'INCISES, LIVRÉ » plus haut pour les
  chiffres avant/après, le test et la mesure. **Ce qui reste ouvert ici** :
  l'**objet + verbe + NOM** (« , me dit Annette Founijello. »), seul morceau de la
  famille encore laissé de côté. *Bonne nouvelle sur le reste du constat* : les
  « deux défauts PRÉEXISTANTS » annoncés plus haut (virgule de jonction, complément
  long) sont bien ceux de la règle validée le 18/09 — **aucun nouveau** n'a été
  introduit (mesure : ZÉRO effet de bord sur 30 343 phrases).

- [ ] **1bis. OÙ SE PREND LA DÉCISION : incise MUETTE ou incise AU NARRATEUR ?
  (réflexion de Laurent, 22/09/2026 — la plus importante de la session)** —
  « Entre un Monte-Cristo, où elles sont inutiles la plupart du temps, et Stephen
  King, c'est tout à fait différent : quand il écrit des « j'ai dit », ça fait
  partie du récit, plus que des « dit untel » dans Monte-Cristo. Reste à savoir
  où on place ça… »
  **Ce qui débloque la question (constat technique du 22/09/2026)** : les deux
  comportements sont possibles **sans re-cast, sans re-découpage, et sans toucher
  aux index d'attribution**. Le lecteur construit **déjà** des unités audio plus
  fines qu'une phrase pour les phrases longues (`_buildPlaylist` /
  `_splitLongSentence`, `frontend/app.js`, `SPLIT_SENTENCE_CHARS`) : chaque unité
  porte son propre texte, sa voix, sa hauteur et sa vitesse, et **toutes gardent
  le même index de phrase** (le curseur reste posé sur la phrase). Traiter une
  incise n'est donc qu'une **variante de ce découpage** : soit on ne pousse pas le
  morceau (elle est **muette**), soit on le pousse avec la **voix du narrateur**.
  Environ 15 lignes dans la page ; le cache audio prend chaque morceau
  séparément, donc rien à migrer.
  **Où placer ce réglage — trois pistes, à trancher** :
  - **(A) Par livre, deux positions** (« incises muettes » / « incises au
    narrateur »), dans le menu du lecteur, à côté de la voix du narrateur — qui
    est **déjà** un réglage par livre (`books.narrator_voice`). Simple,
    prévisible, et c'est Laurent qui tranche à l'oreille, une fois par livre.
  - **(B) Le même réglage + une règle automatique** : incise au « je » (récit du
    narrateur-protagoniste) **gardée**, incise sur un tiers (« m'a-t-elle
    répondu », « dit Morrel ») **muette**, le réglage restant là pour forcer.
    Plus confortable, mais c'est une heuristique à régler et à mesurer.
  - **(C) Aucun réglage** : tout muet (comportement d'aujourd'hui) ou tout au
    narrateur. À n'envisager que si le réglage par livre s'avère inutile à l'usage.
  ✅ **DÉCIDÉ par Laurent le 22/09/2026 : (A) PAR LIVRE, AVEC UN BOUTON** —
  « Idéalement un bouton (dans casting) avec « incises lues » ou « incises non
  lues » […] la règle est bonne pour le moment, les incises à la 1ʳᵉ personne sont
  bonnes : inexistantes dans Monte-Cristo, et faisant partie de la narration dans
  22/11/63. »
  *Pourquoi un bouton et pas une règle automatique — MESURÉ le 22/09/2026*
  (outil `_moisson_profil_incises.py`, part des incises au « je » sur tous les
  livres castés) :

  | Livre | incises | dont au « je » | ce que l'oreille de Laurent dit |
  |---|---|---|---|
  | Monte-Cristo t. 5 | 788 | **1 %** | « inexistantes » ✔ |
  | Monte-Cristo t. 6 | 596 | **0 %** | idem ✔ |
  | Notre-Dame de Paris | 772 | **0 %** | idem ✔ |
  | Shantaram | 717 | **51 %** | récit à la 1ʳᵉ personne ✔ |
  | **22/11/63** | 274 | **25 %** | « font partie de la narration » ✔ |

  **Le seuil automatique est un piège** : un critère naïf (« plus de 30 % au
  "je" ») classerait 22/11/63 en « roman classique » — c'est-à-dire **le contraire
  de ce que Laurent entend** sur le seul livre dont on parle. Le profil doit donc
  **informer** (« ce livre : 274 incises, dont 25 % au "je" »), **jamais trancher**.
  C'est la réponse honnête à « pour savoir à l'avance sur un livre inconnu, c'est
  impossible » : on ne saura pas, mais on peut montrer les nombres.

  *Emplacement retenu — avis de Cline* : le réglage vit **par livre**, comme
  `books.narrator_voice`, donc **dans le menu du lecteur, à côté de la voix du
  narrateur** (`#settings-menus`, `frontend/index.html`) — c'est là que sont déjà
  la voix et la vitesse du narrateur, et c'est le menu qu'on a sous les yeux **au
  moment où l'on entend le défaut**. Le libellé doit dire QUI lit (sinon « lues »
  ne dit rien) : **« Incises : muettes » / « Incises : lues par le narrateur »**.
  Si Laurent veut le bouton **aussi** dans la fenêtre du casting : possible, et
  sans risque de divergence — ce serait **la même valeur**, vue de deux endroits,
  pas deux réglages.

  ⚠️ **LE PIÈGE À ÉVITER, identifié le 22/09/2026** (sinon la fonction paraîtrait
  cassée) : aujourd'hui le serveur retire les incises **dans la synthèse**
  (`_clean_text` → `retirer_incises`) et une phrase qui n'est **qu'une incise**
  devient un **silence** (`_est_incise_seule`, `main.py`). En mode « lues », le
  morceau-confiance envoyé au serveur serait donc **muet**. Il faut un **drapeau
  explicite** sur la requête de synthèse (« ne retire pas les incises ici »).
  ⚠️ **À écouter avant de généraliser** : un morceau séparé = un **micro-silence**
  possible à la jonction, et sur ce morceau c'est la **vitesse du menu** (celle du
  narrateur) qui s'applique, pas celle du personnage. C'est ce que le banc
  d'écoute servira à juger.

  **Ordre des travaux, mis à jour après la décision** :
  **(1)** le réglage par livre + le bouton (l'audio change : c'est le chantier) ;
  **(2)** un **banc d'écoute** des deux positions sur les vraies phrases, pour
  juger à l'oreille (si « lues » déçoit, il reste « muettes ») ;
  **(3)** l'**item 1** (les formes manquantes) : il devient alors **sans risque**,
  puisque le comportement est un choix par livre — et les 134 incises de 22/11/63
  suivront le réglage choisi pour ce livre.

  ✅ **LIVRÉ le 22/09/2026 (étape 1)** — réglage par livre, bouton, et rien d'autre :
  - **Base** : colonne `books.incises_narrateur` (0 = muettes, 1 = lues), ajout non
    destructif, **défaut 0** → aucun des 10 livres déjà castés ne change de
    comportement tant que le bouton n'est pas touché.
  - **Serveur** : `PUT /api/books/{id}/incises` (enregistre le réglage pour le
    livre) et `GET /api/books/{id}/chapter/{i}/incises` (renvoie les positions des
    incises du chapitre). **C'est le SERVEUR qui calcule les positions**
    (`modules/incises.py`) : la page n'applique aucune règle, elle coupe aux
    positions reçues — donc une seule copie de la règle, et l'item 1 profitera à la
    lecture sans toucher au JavaScript.
  - **Le piège du silence, évité** : `/api/tts` reçoit un drapeau `incise_a_lire`.
    Sans lui, un morceau qui n'est qu'une incise (« , dit-il. ») est remplacé par un
    court silence (`_est_incise_seule`) — vérifié le 22/09/2026 sur `, fit-il
    d'une voix sifflante.` : **SILENCE** sans le drapeau, **dit** avec. La décision
    est isolée dans `_doit_taire_l_incise()`, donc testable sans lancer de moteur.
  - **Page** : bouton `#incises-btn` dans la barre du lecteur, juste après « Vider
    le cache » — son libellé PORTE l'état (« 🔇 Incises : muettes » / « 🗣️ Incises :
    lues par le narrateur »). Il enregistre le choix pour le livre et **relance la
    lecture depuis la phrase en cours** (même mécanisme que le changement de voix
    d'un personnage). Le découpage se fait dans `_morceauxDeLaPhrase` : la phrase
    est coupée aux positions reçues, l'incise part avec la **voix du narrateur**,
    et tous les morceaux gardent le même `sentIdx` (le surlignage ne bouge pas).
  - **Invariant vérifié** : les morceaux **reconstruisent la phrase à l'identique**
    (aucun caractère perdu). Un premier jet perdait le point final d'une incise
    terminale — trouvé par le test, corrigé (la ponctuation orpheline est
    rattachée au morceau voisin au lieu d'être jetée).
  - **Tests** : `_test_morceaux_incises.py` (bout en bout sur le vrai chapitre 10
    de 22/11/63 : colonne, positions, reconstruction, drapeau) — et surtout un
    **test de PARITÉ Python / JavaScript** : le script extrait la VRAIE fonction
    `_morceauxDeLaPhrase` de `frontend/app.js`, la fait tourner sous `node`
    (`_test_morceaux_js.js`) et compare les morceaux un par un. Deux tests de la
    suite ont été mis à jour pour la nouvelle dépendance, sans rien assouplir :
    `test_vitesse_personnage.js` (il **extrait** désormais les vraies fonctions
    `_voixDuNarrateur` et `_morceauxDeLaPhrase` au lieu d'ignorer qu'elles
    existent) et `test_chargement_chapitre.js` (témoin pour le chargement
    d'incises, pour ne pas fausser son compteur d'appels réseau). **Suite
    complète au vert.**
  - **Banc d'écoute LIVRÉ (étape 2)** : `test_voix/LANCER_BANC_INCISES.bat`
    (double-clic) → dossier `test_voix/ecoute_incises_<date>/` avec les WAV
    numérotés, un `index.txt` (ce qu'on demande) et `ECOUTER_LE_LOT.cmd`. Un lot
    a été fabriqué **le 22/09/2026 à 23h13** (14 fichiers) → **écouté et jugé par
    Laurent** (verdict ci-dessous). Chaque fichier passe par le **vrai chemin du
    lecteur** (`/api/tts` avec
    le drapeau `incise_a_lire`, collage des morceaux comme la page), et le banc
    **prévient** si le serveur en marche ne connaît pas encore le drapeau (sinon il
    produirait des incises muettes en croyant tester « lues »).
  - **Premiers enseignements du lot** (à confirmer par l'oreille) :
    (a) en « muettes », `– Ouais, fit-il d'une voix sifflante.` perd **tout** le
    « fit-il d'une voix sifflante » — 0,50 s au lieu de 2,66 s. C'est le
    comportement validé le 18/09 (l'incise part avec son complément), mais on le
    voit ici **en secondes** ;
    (b) quand le personnage est chez un moteur et le narrateur chez un autre
    (**Piper 22 050 Hz / Kyutai 24 000 Hz**, cas de la fillette), les morceaux **ne
    peuvent pas être collés** : le lecteur les joue un par un, et un petit silence
    reste possible à la jonction. Le banc écrit alors **B1, B2** ;
    (c) quand le personnage a la **même voix que le narrateur** (Jake Epping dans
    22/11/63, récit à la 1ʳᵉ personne), « lues » ne change presque rien : c'est
    rassurant, le réglage ne dégrade pas ce livre-là.
  - *Piste notée au passage* : **un seul format audio en sortie du serveur**
    (rééchantillonner chaque moteur en 24 000 Hz mono 16 bits) permettrait de coller
    **aussi entre deux moteurs**. Le lecteur y gagnerait ses morceaux longs (donc la
    modale Android, correctif du 20/09/2026) dès qu'un dialogue change de moteur —
    ce qui arrive **déjà** aujourd'hui entre deux phrases. À ouvrir un jour.
  - **VERDICT DE LAURENT (22/09/2026, à l'écoute du lot)** : « je trouve que c'est
    plus immersif, même si c'est un peu moins qualitatif ». → Pour 22/11/63, la
    décision est **« incises lues par le narrateur »**. Le défaut reste « muettes »
    partout ailleurs : **aucun autre livre ne change sans décision**.
    *Restent sans réponse* les deux questions de détail du banc (petit silence à la
    jonction, vitesse du narrateur sur le morceau d'incise) : rien de gênant n'a
    été signalé, à confirmer à la prochaine écoute.
  - **Reste à faire** : l'**item 1** (étape 3 : les formes d'incises manquantes,
    134 phrases dans 22/11/63).

- [ ] **7. Baisser la fréquence audio fait-il GAGNER en réactivité ?**
  (question de Laurent, 22/09/2026 : « je suis sur un casque audio, ce n'est pas ma
  priorité : si on baisse la fréquence, est-ce qu'on gagne en réactivité ? »)
  **Réponse : non, pas chez nos moteurs.** La fréquence est une propriété du
  **modèle entraîné**, pas un curseur d'exécution : XTTS v2 = **24 000 Hz** natif
  (la chaîne de préparation des extraits le confirme), Kokoro = **24 000 Hz**,
  Kyutai = **24 000 Hz**, Piper = **22 050 Hz** — ces deux derniers mesurés au banc
  des incises du 22/09/2026 (c'est même ce qui empêche de coller un morceau Piper et
  un morceau Kyutai). La vitesse de génération suit **deux** choses : la **taille du
  modèle** et la **durée de parole produite** (donc la longueur du texte) — jamais
  la fréquence de sortie. Repère déjà mesuré : Kyutai calcule **×3,3 plus vite que
  le temps réel** sur la RTX 4060 (27,4 s d'audio en 8,3 s, soit **1 h d'audio
  ≈ 18 min de calcul**).
  **Là où une fréquence plus basse gagne vraiment : le TRANSFERT.** WAV 24 000 Hz
  mono 16 bits = **48 ko/s** (≈ 2,9 Mo/min) ; 16 000 Hz = 32 ko/s ; **MP3 32 kbit/s
  = 4 ko/s**, soit **12 fois moins**. Sur le téléphone à travers le tunnel Tailscale,
  c'est le seul levier que la fréquence ouvre — et il est mesurable.
  *En pratique, la réactivité se joue ailleurs* : le **choix du moteur** (Piper et
  Kokoro sont bien plus rapides que Kyutai 1,6B), la **longueur de la phrase**, et
  surtout le **cache + le préchargement**, déjà en place — on n'attend plus au fil
  du chapitre. Le seul moment où un moteur lent se paie est la **première** écoute
  d'un chapitre (constat déjà écrit, chantier NeuTTS, item 3).
  *Piste à ouvrir un jour, si Laurent le veut* : envoyer l'audio en **MP3 bas débit**
  au lieu du WAV quand la lecture passe par le tunnel (gain de **transfert**, pas de
  génération). À mesurer avant de promettre quoi que ce soit.
  *Outil prêt* : `_mesurer_vitesse_moteurs.py` — il **chronomètre les moteurs** sur
  la même phrase neuve (Piper, Kokoro, Kyutai, Edge) et rapporte le rapport
  « × temps réel », avec le poids du WAV et sa cadence. **Non lancé le 22/09/2026 à
  23h20 : NIMM était éteint** (serveur absent sur le port 8081). À lancer une
  prochaine fois, serveur allumé, pour avoir les chiffres de la machine.
    ⚠️ **Pour l'essayer maintenant : relancer NIMM** (START.bat) — le serveur en
    marche ne connaît pas les nouveaux points d'entrée.
  *Note utile* : dans 22/11/63, une incise au « je » est lue par la voix de
  **Jake Epping**, et `books.narrator_voice` porte **la même voix** — donc
  « garder » ou « confier au narrateur » ne change rien à l'oreille **dans ce
  livre**. La différence s'entend sur les incises de **tiers** (le cas Annette).

- [ ] **2. Narration ENTRE TIRETS au milieu d'une réplique — lue par le
  personnage** (cas signalé : « – il a brandi la baïonnette devant son visage pâle
  aux traits tirés –, « ce sera moi. »). **Mesure : 1 phrase sur 25 216** dans
  22/11/63. Deux raisons de ne pas ouvrir le chantier maintenant : le découpage ne
  coupe pas À L'INTÉRIEUR d'une réplique, et le lecteur construit **une unité
  audio = une phrase, avec une seule voix** (`_voiceForSentence`, `app.js`) ;
  couper la phrase demanderait de **remigrer les 25 216 index** d'attribution pour
  une seule phrase. *Piste, pas ce soir* : mesurer la fréquence du motif dans les
  autres livres avant d'ouvrir quoi que ce soit.
  ⏸️ **SANS RÉPONSE de Laurent au 22/09/2026** : dans la question du « 🔗 même
  voix », il n'a tranché que la case « même voix » (voir item 4). Cet item reste
  donc **ouvert** — à reposer quand le sujet reviendra (il ne coûte rien tant qu'on
  ne l'ouvre pas : **1 phrase sur 25 216** dans 22/11/63).

- [ ] **3. Genre des petits rôles : une fillette lue par une voix d'homme** — la
  « Fillette déguisée » (6 répliques, donc < 8 = petit rôle) porte le genre **H**
  dans la fiche, donc la voix générique **Pierre** (`piper:upmc:1`). Le livre
  compte **86 petits rôles** (67 en voix homme, 19 en voix femme) : le mécanisme
  marche, c'est le **genre de la fiche** qui est faux. Le modèle s'est trompé, et
  le repli `deviner_genre` ne rattrape rien : il connaît « fille », « jeune
  fille », mais **pas « fillette »**, ni « gamine ». Deux correctifs indépendants :
  (a) compléter `_MOTS_F` (`fillette`, `gamine`, `petite fille`, `demoiselle`,
  `nourrisson`…) — gratuit et sans re-cast, mais **ne corrige que les castings
  FUTURS** (la fiche de ce livre restera « H ») ; (b) **dans l'application, le
  genre d'un personnage n'est pas modifiable** : seule sa VOIX l'est (vérifié le
  22/09/2026 : aucun point d'entrée ne touche `cast_fiche`).
  ✅ **DÉCIDÉ par Laurent (22/09/2026) : (a) seulement.** On complète les mots
  manquants de `_MOTS_F` (`modules/voice_casting.py`) — `fillette`, `gamine`,
  `petite fille`, `demoiselle` — et **PAS** de boutons ♀ / ♂ dans la fenêtre du
  casting pour l'instant.
  *Conséquence assumée* : la fiche de 22/11/63 restera « H » (ce sont les castings
  FUTURS qui seront mieux devinés) ; la fillette garde donc Pierre **jusqu'à ce que
  Laurent lui donne une voix à la main** — ce qui reste possible sans code.
  *À faire (petit item, sans risque)* : compléter la liste, puis relancer
  `test_voix/test_reprise_casting.py` (il vérifie `deviner_genre`) et la suite.

- [ ] **4. Deux noms pour la même personne : « Col-bleu sans bretelles » et
  « Bill Turcotte »** — Laurent s'étonne que Bill Turcotte ne soit étiqueté que
  sur la **dernière** phrase du passage. **Ce n'est pas un bug** : le narrateur
  décrit le personnage (« le col bleu sans bretelles ») avant de le nommer, et
  l'incise « grinça Bill Turcotte » donne le nom au modèle — d'où **une étiquette
  par phrase**. Le regroupement 🔗 est déjà en base (`Bill Turcotte → Col-bleu
  sans bretelles`), c'est le travail de Laurent. Ce que 🔗 ne fait pas, par choix
  (les pseudos du *Comte* gardent leur voix) : **il ne réunit pas les voix**. Ici
  les deux sont le même timbre (`kokoro:am_onyx`) mais à **+0 Hz / +4 Hz** — d'où
  un léger changement en pleine scène.
  ✅ **DÉCIDÉ par Laurent (22/09/2026) : OUI, une case « même voix » au moment du
  🔗.** Contrat retenu : la case est **facultative et décochée par défaut** — 🔗
  continue donc de réunir les noms SANS toucher aux voix (ce qu'il faut pour les
  pseudos du Comte de Monte-Cristo) ; **cochée**, elle aligne la voix, la hauteur et
  la vitesse de l'alias sur celles du nom principal (le cas Bill Turcotte /
  Col-bleu : +0 Hz d'un côté, +4 Hz de l'autre aujourd'hui).
  *À faire* : ajouter l'option à `POST /api/books/{id}/cast/group` (même alignement
  que le regroupement automatique, voir `/cast/autogroup`) + la case dans la fenêtre
  du casting.

- [ ] **5. « George Amberson » n'existe pas comme personnage — et c'est une
  bonne nouvelle** — question de Laurent (22/09/2026) : « je vois Jake Epping,
  mais pas Georges Amberson, alors que les 2 devraient être présents, non ? »
  Vérifié dans **toute la base** : **0 ligne** contenant « Amberson » dans
  `voices`, `cast_fiche` et `speaker_attribution`. Le modèle a gardé **« Jake
  Epping »** d'un bout à l'autre du livre, alors que d'autres personnages
  l'appellent « monsieur Amberson » dans le texte. Conséquence : un seul nom,
  **une seule voix** — c'est le résultat SOUHAITÉ (sinon il aurait eu deux voix,
  comme Bill / Col-bleu). L'item ouvert du 19/09 est donc **déjà réglé dans ce
  livre** : `books.narrator_voice` vaut **la voix de Jake Epping**
  (`kyutai:1770_1028_000036-0002`), aussi pour la narration. À revérifier le jour
  où un autre récit à la 1ʳᵉ personne sera casté.

- [ ] **6. Le modèle du casting peut-il PROPOSER les alias ? (idée de Laurent,
  22/09/2026)** — oui, et c'est presque gratuit : la Passe 2 du casting reçoit
  **déjà** la fiche complète (176 noms pour ce livre) et renvoie **déjà** une table
  de `fusion` pour les doublons d'écriture (`_build_passe2_prompt`). Ajouter une
  liste d'**alias proposés** (« Col-bleu sans bretelles » = « Bill Turcotte »,
  avec la raison) **ne coûte aucun appel supplémentaire** sur un nouveau casting ;
  pour un livre déjà casté, un petit appel séparé (outil `_PAYANT_…` + `--je-paie`,
  comme les autres appels facturés). Les propositions iraient dans
  `character_aliases` — la table du 🔗 — donc visibles en retrait sous le nom
  principal et **détachables d'un clic (✂)**, et **jamais appliquées sans
  validation** : un alias faux, c'est deux personnes différentes qui partagent une
  voix au re-cast.
  ✅ **DÉCIDÉ par Laurent (22/09/2026) : ON OUVRE LE CHANTIER**, et les propositions
  seront **affichées dans la table du 🔗** — rangées sous le nom principal, avec ✂
  pour détacher — donc **jamais appliquées sans sa validation**.
  *À faire, dans cet ordre* : (1) étendre la **Passe 2** (aucun appel en plus sur un
  nouveau casting) ; (2) un outil **`_PAYANT_...`** pour un livre **déjà casté**
  (garde-fou `--je-paie`, comme les autres appels facturés) ; (3) l'affichage des
  propositions en attente dans la fenêtre du casting.
  **À faire APRÈS l'étape 3** (les incises) : un chantier à la fois.
  **📌 QUESTION DE LAURENT DU 15/10/2026, ET RÉPONSE MESURÉE.** Sa crainte, mot pour mot : « *si c'est un livre que je ne connais pas, je ne pourrai pas le caster à la main ; est-ce que le LLM peut, en se basant sur les données sur internet, coller les bons surnoms aux noms ?* » **Trois faits vérifiés dans le code et dans les tomes, ce jour-là :**
  1. **Internet : non, pas aujourd'hui.** Notre appel Gemini est un simple `generateContent` (`modules/voice_casting.py`, `_call_gemini`) — **aucun outil de recherche** n'est transmis dans le corps de la requête. Ce n'est pas grave pour les œuvres connues (*Le Trône de Fer*, Dune, Harry Potter…), que le modèle **sait déjà** dans ses poids ; et pour un roman obscur, **Internet n'en dirait rien non plus**.
  2. **La preuve est dans le TEXTE, et elle suffit souvent.** Mesure du 15/10/2026 sur le tome 13 (occurrences du vrai nom **dans le chapitre surnommé**) : `Le domestique du marchand` → **« Quentyn » 48 fois** ✅ ; `Le lord perdu` → **« Griff » 54 + « Connington » 9** ✅ ; mais `SCHLINGUE` → **« Theon » 1 seule fois** (chapitre 25) et **0 au chapitre 17** ❌ — c'est le **suspense voulu** du livre (l'identité de *Reek* est cachée). **Conclusion** : un **seuil de 3 mentions dans le chapitre** tranche proprement ces trois cas — au-dessus, le rattachement se **prouve tout seul, sans LLM, sans Internet, gratuitement** ; en dessous, le texte ne dit rien, et c'est **là** que le LLM sert.
  3. **L'échelle du problème, pour cette saga** : une **quinzaine de surnoms en tout** (`LE PROPHÈTE`, `LE CAPITAINE DES GARDES`, `LA FILLE DE LA SEICHE`, `LE NOYÉ`, `LE RAVISSEUR`, `LE FAISEUR DE REINES`, `LE CAPITAINE DE FER`, `LE CHEVALIER SOUILLÉ`, `ALAYNE`, `CAT DES CANAUX`, `SCHLINGUE`, `Le lord perdu`, `Le domestique du marchand`). Et comme **le casting est partagé entre les tomes** (`books.saga`), **une table de 15 lignes sert les 15 tomes** : le « à la main » est donc à l'échelle de la **saga**, jamais du chapitre.
  **L'ordre retenu** (à mener avec l'étape 2 du chantier « narrateur par chapitre ») : **(a)** le rattachement **par le texte** d'abord — gratuit, prouvable, seuil de 3 mentions ; **(b)** le **LLM en second**, avec obligation de **citer l'extrait qui prouve**, pour les surnoms qui ne vivent que dans un titre de chapitre ; **(c)** un **écran de validation** : les propositions s'affichent, Laurent accepte ou jette. **Honnêteté** : sur un roman inconnu de tous, le modèle **inventera** de temps en temps — c'est sa nature. Le garde-fou n'est pas la confiance dans le modèle, il est ailleurs : **rien ne s'applique sans validation**, le repli est **sûr** (le narrateur du livre lit le chapitre) et l'erreur est **réversible d'un clic (✂)** — au pire, 2 ou 3 chapitres avec la voix du voisin.


- [ ] **🎬 Une annonce d'accueil quand le moteur se met en route** (idée de Laurent,
  29/09/2026, à noter pour plus tard). Ses mots : « Faire une petite phrase
  d'intro, quand le moteur doit charger, pour faire patienter — par exemple avec
  Edge pour la réactivité — insérer le nom du roman ou le chapitre dans
  l'annonce. Genre : *Les acteurs se mettent en place, [titre du livre,
  chapitre] va bientôt commencer* — si c'est le début du livre — *reprendre* — si
  c'est dans un chapitre — *bonne écoute.* »
  **Ce qui existe déjà, et qui sert de base** : le **message parlé hors ligne**
  (`MESSAGE_HORS_LIGNE`, 15/09/2026) — préparé **au lancement de la lecture**
  avec la voix du narrateur, gardé en mémoire sous forme de blob, puis joué
  pendant une coupure réseau. L'idée est une **variante d'accueil** : le même
  mécanisme, un autre texte, un autre moment.
  **Les questions à trancher, dans l'ordre** :
  1. **Quand exactement ?** Trois attentes possibles au lancement : le
     **chargement du moteur** (1,6 à 2,3 s pour qwentts.cpp), la **préparation du
     message hors ligne** (une synthèse Edge au lancement), et surtout le
     **premier appel d'une voix** (~10 s chez Qwen, le temps de préparer son
     empreinte — c'est ce que Laurent a trouvé long le 28/09). C'est ce dernier
     cas qui justifie le plus l'annonce ;
  2. **Quelle voix ?** Laurent propose **Edge** (réactivité, en ligne, français).
     À noter : si le réseau est coupé au lancement, Edge ne répond pas — il faut
     donc préparer l'annonce **avant** d'en avoir besoin (comme le message hors
     ligne) et savoir s'en passer sans erreur ;
  3. **Commencer ou reprendre ?** L'information est en base (progression du
     livre) : début du livre, début d'un chapitre, ou reprise en plein chapitre —
     trois formulations, à écrire **avec Laurent** (c'est son texte qui compte) ;
  4. **Ne pas retarder la lecture** : l'annonce ne doit se jouer que si l'attente
     dépasse un seuil (un moteur rapide ne doit pas être « doublé » par un
     message inutile), et la première phrase prête doit pouvoir **la couper**.
  **Rien n'est décidé** : c'est une idée notée, pas un chantier ouvert.


## 🟠 Priorité 2 — Voix & casting
- [ ] 
- [ ] **🗣️ LES VOIX ÉTRANGÈRES QUI PASSENT DANS LE CASTING — et les voix à produire (idée de Laurent, 16/10/2026).** Ses mots : « *il va falloir que je fasse un tri dans les voix, il y a beaucoup de voix étrangères qui passent dans le casting, elles doivent être mal annotées par moi je pense* », et « *il va falloir que je me mette à la production de voix pour enrichir le casting* ». **Deux chantiers jumelés, dans cet ordre :**
  1. **LE TRI.** La règle en vigueur (20/09/2026, voix à accent) est : une voix étrangère est **classée « étranger » et notée 0 étoile**, ce qui l'**écarte du casting automatique** tout en la gardant **choisissable à la main**. Si elles passent quand même, c'est donc que leurs **notes d'écoute sont absentes ou fausses** (0 étoile non appliquée). La chaîne existe déjà : l'écran « Écouter les voix » (critères fixes : âge, timbre, débit, **accent**, registre), `test_voix/_etat_annotations_voix.py` et le pont `_appliquer_annotations_voix.py` (+ `APPLIQUER_LES_NOTES_D_ECOUTE.bat`).
  2. **LA PRODUCTION.** Enrichir la garde-robe de voix françaises (`qwen_tts_service/voix/`, **201 extraits au 10/10/2026**) : la recette et les droits sont chez NIMM Voix, et le geste se fait **dans l'autre atelier**.
  **PREMIÈRE ÉTAPE, ensemble et SANS RIEN CHANGER** : un **état des lieux** des voix de la garde-robe — combien sont marquées **« étranger »**, chez quels moteurs, avec quelles étoiles, et surtout **lesquelles sont réellement attribuées à un personnage** dans un livre déjà casté (c'est là que ça s'entend). `_etat_annotations_voix.py` en fait déjà une partie ; il faudra le croiser avec la table `voices`. **Ensuite seulement**, on décidera : re-noter, écarter, ou produire des remplaçantes françaises.
  **✅ MISE À JOUR DU 21/11/2026 — l'état des lieux est fait, et la règle du « dernier recours » est EN SERVICE.** Question de Laurent, mot pour mot : « *est-ce que les voix, même celles qui ont un tag Rôle qui n'est pas rempli, peuvent quand même être sélectionnées comme des voix de personnages par le casting ? La logique que j'aimerais, c'est que la qualité prime, puis le rôle étranger doit être conditionné au fait qu'un personnage est explicitement "vu" comme étranger. Un accent qui correspond au personnage.* »
  *Ce qui était vrai* : un `role` **vide** n'a jamais rien empêché (`_voix_reservee()` ne réserve que si le rôle est rempli). *Le trou trouvé* : le **pool par paliers** (`_pool_par_paliers`, qui remplit `DEDICATED_VOICES_F/M` pour `assign_voices(par_criteres=False)`) ne regardait **pas** les annotations de rôle — contrairement au re-cast par critères, qui les filtre depuis le 16/09/2026. *Mesure* : le pool automatique compte **137 voix**, dont **69 `role=etranger`** ; le pool par paliers en contient **31 de femme** et **33 d'homme** ; sur trois livres, **47 rôles dédiés** portaient une voix étrangère (Bran dans *Terrienne*, Lee Oswald et George de Mohrenschildt dans *22/11/63*, six dans *Shantaram*).
  *La règle livrée (choix de Laurent : « dernier recours »)* : les voix **`narrateur`, `etranger`, `secondaire`** passent **après toutes les autres**, dans chaque genre, et ce critère passe **avant** les paliers d'étoiles. **Aucune voix n'est retirée du pool** (un livre qui en a besoin les trouve encore : sur *22/11/63*, 33 rôles dédiés en gardent une, contre 40 avant) et elles restent **choisissables à la main**. Les rôles d'**âge** (`enfant`, `vieux`) ne sont pas concernés. Copie datée `modules/voice_casting.py.bak_avant_roles_en_dernier_20261121` ; vérifié par `test_voix/test_pool_casting.py` (**section 4 bis** nouvelle) et `test_voix/test_attribution_criteres.py` — **TOUT EST OK**. Le détail est dans ARCHITECTURE.md, section « 🎭 Les voix à rôle réservé passent en dernier ».
  **CE QUI RESTE SUR CET ITEM** : (1) la **seconde moitié de la logique de Laurent** — une voix étrangère ne devrait être **ouverte** que si le **personnage** est explicitement étranger ; les fiches du casting n'ont que `genre` et `age`, il faut donc une nouvelle donnée (case « étranger » dans la fiche, ou consigne au casting) ; (2) la **production de voix françaises** pour enrichir le pool (chantier de l'atelier NIMM Voix), d'autant plus utile maintenant que les étrangères sont repoussées en fin de pool.
**📋 LES 25 VOIX CML-TTS ET LA VOIX DE LA FAMILLE : LEURS NOTES D'ÉCOUTE NE
  REJOIGNENT PAS LE CATALOGUE** — décision de Laurent, 30/09/2026 : « on partirait
  sur B, on (tu) les réécrirais "à plat" comme pour toutes les autres ».
  *Le constat* : l'écran « Écouter les voix » range tes notes dans
  `data/annotations_voix.json` (fichier **local**, hors Git), tandis que ce que
  l'application **obéit** — menus, filtres, et la règle « 0 étoile = voix écartée
  du casting automatique » — est écrit dans les **catalogues**, c'est-à-dire dans
  le code (`modules/tts.py`, `main.py`). Le pont entre les deux est explicite
  (`test_voix/_appliquer_annotations_voix.py`, lancé par
  `APPLIQUER_LES_NOTES_D_ECOUTE.bat`), et il ne sait reconnaître une voix que sur
  les lignes dites « à plat » : celles qui portent `"id":`, `"gender":` et
  `"stars":` **sur la même ligne** — il remplace alors un seul nombre et un seul
  mot, sans jamais réécrire le reste de la ligne.
  *Pourquoi ça marche pour 157 voix et pas pour 26* : les voix `qwen:` des 157 sont
  **calculées** depuis `KYUTAI_VOICES + KOKORO_VOICES + POCKET_VOICES` — corriger
  l'original corrige donc la jumelle Qwen par ricochet. Mais les **25 `cml…`**
  sont écrites à la main dans `_VOIX_CML_30_09_2026` (forme compacte
  `("cml1649", "Berthe", "F", 3, "allemand")` : ni `"id":`, ni `"stars":` → le pont
  ne les voit pas) et la **voix de la famille** est un `QWEN_VOICES.append({...})`
  étalé sur **deux lignes** (le `"id"` sur l'une, `gender`/`stars` sur l'autre → il
  exige les trois sur la même ligne).
  *Ce que ça change, à savoir AVANT la prochaine session d'écoute de Laurent* : à
  l'écran, ses nouvelles étoiles **s'affichent** (l'écran privilégie toujours la
  note), mais la fiche officielle garde l'ancienne valeur — une voix mise à
  **0 étoile** resterait traitée comme 3 étoiles par le casting automatique.
  *Ce qui est décidé (option B)* : réécrire ces 26 entrées dans la **forme « à
  plat »** des autres, pour que le pont les voie **tout seul**, sans changer une
  ligne de l'outil. *Options écartées, gardées pour mémoire* : (A) reporter les 26
  **à la main** après chaque session d'écoute — simple mais à refaire à chaque
  fois ; (C) apprendre à l'outil les deux nouvelles formes — le plus de travail et
  le plus fragile (il devrait deviner quel nombre est l'étoile).

- [ ] **⚖️ DEUX PETITES DÉCISIONS DE VOIX, laissées en attente le 30/09/2026** —
  Laurent : « à voir plus tard », pour les deux.
  1. **Perrine** (`xtts:5830_4703_000037-0001`) et **Suzanne**
     (`xtts:7591_6742_000149-0002`) : leurs notes d'écoute XTTS n'ont **jamais**
     été migrées vers leurs jumelles `qwen:`. L'outil d'héritage écrit le
     30/09/2026 (`test_voix/_heriter_annotations_xtts_vers_qwen.py`) les écarte
     **volontairement** (constante `HORS_LOT_30_09`) : elles ne font pas partie du
     lot CML, et pour **Suzanne** les étoiles **divergent** (2 sur la fiche XTTS,
     3 au catalogue Qwen) — donc pas de report automatique : c'est une décision de
     Laurent. *Pour les migrer un jour* : retirer ces deux identifiants de la liste.
  2. **Lucie** (`cml2033`) : son libellé dit « accent anglais » (étiquette du
     14/09/2026) alors que sa fiche d'écoute dit `accent: neutre`. Incohérence
     héritée, non touchée le 30/09/2026 — **à trancher à l'écoute**.


- [ ] **🎯 « LE POURQUOI » DU CASTING : l'étiquetage, la source des défauts
  résiduels** — constat de Laurent, 23/09/2026 : « là on fait du cas par cas, ça
  contredit *l'esprit plutôt que la lettre* ; le LLM qui traite le casting
  n'arrive pas à attribuer correctement les rôles, alors qu'on lui mâche le
  travail. Peut-être qu'il faudrait réessayer, comme les choses ont changé, et
  peut-être améliorer le prompt. »
  *Ce que les mesures du jour disent* : l'étiquetage n'est **pas mauvais** — il
  se trompe sur **0,2 %** des phrases (173 morceaux de narration donnés à des
  personnages sur ~81 000). Mais ses erreurs se concentrent sur **cinq formes**
  typographiques que le prompt ne lui explique pas :
  1. **la réplique en tiret** (chez Dumas : 1ʳᵉ réplique entre `«`, suivantes en
     tiret) — prise pour un beat de narration (**79** cas) ;
  2. **le texte LU par un personnage** : testament, acte notarié, lettre de
     mourant, signalement de passeport, signature (**~15** cas sur le surplus
     R8) ;
  3. **le nom interpellé dans la réplique** : « que dites-vous donc là,
     damoiselle Oudarde Musnier ? » attribué à… Oudarde (Notre-Dame ch. 28) ;
  4. **le récit encadré** : le long récit de Bertuccio ou de Caderousse, où la
     narration appartient au personnage qui raconte ;
  5. **les pensées en italique** (22/11/63, Chevalier Errant) dont l'italique a
     disparu à l'extraction (piste non vérifiée : si l'ePub marque `<em>`/`<i>`,
     une étiquette « italique » par morceau rendrait ces cas décidables).
  *Les trois leviers, dans l'ordre de simplicité* : (1) **le découpage** —
  mâcher encore mieux (c'est gratuit et déjà bien avancé) ; (2) **le
  post-traitement** — nos règles R1..R8 corrigent l'aval ; (3) **le prompt** —
  lui apprendre ces cinq formes, avec les exemples réels qu'on a maintenant.
  *L'essai qui rendrait la réponse mesurable* : **re-caster un livre sur une
  copie** (le chapitre d'essai n° 37 existe pour ça ; les verrous « je garde »
  sont préservés), puis **comparer** les étiquettes avec les actuelles : combien
  de ces cinq formes restent ? Le chiffre avant/après tranche.
  *Document à écrire* (le pendant de `PROBLEMATIQUE_decoupage_voix.md`, pour le
  casting) : ce que le LLM reçoit, les cinq formes, les leviers, un jeu d'essai.
  **À faire à froid, une chose à la fois.**

- [ ] **🧪 MESURER LE CASTING IA SEUL, avant d'ajouter du contexte narratif** —
  protocole proposé par Claude (23/09/2026), à exécuter **avant** toute
  construction. *La question de Laurent* : un humain repère sans effort qui
  parle parce qu'il lit le chapitre en continu (qui est présent, à qui c'est le
  tour, le ton). Donner ce contexte au casting — résumé de scène, personnages
  présents — le rendrait-il meilleur ? Ou en deux passes (notes de scène, puis
  casting) ?
  *Pourquoi ne pas construire tout de suite* : (1) **le taux d'erreur du casting
  IA pris seul n'a jamais été mesuré** ; (2) le contexte **intra-chapitre**
  existe déjà (le prompt reçoit le chapitre entier et la fiche personnages) —
  c'est le contexte **entre chapitres** qui manquerait plausiblement (qui reste
  présent, l'identité du « je » d'un livre à l'autre, une relation qui explique
  un ton) ; (3) une architecture à **deux passes** double l'appel payant et
  **accumule les erreurs** : une passe « notes » fausse, invisible, pollue
  silencieusement le casting qui s'appuie dessus.
  *Protocole* : **1.** un échantillon difficile (Monte-Cristo T3 ch. 8, dialogue
  en tiret et Bertuccio qui raconte ; Notre-Dame ch. 55, longue lecture ; un
  chapitre d'entretien à citation imbriquée ; un chapitre de Shantaram pour le
  cas « Le narrateur » / « narration ») ; **2.** une **vérité de référence
  humaine**, morceau par morceau, faite **à neuf** (pas une relecture de ce que
  l'IA a produit) — c'est le travail le plus coûteux, et le seul qui rende la
  suite mesurable ; **3.** faire tourner `voice_casting.py` **sans aucune règle**
  de migration, comparer → taux d'erreur par chapitre **et la liste des erreurs
  à lire** (c'est elle qui dit si le manque est du contexte ou autre chose) ;
  **4.** seulement si le taux le justifie : refaire **avec** une ligne de
  contexte inter-chapitres, même échantillon, même vérité ; **5.** décision —
  casting fiable → on ne construit rien ; le contexte corrige → construire avec
  le chiffre exact du gain et du coût ; le contexte ne corrige pas → le problème
  est ailleurs (confusion entre personnages, consignes 8/9, structure du
  prompt).
  *Ce que le protocole ne dit pas* (délibérément) : ni le format du contexte, ni
  le prompt à deux passes, ni où stocker un résumé — pas d'implémentation sur une
  hypothèse non vérifiée.
  *Note de Cline (23/09 au soir) — **la mesure gratuite est FAITE** :
  `test_voix/_mesurer_casting_erreurs.py` (+ lanceur `MESURER_LE_CASTING.bat`)
  sur les 4 chapitres difficiles. Résultat, en séparant ce qui est défendable de
  ce qui ne l'est pas :

  | Chapitre | Erreurs **dures** | Taux |
  |---|---|---|
  | Notre-Dame ch. 55 (le long mémoire) | **60** | 6,47 % |
  | Monte-Cristo T3 ch. 8 (Bertuccio) | 7 | 1,47 % |
  | Dialogues désaccordés ch. 9 (entretien) | 0 | 0 % |
  | Shantaram ch. 6 (récit à la 1ʳᵉ personne) | 1 | 0,03 % |
  | **TOTAL** | **68** | **1,52 %** |

  « Dures » = une réplique lue par le narrateur, ou un locuteur que le casting
  ne connaît pas. À part : 27 « discutables » (une incise seule chez un
  personnage — la consigne 8 dit non, l'oreille tranche) et une liste « à lire »
  qui n'est **pas** un compte (le dialogue continu d'un personnage n'est pas une
  erreur : c'est ce qui a fait croire à 62 % sur le livre d'entretien avant
  correction de l'outil).
  *Ce que ça dit* : le casting est bon sur 3 chapitres sur 4 ; **un seul cas
  concentre 60 des 68 erreurs** — le chapitre 55 de Notre-Dame, où un personnage
  lit un long mémoire. C'est donc **ce chapitre qu'il faut lire** (verité de
  référence humaine) avant de conclure quoi que ce soit sur le contexte
  narratif : lire un mémoire officiel par le narrateur est-il une faute, ou un
  choix acceptable ? **Premier travail de la prochaine session**, et il coûte
  une lecture, pas un euro.
  *Note de Cline (23/09/2026, juste après la mesure) — **les cas sont lus, et
  deux biais de l'outil sont apparus.** Les 68 « erreurs dures » ne sont pas
  toutes des erreurs d'attribution, loin de là :
  1. **46 des 60 de Notre-Dame ch. 55 ne sont pas des fautes de l'IA.** Ce sont
  trois noms — Évêque_de_Verdun (35), Olivier_le_Daim (8),
  Gouverneur_de_la_Bastille (3) — qui **existent dans le texte** et que l'IA a
  **bien** identifiés comme locuteurs... mais qui ne sont pas dans `voices` :
  l'app les lit donc avec la **voix du narrateur** (repli silencieux, `app.js`
  l. 1592 ; `ARCHITECTURE.md` l. 1991-1994). C'est un **trou de casting** — une
  voix à créer —, pas une erreur d'attribution. Vérifié en base : ces trois noms ont
  0 fiche dans `cast_fiche` et 0 alias. Seule vraie faute du lot : **2 morceaux
  de narration** donnés à Olivier_le_Daim (#826 « En cet instant Olivier le
  Daim rentra. », #829 « C'est lui qui prit la parole : »).
  2. **Trois des 14 « répliques au narrateur » sont en fait des incises seules**
  (#136 « dit le roi. », #165 « interrompit le roi. », #379 « repartit le roi… »)
  — or la **consigne 8** demande justement de les mettre en narration : l'IA a
  obéi. L'outil range « réplique » et « incise » dans la même famille sans les
  distinguer : **défaut de l'outil**, à corriger (gratuit). Les 13 autres incises
  seules du chapitre sont, elles, données à un personnage (le roi, Gringoire,
  Coictier, Coppenole) : c'est la famille « à discuter », où l'oreille tranche.
  *Ce qui reste vraiment en cause* — **21 morceaux sur 4 481 phrases (0,47 %)**,
  et c'est **un seul type de défaut** : un **morceau de dialogue ou de récit
  continu donné au narrateur**. Notre-Dame, 11 morceaux : #125 (le mémoire lu),
  #143 (« – Voilà des bêtes qui sont chères, dit Louis XI. »), #152, #236,
  #381-382, #422-426, #665 ; Monte-Cristo T3 ch. 8, **7 morceaux, #456 à #476**
  (paragraphes du récit de Bertuccio, entre guillemets) ; Shantaram #3. Plus les
  **2 morceaux de narration** donnés à Olivier_le_Daim (point 1).
  → Ordre de grandeur corrigé : **de l'ordre de 1 % au plus**, et **aucun**
  chapitre où le casting se trompe en masse. Conclusion provisoire (à confirmer
  par l'oreille de Laurent) : **le contexte narratif n'est pas le levier.** Les
  leviers gratuits restent le balisage des répliques en tiret, les cinq formes
  de dialogue, et la **création des trois voix manquantes** de Notre-Dame.
  Liste de lecture prête : `_essais/_a_lire_casting.txt` (chaque cas avec sa
  ligne complète ; dossier `_essais/`, hors dépôt).

  *Vérifié avant d'écouter (23/09/2026)* : les cas sont **toujours en base** —
  69 des 73 de Notre-Dame, **20 sur 20** à Monte-Cristo T3 ch. 8, 2 sur 2 à
  Shantaram. Seuls 4 ont été corrigés par la migration du matin (#210, #220,
  #829, #845, passés en narration : c'est juste). Comparaison faite **par
  position dans le texte**, **jamais** par le texte du morceau : « Sire ! » et
  « cria le roi. » reviennent des dizaines de fois dans le chapitre, et un
  appariement par texte compare le mauvais morceau — premier essai **faux**,
  refait dans la soirée. Détail savoureux : #826 (« En cet instant Olivier le
  Daim rentra. ») reste attribué à Olivier_le_Daim, mais comme ce nom n'a pas
  de voix, le repli sur le narrateur **produit le bon résultat sonore** : un
  défaut d'étiquette **invisible à l'oreille**.

  *Puis l'oreille de Laurent, et son verdict (23/09/2026, même soirée)* : après
  écoute dans le lecteur, il tranche net — « quelque chose ne va pas du tout
  dans ce livre » (Notre-Dame) et, pour Monte-Cristo, « c'est de la narration
  dans de la narration : il faut que ce soit Bertuccio **ou** le narrateur, les
  deux mélangés c'est étrange ». Ses relevés sont **exacts** : dans un même
  discours du roi, il a entendu narration → Jacques_Charmolue → Louis XI, et la
  fin de réplique « Il ne m'arrache pas une dent qui ne soit un diamant. » lue
  par le narrateur. **La mesure ne voyait rien de tout ça** : elle ne comptait
  que 4 familles « propres », et un locuteur jamais nommé dans son chapitre
  n'y entrait pas.
  *Mesure refaite avec deux indicateurs neufs* (`_essais/_mesurer_desordre_tmp.py`) :
  **la voix change en pleine parole** (un morceau attribué à un AUTRE personnage
  sans qu'une réplique s'ouvre, ou la narration qui poursuit une réplique après
  une incise) → **182 morceaux à Notre-Dame** (1,50 % de ses 12 171 phrases),
  **1 seul** à Monte-Cristo T3 ch. 8 ; et **locuteur jamais nommé dans son
  chapitre** → **739 morceaux** (6,07 %) — une **alerte**, pas un compte :
  Frollo n'est réellement nommé nulle part dans « Lasciate ogni speranza ».
  Deux vrais défauts en sont sortis : un locuteur nommé « **Narrateur** »
  (majuscule : ce n'est pas la convention `narration`) sur 68 morceaux de la
  NOTE de 1832, et « **JaquesCoppenole** » (orthographe fautive) sur 14 morceaux
  du ch. 6, alors que le reste du livre dit Jacques_Coppenole — **deux
  personnages pour un seul**.
  *Deux leçons de méthode, écrites pour ne pas les repayer* : (1) un critère
  trop **grossier** a d'abord compté 208 « coupures » à Monte-Cristo (c'étaient
  les tours de parole normaux du dialogue), un critère trop **large** ensuite
  1 134 à Notre-Dame (c'était le narrateur qui décrit) — c'est le critère
  ci-dessus qui tient, vérifié sur les deux livres ; (2) **jamais de `-replace`
  PowerShell sur un script accentué** : `Set-Content -Encoding UTF8` a corrompu
  les tirets et les guillemets du script (`'—'` devenu `'â€”'`), le détecteur ne
  reconnaissait plus les répliques et les chiffres étaient **faux** — même
  famille de piège que le 16/09.

  *Et un point rassurant* : la « contradiction » du casting par la migration
  (Bertuccio, Beauchamp, où l'IA avait raison) est **déjà réparée** — c'est la
  restauration des 53 morceaux du 23/09.

  *Décisions de Laurent (23/09/2026, fin de soirée)*, après son écoute :
  **1. La règle du récit encadré** — formulation de Laurent, à appliquer telle
  quelle : « si un personnage raconte une histoire, il devient le narrateur le
  temps du récit. Quand son récit finit, c'est le narrateur du livre qui reprend
  son rôle de narrateur. » Donc, dans un bloc encadré de guillemets, **la narration
  appartient à qui raconte**, et **l'incise suit la même règle** : jamais
  d'aller-retour entre deux voix dans le même récit (c'est exactement l'étrangeté
  qu'il a entendue sur Monte-Cristo T3 ch. 8). À mesurer avant d'appliquer :
  combien de morceaux de narration dans les récits encadrés, et sur quels livres.
  **2. Notre-Dame de Paris reste TEL QUEL** pour le moment (« je ne suis pas sûr de
  lire tout de suite ») : les 182 cas sont instruits et écrits, on ne répare pas
  maintenant. Espoir de Laurent, à garder tel quel : « d'ici 1 mois on aura
  tellement progressé qu'il se castera pour 0,10 € ».
  **3. L'évêque de Verdun** : toute sa tirade est lue par le narrateur, et il n'a
  pas de fiche de personnage — cas compris, rien à faire pour l'instant.

  *Question ouverte de Laurent, posée le 23/09/2026 au soir* : **faut-il
  uniformiser la ponctuation des textes** « à nos normes » avant le casting, pour
  faciliter le travail du LLM et du découpage ? Il observe « des `--`, des `«`,
  parfois rien, parfois même `-- «` ». **Mesuré le soir même** sur les 15 livres de
  la bibliothèque (outils `_essais/_formes_dialogue_tmp.py` et
  `_essais/_motifs_dialogue_tmp.py`) :
  - `--` (deux traits ASCII) : **0 occurrence**, partout. Le guillemet droit aussi
  (0). Donc ces deux formes ne viennent **pas** de la bibliothèque — reste à
  savoir où Laurent les voit (question posée) ;
  - en revanche **deux tirets coexistent** : `—` **14 858** fois et `–` **6 983**
  fois (32 % des tirets sont des demi-cadratins) : c'est la vraie hétérogénéité ;
  - « tiret ET guillemet » collés : **2 cas seulement** (tiret AVANT guillemet,
  dans « Dialogues désaccordés ») ; et **la convention classique existe bel et
  bien** : `«` + **espace insécable** + tiret moyen = **159 fois** dans le seul
  tome 3 de Monte-Cristo. Ma première mesure disait « 0 » : elle cherchait une
  espace **normale**, alors que l'édition écrit une espace **insécable** (U+00A0)
  et un tiret **moyen** (U+2013). Leçon de plus : **ne jamais supposer un
  caractère**, afficher ses codes (`repr`) — c'est Laurent qui a vu l'erreur ;
  - **42,8 % des lignes n'ont aucune marque** — et pour deux livres c'est presque
  tout : « Dialogues désaccordés » 99,4 %, « Lazarille de Tormès » 96,6 %. Là, il
  n'y a **rien à uniformiser** : l'information manque, et aucune normalisation ne
  peut l'inventer.
  *Puis Laurent apporte une correction décisive* : lui voit, dans Monte-Cristo,
  le guillemet PUIS le tiret, et des guillemets « jamais fermants ». Il a raison
  sur les deux tableaux : l'école enseigne la convention **moderne** (tiret
  seul), Monte-Cristo suit la **classique** (guillemets qui courent + tirets
  dedans). La mesure ci-dessous, refaite, lui donne raison — mes premiers
  chiffres (« 386 blocs », « 62 % ») étaient **faux** et sont corrigés ici.

  *Ce que Laurent voit, et qui change la conclusion (mesure refaite)* : dans
  Monte-Cristo, **chaque réplique** peut s'ouvrir par `«` + insécable + tiret, et
  **les guillemets ne se ferment pas** (tome 3 : **676 guillemets ouverts pour
  372 fermants**, donc **304 jamais fermés**). La vraie signature du **récit
  encadré** n'est donc pas « un guillemet non fermé » (il y en a partout), mais
  **une longue SÉRIE de paragraphes qui commencent par un guillemet** — le
  guillemet est reposé à chaque paragraphe du récit. Mesuré
  (`_essais/_series_guillemets_tmp.py`) :
  - Monte-Cristo T2 : série la plus longue = **251 paragraphes** ; T3 **165** ;
    T1 28, T4 40, T5 31, T6 9 ;
  - partout ailleurs les séries sont **courtes** — 22/11/63 : 4, Shantaram : 3,
    Notre-Dame : 6 : ce sont des citations normales, pas des récits.
  Conclusion pour la règle de Laurent : elle se détecte par **la longueur de la
  série** (seuil à calibrer), et elle est **massive dans Monte-Cristo**. On ne
  touche pas aux guillemets : ils portent l'information.

  *Ce que ça implique* : un filtre « normes maison » se justifie, mais **plus
  étroit qu'imaginé** (deux tirets à ramener à un seul, espaces à uniformiser), et
  il ne réglera ni Lazarille ni le livre d'entretien. Point important pour la
  suite : nos règles de **découpage** ne se servent **pas** des tirets
  aujourd'hui (`modules/decoupage.py` coupe sur la ponctuation forte ; la règle
  « dialogue » s'appuie sur un beat à deux-points ou verbe de parole) — donc
  uniformiser ne changerait presque rien au découpage **tant que** le découpage
  n'apprend pas à reconnaître un tiret comme début de tour de parole (ce qui est
  justement le manque de Notre-Dame). Et le filtre ne doit **jamais** toucher les
  fichiers EPUB ni le texte affiché : seulement la version d'analyse, comme pour
  le « ! » (voir ARCHITECTURE.md, « le texte affiché garde son `!` »).
  *Décision* : **mesurer avant de construire** — sur 2 ou 3 livres, comparer
  avant/après normalisation : combien de répliques correctement reconnues, combien
  de morceaux mieux découpés. Gratuit, lecture seule, et ça évite d'y croire sur
  parole.



- [ ] **🎒 Pocket TTS n'est PAS dans le pool automatique du casting — ses voix
  s'assignent à la main** (découvert le 27/09/2026, en préparant le re-cast du
  chapitre d'essai). *Le constat, lu dans le code* : `_index_voix()`
  (`modules/voice_casting.py`) ne contient que **trois familles** — **Kyutai**,
  **Edge**, **Kokoro** (XTTS et NeuTTS en ont été retirés le 17/09/2026 pour
  cause de voix muettes). **`POCKET_VOICES` n'y figure nulle part** : le mot
  n'apparaît pas une seule fois dans le module. Conséquence vérifiée : un
  **re-cast IA** (`main.py`, la Passe 2 de `_process_remaining_chapters`) fait
  `DELETE FROM voices WHERE book_id = ?` puis réinsère les voix tirées de ce pool
  — sur le chapitre d'essai (livre 37), les **12 voix Pocket posées à la main**
  seraient donc **remplacées par du Kyutai/Kokoro/Edge**, et le chapitre ne
  serait plus lu par Pocket du tout. **C'est pour cela que le re-cast a été
  arrêté** avant tout paiement (le lecteur était allumé, l'estimation gratuite a
  été demandée : `0 phrase` — normal, le livre est déjà entièrement attribué).
  *Deux questions à trancher, quand on voudra le mélange automatique* :
  (1) ouvrir le pool à **Pocket** (`_index_voix` + `assign_voices`) — attention,
  cela touche **tous** les livres, donc mesure + copie datée + contrôle des faits ;
  (2) que faire des voix **Kyutai** quand le moteur lourd est **éteint** : elles
  sont en tête du pool, mais une voix assignée chez un moteur éteint **ne lit
  rien** (503) — c'est le piège documenté du 17/09/2026 sur le livre 28.
  *En attendant* : le chapitre d'essai garde ses voix, on l'écoute tel quel avec
  les références recoupées.

- [ ] **🗣️ Renommer « Le narrateur » en « Lin » (Shantaram, livre 33)** — retour
  d'écoute de Laurent, 23/09/2026 : « un personnage qui doit être Lin, j'imagine.
  Lin n'existe même pas dans le casting. » Mesure : le casting a bien un
  personnage « **Le narrateur** » (voix `fr-FR-HenriNeural`, **verrouillé**, 4 912
  répliques), et le texte du livre appelle son héros « **Lin** » 606 fois (et
  « Linbaba » 69 fois). Le renommage touche : `voices` (1 ligne), `cast_fiche`
  (1), `speaker_attribution` (4 912) — « Lin » n'existe nulle part, donc aucun
  doublon. *Outil de diagnostic* : `_essais/_renommage_personnage.py` (lecture
  seule). L'application n'a **pas** de route de renommage : il faudra un petit
  outil d'atelier (copie datée avant, contrôle après), ou l'ajouter au casting.

- [ ] **🗣️ Récits à la PREMIÈRE personne : la narration et le héros ont deux
  voix** (constat du 23/09/2026, en écoutant Shantaram). Dans un récit à la
  1ʳᵉ personne, **c'est le héros qui raconte** : il devrait donc y avoir UNE voix,
  pas deux. Mesure sur Shantaram (livre 33) : « narration » = **14 713** phrases
  (48,6 %) lues par la voix du narrateur du livre (`fr-CH-ArianeNeural`, une voix
  **féminine**) et « Le narrateur » = **4 912** phrases (16,2 %) lues par
  `fr-FR-HenriNeural` (un homme). Exemple entendu : « — Fais venir trois
  taxis », ai-je dit… (Henri), puis trois morceaux plus loin « Une demi-heure
  plus tard, **j'**étais à l'arrière d'un taxi… » (Ariane) — la voix change au
  milieu du récit. *Les autres livres de la même famille sont à vérifier* :
  22/11/63 (56 % de narration), Souvenirs d'une gamine (52 %), Lazarille (72 %).
  *Deux options à trancher avec Laurent* : (a) **fusionner** — tout mettre sur la
  voix du héros (cohérent avec le livre) ; (b) **garder** la voix du narrateur du
  livre pour la narration et celle du personnage pour ses paroles (choix
  esthétique, mais il faut alors que la voix du narrateur soit choisie exprès).

- [ ] **🎯 Le chapitre d'essai devient le TEXTE DE RÉFÉRENCE, puis on compare les
  LLM (DeepSeek en premier)** — demandé par Laurent le **21/09/2026 au soir** :
  « Quand il sera parfait, il servira de texte de référence, et on fera le cast
  avec d'autres LLM (Deepseek en priorité), il était moins bon que Gemini avant
  le travail qu'on a fait, peut-être que maintenant les 2 se valent. » Et sur
  l'écoute : « c'est nettement mieux qu'avant. C'est même excellent ! »
  *Ce qui est en place* : le **livre n°37** « 22/11/63 - chapitre d'essai (Sadie) -
  decoupage » — **un seul chapitre**, 81 429 caractères, **1248 morceaux** en mode
  dialogue, **14 beats**. Copie fabriquée par `_creer_epub_chapitre.py`, importée
  par l'API (`_importer_epub.py`) : le livre n°28 de Laurent n'est **jamais**
  touché, et le chapitre peut être re-casté autant de fois qu'on veut
  (~0,06 $ la passe, mesure du journal).
  *État des correctifs du même soir* : quatre défauts trouvés **à l'oreille de
  Laurent**, tous **dans notre code** et aucun dans le prompt — **deux livrés**
  (apostrophe typographique, beat sans verbe de parole « Puis : ») et **deux en
  attente** (incise isolée « m'a-t-elle demandé. », acronymes URSS / TSBD). Les
  deux derniers **ne demanderont aucun re-cast** : ils agissent à la synthèse
  (retrait d'incise, table de prononciation).
  *Protocole prévu, quand Laurent jugera le chapitre **parfait à l'oreille*** :
  on rejoue **le même chapitre** avec les autres moteurs d'IA — **DeepSeek**
  d'abord (~1 centime le chapitre, clé déjà en place), puis Mistral et le moteur
  local — et on compare **morceau par morceau** les étiquettes obtenues
  (`_comparer_decoupage_livre.py`, `_mesurer_sans_signe.py`, `_zoom_passage.py`).
  Le texte est identique, le découpage est identique : **seul le LLM change**,
  ce qui rend la comparaison directe. Les pistes de prompt (règle « un morceau
  qui annonce une réplique est du récit », numéros de paragraphe, liste
  `melange`) restent **en réserve** pour cette étape — elles n'ont pas été
  testées faute de défaut mesurable, pas faute d'idée.
  *Pourquoi ça compte* : DeepSeek était **moins bon que Gemini** avant ces
  travaux ; s'ils se valent maintenant, il devient une **alternative** (autre
  fournisseur, tarif différent).
  **Premier pas fait le 24/09/2026 (essai court, sans re-caster le livre 37)** —
  demande de Laurent : « un petit essai sur les différents providers qu'on a, sur
  un passage court et *litigieux*, pour voir **depuis qu'on a fait quelques
  modifications** quel provider s'en sort le mieux ». Ce qui existe maintenant :
  - **le passage piège** : `test_voix/passage_piege.txt` — **28 phrases**,
    1 170 caractères, écrit à la main pour contenir **exactement les cas réparés
    depuis le 18/09** : une incise de parole isolée dans sa propre phrase
    (« s'écria le vieil homme. » → narration, consigne 8), une question coupée
    par son propre « ? », une citation coupée par un « ! » **intérieur** dont la
    seconde phrase est **nue** (« si vous saviez ce qu'elle m'a coûté ! »), un
    beat qui annonce une réplique (« puis, très bas : »), une citation **sans
    guillemet fermant**, deux répliques **sans aucune incise** (déduites par
    l'alternance), et **un père et un fils homonymes** (Étienne) que le prompt
    doit séparer. La **vérité terrain** (`passage_piege_verite.txt`) dit, phrase
    par phrase, **qui parle vraiment** (28 attendus, dont **5 cas litigieux**
    comptés à part) : c'est ce qui permet de **noter** un moteur au lieu de
    seulement regarder ses réponses ;
  - **l'outil** : `test_voix/_PAYANT_comparer_providers_passage.py` (+ lanceur
    `_PAYANT_COMPARER_PROVIDERS_PASSAGE.bat`, + deux modes **gratuits** :
    `--decouper` montre les phrases telles que le modèle les reçoit, `--verifier`
    contrôle les clés et annonce le coût). Il passe par le **vrai chemin du
    projet** (`voice_casting.analyze_chapter`, donc le prompt compact
    d'aujourd'hui — l'ancien `_PAYANT_test_attribution_api.py` portait le format
    verbeux **d'avant** les réparations et ne répond donc pas à la question),
    interroge **chaque moteur seul** (un refus est compté comme un refus, pas
    rattrapé en douce par DeepSeek), et rend un **score** par moteur. OpenAI est
    accessible **sans toucher à l'appli** (clé `OPENAI_API_KEY` dans
    `test_voix/cles_api.txt` : l'outil aiguille l'appel vers le code
    « compatible OpenAI » de l'appli). **Claude est disponible mais hors du lot
    par défaut** (Laurent le juge trop cher pour cet essai, décision du
    24/09/2026) ;
  - **premier résultat, gratuit** (moteur local `qwen3:8b`, 67 s, un appel) :
    **2/23 en score strict (9 %)** et **0/5 sur les cas litigieux**. Il n'a même
    pas séparé les homonymes : il a **inventé un troisième personnage**
    (« Étienne_vieil ») et a rendu 12 phrases de narration à un personnage.
    Autrement dit, sur ce passage, le petit local **fabrique des voix** — ce qui
    confirme, sur 1 170 caractères seulement, les mesures de septembre sur des
    livres entiers (précision 34-46 %).
  - **fait mesuré le même jour, et il explique une consigne du prompt** : le
    **guillemet fermant « » » ne survit presque jamais à la découpe** (livre 37 :
    **134** morceaux contenant «, **7** contenant » ; livre 35 : 366 contre 15).
    La découpe coupe après le point ou le « ? », et le morceau « » » seul est
    écarté (moins de 4 caractères). **Donc le modèle reçoit des citations
    visiblement non refermées — c'est l'état normal, pas un accident** : les
    consignes 8 et 9 du prompt ne parlent pas d'une hypothèse, elles traitent un
    fait. Mesure : `_essais/essai_decoupe_livre_reel.py`.
  - *Reste à faire* : lancer le même essai sur les moteurs distants (Gemini,
    DeepSeek, Mistral, puis OpenAI quand la clé est posée) avant de toucher au
    livre 37 — c'est le but du passage piège : **décider** avec des chiffres.

  ### RESULTATS du 24/09/2026 au soir (essai lancé à la demande de Laurent)

  Deux tours par moteur (un « tour » = une analyse complète du passage, 28
  phrases, ~1 900 tokens d'entrée). Rapport complet :
  `test_voix/rapport_passage_piege_20260924_1958.txt`.

  | Moteur | Score strict | Cas délicats | Durée/appel | Coût mesuré |
  |---|---|---|---|---|
  | **Gemini** (`gemini-3.7-flash`) | **100 % (23/23)**, deux tours identiques | **5/5** | 2,4 s | ~0,0028 $ |
  | **DeepSeek** (`deepseek-chat`) | **96 % (22/23)**, deux tours identiques | **5/5** | 1,4 s | ~0,0014 $ |
  | Mistral (`mistral-large-latest`) | **ECHEC 403** « not available in your subscription tier » | — | 0,3 s | rien (refus) |
  | Mistral (`mistral-small-latest`) | **ECHEC 429** « Rate limit exceeded » (après 5 essais espacés de 15 s) | — | 61 s | rien (refus) |
  | OpenAI (`gpt-5.4-mini`) | **ECHEC 403** « does not have access to model » | — | 1,1 s | rien (refus) |
  | Local `qwen3:8b` | **9 % (2/23)**, deux tours identiques | 0/5 | 5-15 s | gratuit |

  **Ce que ça dit, et c'est net :**
  - **Gemini fait un sans-faute sur le passage piège**, deux fois de suite : les
    quatre réparations du prompt (incise isolée, beat, citation coupée par un
    « ! », homonymes) sont **tenues**. Il a séparé le père et le fils **sans
    qu'on le lui demande nommément**, avec ses propres noms
    (« Étienne » / « fils d'Étienne ») — le score les compte justes, puisque
    l'essentiel est la **voix sur la bonne phrase** ;
  - **DeepSeek n'a qu'UNE faute, et c'est toujours la même** : la phrase #7
    (« s'écria le vieil homme. ») est donnée au personnage **au lieu du
    narrateur** — c'est-à-dire **exactement le défaut que Laurent entendait**
    (l'incise de parole prononcée par le personnage). Fautif **aux deux tours** :
    c'est un angle mort systématique, pas une erreur de hasard. Une phrase sur
    23 = à l'oreille, sur un vrai chapitre, quelques défauts par chapitre ;
  - le **modèle local** ne tient rien : il **fusionne trois personnages** sur une
    seule voix (« Étienne_vieil » pour le père, le fils **et** Élise) et rend
    12 phrases de narration à un personnage. Confirme les mesures de septembre ;
  - **deux moteurs sont bloqués par les abonnements, pas par notre code** :
    Mistral (**aucun accès** à `mistral-large-latest`, et `mistral-small-latest`
    tombe en **429** — le compte est en palier restreint) et OpenAI (le projet de
    la clé n'a **aucun modèle autorisé** : `GET /v1/models` renvoie une liste
    vide, ce n'est pas un problème de clé — elle est bien formée et
    authentifiée).

  **⚠️ Conséquence à traiter un jour, côté application** : le bouton **Mistral**
  de la fenêtre de choix du moteur utilise `mistral-large-latest`
  (`modules/voice_casting.py`), auquel **l'abonnement de Laurent n'a pas accès**
  → ce bouton **échouerait** s'il le choisissait. Soit on change le modèle par
  défaut du bouton pour un modèle accessible à son palier, soit on affiche
  clairement que Mistral n'est pas disponible sur son compte. À trancher avec
  lui (rien n'a été touché).

  **Découverte annexe, notée pour plus tard** : le même compte Mistral donne
  accès à **`voxtral-mini-tts`** / `voxtral-small-latest` — les modèles de
  **synthèse vocale** de Mistral (déjà évoqués au BACKLOG comme piste de voix
  distante). Une clé déjà en place, donc : à essayer un jour à l'oreille.

  ### Deuxième passe du 24/09/2026 (fin de soirée) — et le chapitre OpenAI

  Le projet OpenAI de Laurent a été **ouvert** (« seulement Dall-E était
  autorisé » → tous les modèles). Clé **neuve** posée dans
  `test_voix/cles_api.txt` (une seule ligne, bien formée). Ce que ça a donné :

  | Moteur | Score strict (2 tours) | Cas délicats | Durée/appel | Coût |
  |---|---|---|---|---|
  | **Gemini** `gemini-3.7-flash` | **100 % (23/23)**, deux tours identiques | **5/5** | 1,9 s | ~0,0028 $ |
  | **DeepSeek** `deepseek-chat` | **91 % (21/23)**, deux tours identiques | **5/5** | 1,1 s | ~0,0014 $ |
  | Modèle local `qwen3:8b` | 9 % (2/23), deux tours identiques | 0/5 | 10,8 s | gratuit |
  | OpenAI `gpt-5.4-mini` / `gpt-5.4-nano` | 78 % / 52 % (1 tour) | 5/5 et 2/5 | 2,7 s / 2,3 s | non chiffrable |

  **Les deux fautes de DeepSeek, et elles sont instructives** : aux **deux**
  tours, il se trompe sur les **mêmes** phrases —
  - **#7** « s'écria le vieil homme. » → donnée au personnage au lieu du
    narrateur : **exactement le défaut que Laurent entend** ;
  - **#14** « Ne me parle pas comme cela, je t'en prie ! » (réplique **sans
    aucune incise**, à déduire de l'alternance) → donnée au mauvais personnage.
  Un angle mort **reproductible** : ce n'est pas du hasard, c'est ce que DeepSeek
  ne sait pas faire sur ce passage. Gemini, lui, ne bronche pas (0 erreur,
  deux fois).

  **Le chapitre OpenAI, tel qu'il s'est vraiment passé** (à garder, ça se
  reproduira) :
  1. les **noms de modèles** sont bons (`gpt-5.4-mini` et `gpt-5.4-nano`
     existent et sont autorisés : 138 modèles listés par `GET /v1/models`) ;
  2. **mais `_call_openai_compatible` (le code de l'appli) est incompatible avec
     eux** : ces modèles refusent `max_tokens`
     → `400 Unsupported parameter: 'max_tokens' ... Use 'max_completion_tokens'`.
     L'outil d'atelier a donc un **repli** (`_call_openai_max_completion_tokens`),
     vérifié en direct : c'est ce qui marche. **Le jour où on branchera OpenAI
     dans l'appli, il faudra ce repli** — le code actuel échouerait ;
  3. **la propagation des autorisations est instable pendant plusieurs minutes** :
     le même appel répond (mesuré à 20 h 45, 20 h 52 et 20 h 57), puis est refusé
     (`403 does not have access to model`), puis repasse. Mesures : deux essais
     directs ont **réussi**, et plusieurs fenêtres de 90 s ont **entièrement
     échoué**. L'outil insiste désormais (6 essais espacés de 15 s, puis
     jusqu'à 3 essais du tour entier espacés de 30 s), et un **guetteur**
     (`_essais/_PAYANT_attendre_openai_puis_lancer.py`) sonde les deux modèles
     toutes les 30 s et lance la comparaison **dès que les deux répondent** ;
  4. conclusion honnête : **le blocage n'est ni la clé, ni le projet, ni notre
     code** — c'est le déploiement côté OpenAI, encore en cours au moment de
     l'essai. À relancer plus tard (le guetteur ou la commande sont prêts).

  **ET LA FENÊTRE S'EST OUVERTE À 21 h 14** — le tableau complet est obtenu
  (rapport `test_voix/rapport_passage_piege_20260924_2114.txt`, un tour) :

  | Moteur | Score strict | Cas délicats | Durée | Coût |
  |---|---|---|---|---|
  | **Gemini** | **100 % (23/23)** | **5/5** | 2,1 s | ~0,0014 $ |
  | **DeepSeek** | 91 % (21/23) | 4/5 | 1,5 s | ~0,0007 $ |
  | **OpenAI mini** | 78 % (18/23) | **5/5** | 2,7 s | non chiffrable* |
  | **OpenAI nano** | 52 % (12/23) | 2/5 | 2,3 s | non chiffrable* |
  | Modèle local | 9 % (2/23) | 0/5 | 13,5 s | gratuit |

  *\* Le projet n'a aucun tarif enregistré pour ces modèles : les tokens sont
  relevés (1 832 entrée / 181 sortie), le coût n'est pas inventé.*

  **Ce que ça dit, et c'est le plus intéressant de la soirée :**
  - **`OpenAI mini` réussit les 5 cas délicats** (mieux que DeepSeek !) **mais
    rate 5 phrases « faciles »** — et ses cinq erreurs sont **toutes de la même
    famille** : il donne au personnage des morceaux de **narration** (l'incise
    isolée #7, les deux beats #17 et #26, l'incise #23, et la réplique #22 donnée
    au mauvais personnage). Autrement dit : **il ne tient pas la frontière
    « qui raconte / qui parle »** — exactement le défaut que Laurent entend le
    plus mal à l'oreille ;
  - **`OpenAI nano` est trop faible** : 52 %, et il **n'a même pas vu Élise**
    (deux personnages reconnus au lieu de trois) ;
  - **Gemini reste le seul sans-faute**, deux mesures de suite (2 tours à
    100 % le 24/09 au soir, plus un tour à 100 % le 24/09 à 21 h 14) ;
  - la propagation se comporte **par vagues d'environ 5 à 10 minutes** : la même
    requête passe puis est refusée, plusieurs fois dans la soirée. Rien à faire
    de son côté : le projet et la clé sont bons.


  **Ce que l'outil sait faire de plus depuis ce soir** : comparer **plusieurs
  modèles d'un même moteur dans le même rapport**
  (`--modele-openai gpt-5.4-mini,gpt-5.4-nano` → une colonne par modèle), et un
  `--modele-mistral` pour tester un modèle d'un autre palier.

  **Coût de la soirée** : moins d'un centime d'euro au total (Gemini ~0,003 $,
  DeepSeek ~0,001 $ par passe ; tous les refus sont gratuits) — y compris le
  premier lancement perdu par la faute de Cline (voir le carnet).

  ### Mesure GRATUITE de la fiche des personnages (24/09/2026, après la réflexion)

  ChatGPT soulevait un vrai sujet : « le prochain problème n'est pas *qui parle ?*
  mais **comment construire et maintenir une liste fiable des personnages au fur
  et à mesure de la lecture** ». On l'a mesuré dans la base réelle, **en lecture
  seule** (`_essais/_mesurer_derive_noms.py`, gratuit, aucun appel d'IA).

  **État des lieux** : **15 livres castés, 768 personnages en fiche**, 25 sans
  ligne dans `voices`.

  **1. Les entrées « mortes » — mesure objective, et elle tient** :
  **215 personnages sur 768 (28 %)** n'ont **aucune réplique**. Vérifié par
  croisement des tables (`speaker_attribution` : **0 phrase** pour les cas
  contrôlés) — ce n'est donc pas un artefact de comptage. C'est très concentré :
  **Monte-Cristo tome 6 (100 sur 135)**, **tome 5 (95 sur 145)**, contre 2 sur 176
  pour « 22/11/63 ». **Explication vérifiée en partie** : la **fiche se transmet
  d'un tome à l'autre** dans une saga (19 des 22 entrées sans voix du tome 16
  parlent dans un autre tome) — c'est **voulu** (c'est ce qui garde la même voix
  d'un tome à l'autre), mais ça laisse dans chaque tome beaucoup de personnages
  qui n'y parlent pas. *Aucun impact à l'oreille ; encombrement de la fiche et de
  l'interface.*

  **2. La détection automatique de dérive des noms ÉCHOUE — et c'est une leçon** :
  462 paires de noms « suspectes », dont 348 à **deux voix différentes**… mais ce
  sont des **faux positifs** : des homonymes de famille (Clayton, Oswald, Dunning,
  Targaryen), des rôles anonymes ou des entrées fantômes à 0 ligne. Les deux cas
  vérifiés **à la main** sont édifiants :
  - « Al Stevens » (44 phrases, voix masculine française) vs « Al Templeton »
    (1 169 phrases) → le texte dit **noir sur blanc** : « *Cet Al-là s'appelait Al
    Stevens, c'était un type sec, la cinquantaine, **rien à voir avec Al
    Templeton*** ». **Le casting avait raison de les séparer** — les homonymes de
    notre passage piège **existent donc en vrai**, et il les gère ;
  - « Bill Titus » vs « Bill Turcotte » → « Titus » apparaît aussi dans le texte :
    autre personnage, autre voix, **correct**.
  - **Méthode qui a tranché, à retenir** : chercher le NOM dans le **texte** du
    livre (`python _zoom_passage.py <livre> "<nom>"`) — c'est le seul juge fiable ;
    une heuristique sur les noms ne peut pas décider.

  **3. Conclusion honnête** : sur ce point, **il n'y a pas de défaut mesurable**
  (2 cas vérifiés sur 2 étaient des fausses alertes). Le sujet ouvert n'est donc
  pas la dérive des noms, mais le **nettoyage de la fiche** (28 % d'entrées
  mortes, héritage de saga compris) — à traiter un jour, sans urgence.

  ### Piste apportée par ChatGPT (réflexion passée par Laurent, 24/09/2026)

  Idée de ChatGPT : « votre problème récompense la **discipline** plus que
  l'intelligence » ; la tâche est une **classification contextuelle contrainte**,
  donc **un petit modèle pourrait être intrinsèquement mieux adapté** ; et il
  propose de mesurer non pas « qui comprend le mieux le texte » mais **« qui
  invente le moins quand on lui interdit de sortir du cadre »**, avec une colonne
  par **famille d'erreur** plus la **stabilité**. (Il conseille aussi les
  **Structured Outputs** pour obliger le modèle à rendre un identifiant autorisé.)

  **Confrontation à nos mesures** (rapport
  `test_voix/rapport_passage_piege_20260924_2114.txt`, 28 phrases) :

  | Moteur | Juste | Invente (personnage lit la narration) | Confusion (narrateur lit une réplique) | Fusion (1 voix pour 2+) | Mauvais personnage | Cas délicats |
  |---|---|---|---|---|---|---|
  | Gemini `3.7-flash` | **23/23** | 0 | 0 | 0 | 0 | **5/5** |
  | DeepSeek `chat` | 21/23 | 1 | 1 | 0 | 1 | 4/5 |
  | OpenAI `mini` | 18/23 | **4** | 0 | 0 | 1 | **5/5** |
  | OpenAI `nano` | 12/23 | 5 | **8** | 0 | 1 | 2/5 |
  | local `qwen3:8b` | 2/23 | 11 | 0 | **13** | 2 | 0/5 |

  - **sa façon de mesurer est la bonne, et elle classe toute seule** : la colonne
    « inventer » (avec la fusion) suffit à reproduire l'ordre du classement. Le
    « greffier extrêmement attentif » est bien le bon critère — nos verdicts le
    font déjà (INVENTE / NARRATION / FUSION / FAUX) ;
  - **sa conclusion sur la TAILLE n'est pas confirmée** : les deux plus petits
    sont les plus mauvais (`nano` 52 %, local 9 %), et le champion (Gemini
    `flash`) est un petit modèle rapide. Ce qui départage vraiment, c'est **la
    discipline** — tenir la convention dictée même quand l'intuition dit autre
    chose : ça, c'est confirmé, DeepSeek rate **toujours la même incise** (#7,
    INVENTE) et la refait à chaque tour ;
  - **deux profils opposés chez OpenAI, et c'est instructif** : le `mini` est un
    **romancier** (il lit les amorces de narration comme du dialogue, 4 fois) ;
    le `nano` est un **greffier timide** (8 répliques rendues au narrateur, et il
    n'a même pas vu Élise). À l'oreille, « un personnage lit la narration » est
    le défaut que Laurent entend le plus mal — donc `mini` > `nano` pour nous,
    malgré un score qui pourrait faire croire l'inverse ;
  - **réserve honnête** : notre passage est un **test de résistance** (22 % de cas
    tordus) ; un vrai chapitre en contient quelques pour cent. Les **écarts**
    entre moteurs sont donc justes, mais les **scores absolus** ne se transposent
    pas à un livre ;
  - **idées à garder, sans toucher au code** : (a) verrouiller les **numéros de
    phrases** par un schéma (Structured Outputs) pour rendre un id inventé
    impossible ; (b) afficher un **résumé par famille d'erreur** en tête de
    rapport (quelques lignes d'affichage). Les **noms** de personnages, eux, ne
    peuvent pas être verrouillés : c'est le modèle qui doit les inventer.

  **✅ MIS EN PLACE le 24/09/2026 à 21 h 32** (Laurent : « tout ce qui peut nous
  faire avancer, tu peux le mettre en place ») :
  - **le résumé par famille d'erreur** est désormais dans le rapport (tableau
    par moteur : juste / invente / confusion / fusion / mauvais personnage /
    absent), compté sur les **28 phrases** (les 5 cas délicats compris, donc plus
    lisible que l'ancien score strict) ;
  - **les sorties de cadre sont MESURÉES** (et non plus seulement corrigées en
    silence) : l'outil enveloppe `voice_casting._normaliser_reponse` et compte les
    **numéros hors lot** et les **numéros donnés à deux personnages**. Le code de
    l'appli n'est pas modifié ;
  - **sur le verrouillage des numéros : il est DÉJÀ fait, et c'était le point à
    vérifier avant de coder** — `modules/voice_casting.py`, `_normaliser_reponse`
    porte depuis le début : « *un numéro inconnu (inventé par l'IA) est ignoré —
    il ne doit jamais atteindre la base* ». Rien à durcir de ce côté.

  **Ce que la mesure a trouvé dès la première passe** (rapport
  `rapport_passage_piege_20260924_2132.txt`) :
  - **aucun moteur n'invente de numéro hors lot** (0 partout) : les numéros sont
    respectés, l'idée de ChatGPT était donc préventive, pas corrective ;
  - **le modèle local a donné UN numéro à DEUX personnages** (1 cas) : l'appli
    garde le premier et jette le second en silence — c'est exactement le genre de
    chose qu'on ne voyait pas avant ce soir ;
  - **`OpenAI nano` est instable, et ça change son diagnostic** : 52 % la
    première fois, **9 % la seconde** (il a fusionné les trois personnages sous
    un seul nom). Un moteur qui varie de 52 à 9 % n'est pas « faible », il est
    **imprévisible** — c'est plus grave, et ça ne se voyait pas avec un seul
    essai ;
  - `OpenAI mini` reste stable dans son profil (78 % puis 83 %, toujours 5/5 sur
    les cas délicats, toujours des **inventions** de narration).

  ### LE BANC DES DÉSACCORDS — premier vrai chapitre (24/09/2026, 22 h 00)

  Outil : `test_voix/_PAYANT_banc_desaccords.py` (+ lanceur `_PAYANT_BANC_DESACCORDS.bat`,
  + modes **gratuits** `--liste-chapitres` et `--verifier`). Chapitre choisi par
  Laurent : **livre 28 (22/11/63), chapitre 14** (l'index en base ; le lecteur
  l'affiche « Chapitre 15 ») — celui des deux Al. **990 phrases**. Coût : quelques
  centimes (l'estimation prudente de l'appli disait 0,05 $ + 0,03 $). Rapport :
  `test_voix/banc_desaccords_livre28_ch14_20260924_2200.txt`.

  **Gemini et DeepSeek sont d'accord sur 860 phrases sur 990 — 87 %.** Il reste
  **130 désaccords**, et le classement **par motif** (fait par
  `_essais/_classer_banc.py`, hors ligne, gratuit) dit exactement où ça casse :

  | Nombre | Qui dit « narration » | Ce que la phrase a de particulier | Qui a raison |
  |---|---|---|---|
  | **13** | DeepSeek | elle **commence par un tiret** (« – Qu'est-ce que vous racontez, Hattie ? ») | **Gemini** (un tiret = une réplique, aucun doute) |
  | **7** | DeepSeek | elle **commence par «** (« « Non mais, c'est pas vrai, vous déconnez ! ») | **Gemini** |
  | 1 | DeepSeek | elle commence par « ») » | **Gemini** |
  | 13 | DeepSeek | phrase **nue** capitalisée (« C'est vous que j'aime le plus. », « Pan ! ») | **Gemini** (répliques dont le guillemet a disparu) |
  | **76** | Gemini | phrase **nue** capitalisée (« Je lui dis que je m'en dispenserais… », « Quelle autre en vérité ? ») | **partagé** : discours rapporté (Gemini a raison) OU suite d'une citation ouverte (DeepSeek a raison) |
  | 16 | — | deux **personnages** différents (dont de simples variantes de nom) | au cas par cas |
  | 2 | Gemini | texte nu en minuscule (« tenez… ») | à voir |
  | 1 | DeepSeek | « gueula-t-il. » | **Gemini** (c'est une incise) |

  **Les deux enseignements, et ils sont concrets :**
  1. **Le plus gros défaut de DeepSeek est mécanique, pas « intelligent »** : il
     envoie au narrateur des phrases qui **commencent par un signe de dialogue**
     (tiret ou guillemet) — **21 cas dans ce seul chapitre**. Cause trouvée et
     VÉRIFIÉE dans le prompt : **le mot « tiret » n'y apparaît nulle part**
     (contrôle fait sur `_build_prompt` : « guillemet » oui, « tiret » non). Une
     seule phrase de consigne devrait corriger ces 21 cas par chapitre.
     **MESURÉ le 25/09/2026 à 00 h 02 — et le résultat est NUANCÉ.** La consigne
     a été ajoutée au prompt (consigne 10, « un dialogue peut aussi être marqué
     par un tiret cadratin », copie datée
     `modules/voice_casting.py.bak_avant_regle_tiret_20260924`) puis le banc a été
     rejoué **sur le même chapitre**, avec les mêmes deux moteurs (coût ~0,09 $) :
     - **la famille visée est bien cassée : « réplique à tiret → narration » chez
       DeepSeek passe de 13 à 3** (et « ouvre une citation » de 7 à 5) ;
     - **les désaccords NETS (narration d'un côté, personnage de l'autre)
       tombent de 114 à 55** : sur les phrases « nues », Gemini donnait
       « narration » 76 fois, il ne le fait plus que 31 fois ;
     - **mais le total monte : 130 → 153 désaccords**, et l'accord baisse
       (87 % → 85 %). Ce qui monte, ce sont les désaccords **de PERSONNE**
       (16 → 97) : les deux moteurs sont maintenant d'accord pour dire qu'« un
       personnage parle », mais pas d'accord sur LEQUEL.
     ⚠️ **Ce que ce chiffre ne dit pas, et il faut le dire** : **un seul essai ne
     permet pas d'attribuer la hausse à la consigne**. Les deux moteurs sont
     **génératifs** (mesure du 24/09 : le petit local a donné 52 % puis 9 % sur le
     même lot) : la variance d'un essai à l'autre n'a **jamais** été mesurée sur
     ce banc. Pour trancher, il faut un **contrôle** : rejouer une fois de plus
     avec le même prompt (≈ 0,09 $), ou faire l'A/B complet (revenir en arrière,
     rejouer, remettre la consigne) — **décision de Laurent**. Ce qui est acquis :
     **le défaut mécanique visé est réparé**, et la moitié des désaccords les plus
     audibles a disparu.
     **A/B COMPLET, la même nuit (25/09/2026, ~0,18 $)** — Laurent : « Faire l'A/B
     complet (remettre l'ancien prompt, rejouer, remettre la consigne) ». L'ancien
     prompt est rechargé **sans toucher au fichier** (outil
     `_essais/_PAYANT_ab_consigne_tiret.py`, qui lit la copie datée et vérifie le
     patch AVANT de payer), puis trois passes sont comparées
     (`_essais/_comparer_trois_bancs.py`, gratuit) :

     | Passe | Prompt | Accord | Désaccords | **NETS** | PERSONNE | NOM | base du côté de Gemini |
     |---|---|---|---|---|---|---|---|
     | 1 (24/09, 22 h) | ancien | 87 % | 130 | **114** | 6 | 10 | 74 |
     | 2 (25/09, 00 h) | **nouveau** | 85 % | 153 | **56** | 87 | 10 | **29** |
     | 3 (25/09, A/B) | ancien | 83 % | 165 | **119** | 42 | 4 | 102 |

     **Ce que ça apprend, et c'est plus fin que le premier coup d'œil** :
     - **le NOMBRE TOTAL est bruité** : les deux passes à l'ANCIEN prompt donnent
       130 puis 165 désaccords (mêmes moteurs, même chapitre) — soit ±35. Un seul
       essai ne prouve donc rien sur le total ;
     - **les NETS, eux, sont un signal net** : 114 et 119 à l'ancien prompt, **56**
       au nouveau. La consigne **divise par deux les désaccords les plus audibles**,
       et c'est bien l'effet visé (une réplique laissée au narrateur, c'est une voix
       qui manque) ;
     - **mais elle fabrique des désaccords de PERSONNE** (6-42 → **87**) : moins de
       « qui parle ? », plus de « c'est qui, ce personnage ? » ;
     - **et la base décroche** : à l'ancien prompt, la base (l'attribution actuelle,
       faite par Gemini) est du côté de Gemini **74** et **102** fois ; au nouveau
       prompt, plus que **29** fois, et **0** côté DeepSeek — autrement dit, sur
       **124 des 153** phrases contestées, **aucun des deux moteurs** ne rejoint ce
       qui existe dans le livre.
     🔎 **Un risque repéré dans les motifs, et il compte** : les « phrases nues
     capitalisées » où Gemini donnait « narration » tombent de **76-96 à 31**. Or
     cette famille mélange deux choses indiscernables (mesure du 24/09) : du
     **discours rapporté** (« Je lui dis que je m'en dispenserais… »), que Gemini
     avait raison de laisser au narrateur, et des **suites de citation**, que
     DeepSeek avait raison de donner au personnage. En insistant sur « une phrase
     qui commence par « n'est jamais de la narration », la consigne a
     vraisemblablement été **généralisée** par le modèle. **La consigne n'est donc
     pas gratuite : elle échange un défaut audible contre un autre.**
     ⚠️ Rappel du piège mesuré le 23/09 sur le MÊME sujet : une règle
     déterministe « un tiret vaut une réplique » **ne marche pas** ici — sur les
     147 morceaux concernés de *Notre-Dame*, l'essentiel sont des **digressions de
     l'auteur** qui commencent aussi par un tiret. La piste déterministe n'est
     donc pas un raccourci évident : elle demande sa propre mesure.
     **Décision laissée à Laurent** : garder la consigne (moins de répliques au
     narrateur, plus d'incertitude sur LE personnage), la **restreindre au seul
     cas du tiret** (retirer la phrase sur le guillemet), ou revenir en arrière —
     la copie datée `voice_casting.py.bak_avant_regle_tiret_20260924` rend le
     retour immédiat.

  ### Question de Laurent (25/09/2026) : « Notre-Dame, avec un guillemet fermant à la fin d'un dialogue, parfois après pas mal d'échanges »

  **La crainte, mot pour mot** : « Ce qui m'inquiète avec le guillemet, c'est que
  *Notre-Dame de Paris* est écrit avec un guillemet fermant à la fin d'un dialogue,
  parfois après pas mal d'échanges entre les personnages. » Autrement dit : si une
  citation s'ouvre sur « et ne se referme » que plusieurs répliques plus loin, deux
  mécanismes du projet deviennent dangereux — la **consigne 9** du prompt (« tant
  que la citation n'est pas refermée, TOUTES les phrases gardent le même locuteur »)
  et le filet **`_harmonize_open_quotes`**, qui force ce même locuteur.

  **MESURÉ le 25/09/2026** (`_essais/_mesurer_citations_longues.py`, gratuit, qui
  reproduit **exactement** la logique du filet, borne comprise) :

  | Livre | Groupes de 2 phrases et plus | Le plus long | Groupes avec ≥ 2 répliques au tiret | Échanges **préservés** | **Aplatis** |
  |---|---|---|---|---|---|
  | 34 — Notre-Dame | 605 | 18 phrases | 9 | **8** | **1** (4 phrases, voix `foule`) |
  | 28 — 22/11/63 | 767 | 10 phrases | 20 | **20** | 0 |
  | 33 — Shantaram | 560 | 7 phrases | 21 | **21** | 0 |
  | 16 — Monte-Cristo t.5 | 247 | 10 phrases | 3 | **3** | 0 |

  **La réponse, et elle est rassurante** : les échanges à l'intérieur d'une
  citation **sont préservés** (52 cas sur 53 tous livres confondus), parce que le
  filet se **referme dès qu'une phrase ne reprend pas en minuscule** — or un nouvel
  échange commence par une majuscule ou un tiret suivi d'une majuscule. Les groupes
  restent donc **courts** (1 à 18 phrases, jamais les 1 200 phrases qu'une lecture
  naïve du compteur laissait croire).
  ⚠️ **Piège d'outil, gardé ici** : ma **première** version de cette mesure
  ignorait cette borne et annonçait des groupes de **1 222 phrases** — un chiffre
  alarmant et **faux**. C'est la relecture du code, pas la confiance dans l'outil,
  qui l'a corrigé.
  🔎 **Et la vraie conséquence de ton intuition est ailleurs, déjà mesurée** : sur
  Notre-Dame, **1 066 des 1 198 guillemets fermants sont jetés** par la découpe.
  Le compteur de citation du filet ne voit donc presque jamais la citation se
  refermer — il travaille sur l'heuristique de la majuscule. C'est **le même
  défaut** que les 76 désaccords du banc et que le « » manquant à l'écran : trois
  symptômes, une cause (l'item n°3).
  2. **La plus grosse source d'ambiguïté est NOTRE découpe** : les **76**
     désaccords « phrase nue » existent parce que **le guillemet fermant » ne
     survit pas** à la découpe (mesure de la même soirée : 134 morceaux avec «
     contre **7** avec » dans le livre 37). Le modèle ne sait donc plus **où
     s'arrête une citation** — et les deux moteurs tranchent différemment. Piste
     forte : **rattacher le » au morceau précédent** (même nombre de phrases,
     donc **aucune migration d'index** nécessaire), puis remesurer ce banc.
     **MESURÉ le 24/09/2026 au soir** (`_essais/_mesurer_guillemets_decoupe.py`,
     gratuit) : le « » est plus qu'orphelin, il est **JETÉ**. La coupe se fait
     après le point qui précède le guillemet (« … les deux.\xa0» »), le morceau
     devient « » » tout seul, et le filtre de longueur minimale (3 caractères,
     présent **des deux côtés**, Python *et* `frontend/app.js`) le **supprime**.
     Sur les 20 livres castés : **7 997 guillemets fermants perdus** — 1 066 pour
     Notre-Dame de Paris, 2 306 pour 22/11/63, 1 320 pour Shantaram — et **20**
     morceaux qui commencent par un « » » (le cas orphelin, quand le texte
     continue après : « ») Et je l'ai renvoyé à Enid… »).
     *Conséquence qu'on n'avait pas vue* : la page ne rend **que** les phrases
     (`renderChapterContent`), donc le guillemet fermant manque aussi **à
     l'écran**. Preuve sur un vrai paragraphe de Notre-Dame :
     « *Abomination ! des écoliers qui parlent de la sorte à un bourgeois ! …* »
     donne trois phrases, et la dernière arrive **sans son « » ».
     *Deux pièges de mesure, à garder* : la typographie réelle est `\xa0»`
     (espace **insécable**), donc chercher « . » » avec une espace normale ne
     trouve rien — et l'essai d'hier disait « 0 morceau avec « » sur
     Notre-Dame parce qu'il ne regardait que les **3 premiers chapitres** (les
     préfaces, sans dialogue) : le livre en compte **1 209 « pour 1 198 »**.
  3. Le reste est marginal : 16 cas de personnage, dont de simples variantes de
     nom (« bibliothecaire_de_nokomis » / « bibliothecaire »).

  **Aucun code n'a été touché pour ces deux pistes :** ce sont des décisions à
  prendre (le prompt est calibré, et la découpe a fait l'objet d'une migration
  d'index) — notées ici pour une prochaine session, avec la mesure qui les
  justifie.

  ### Question de Laurent (24/09/2026) : les deux moteurs sont-ils au même niveau de réflexion ?

  **Réponse courte : non par le même mécanisme, mais oui en pratique — et surtout,
  on ne l'a JAMAIS mesuré.**

  - **Gemini est bridé, explicitement** : `_call_gemini` envoie
    `generationConfig.thinkingConfig.thinkingLevel = "LOW"` (avec repli sur le
    réglage par défaut si l'API répond 400). C'est documenté dans
    `ARCHITECTURE.md` (« Modèle utilisé : `gemini-3.7-flash`, appelé avec
    `thinkingLevel: "LOW"` »). **Ce n'est pas une hypothèse, c'est dans le code.**
  - **DeepSeek n'a pas de réflexion du tout** : `_call_openai_compatible` n'envoie
    aucun paramètre de raisonnement, et le modèle utilisé est `deepseek-chat`, qui
    **n'est pas** un modèle de raisonnement (DeepSeek en propose un autre,
    `deepseek-reasoner`, que nous n'utilisons pas). Donc il n'est pas « bridé » :
    il **ne pense pas**.
  - **En pratique, les deux sont donc proches** : nos rapports affichent
    **0 token de réflexion** pour Gemini à chaque passe (mesuré dans
    `data/journal_tokens.csv`/les rapports). Le réglage `LOW` revient donc à
    « presque pas de réflexion », soit le même ordre de grandeur que DeepSeek.
  - **Ce qui reste inconnu, et c'est le vrai sujet** : **on n'a jamais regardé si
    ce bridage coûte en qualité**. Le BACKLOG garde la trace d'une hypothèse
    démentie (« la réflexion explique la facture » → 0 token mesuré), mais pas
    d'une mesure « LOW contre MEDIUM ». **Ça se mesure** : le même chapitre, le
    même prompt, seulement le niveau de réflexion change — puis on regarde où
    Gemini change d'avis (Gemini contre Gemini) et si les 76 cas ambigus du banc
    se stabilisent. **Attention au coût** : les tokens de réflexion sont facturés
    au tarif de SORTIE (3,50 $/M) ; à ~3 000 tokens de réflexion par appel et
    ~170 appels pour un livre, on parle de **1 à 3 $ de plus par livre** — d'où
    l'intérêt de mesurer avant de débrider.

  **Et le prompt est le même pour les deux** (à la virgule près) : seul
  l'**emballage d'API** diffère (`contents/parts` + `responseMimeType` + le
  filtre de sécurité de Google d'un côté ; `messages` + `response_format
  json_object` de l'autre). La comparaison entre moteurs porte donc bien sur le
  **moteur**, pas sur la consigne. *Position du projet* : garder **un prompt
  unique** (c'est ce qui rend la comparaison honnête, et c'est la leçon de la
  règle de découpe écrite quatre fois) — et quand une règle manque (le **tiret**),
  l'ajouter pour **tout le monde** puis remesurer les deux.

  ### MESURE du 24/09/2026 (22 h 33) : que coûte le bridage de Gemini ?

  Laurent : « oui on peut essayer le Gemini débridé et comparer ». Nouvelle
  option du banc : `--reflexion MEDIUM` ajoute une colonne **Gemini MEDIUM** à
  côté de **Gemini LOW** (le réglage de l'appli), même prompt, même chapitre.
  Rapport : `test_voix/banc_desaccords_livre28_ch14_20260924_2233.txt`.

  | Mesure | Gemini LOW (l'appli) | Gemini MEDIUM |
  |---|---|---|
  | Accord entre les deux | **974 / 990 phrases — 98 %** | (idem) |
  | Désaccords | **16** (3 nets, 12 de personne, 1 de nom) | (idem) |
  | Durée | 15,3 s | **40,9 s** (×2,7) |
  | Tokens de réflexion | **0** | **11 529** (≈ 1 650 par appel) |
  | Coût de ce chapitre | ~0,037 $ | **~0,077 $ (×2,1)** |

  **Verdict : le bridage ne coûte presque rien — on garde `LOW`.** Débrider
  change **16 phrases sur 990 (1,6 %)** et **double le prix** (les tokens de
  réflexion sont facturés au tarif de sortie : ils pèsent **la moitié** de la
  note d'une passe MEDIUM). Sur un livre de ~35 chapitres, cela ferait **+1,3 à
  1,5 $** pour 1,6 % de phrases différentes. **Le choix de l'appli est donc
  justifié — et maintenant il est mesuré, plus supposé.**

  **Deux détails qui comptent** :
  - parmi les 3 désaccords « nets », **au moins un est MEILLEUR avec MEDIUM**
    (#893 : « ») et quand j'ai répondu par la négative, il m'a demandé mon nom… »
    — MEDIUM reconnaît de la **narration** là où LOW avait attribué un
    personnage) : la réflexion rattrape donc parfois une vraie faute, mais
    rarement ;
  - et les 3 « nets » sont **encore des fragments de citation** (« ») … ») :
    c'est la **même famille** que les 76 cas du banc — donc **le vrai levier
    reste la découpe (le guillemet fermant »), pas le niveau de réflexion**.

  ### Les 12 désaccords « de personne » : le TEXTE tranche (24/09/2026)

  Laurent : « on finit là-dessus, les 2 scènes ». Les 12 désaccords étaient
  concentrés sur **deux scènes** — et le texte du livre les départage tout seul.

  **Scène 1 — l'élève (phrases #150-151, chapitre 14).** Le texte : « *Si seulement
  vous étiez là tout le temps, monsieur Amberson, m'a-t-il dit avec son plaisant
  accent du Sud* » puis « *C'est vous que j'aime le plus* » et « *un gamin de
  dix-sept ans* ». LOW dit `eleve`, MEDIUM dit `mike_coslaw`, la base dit
  **`Eleve football`**. Ce que dit la **fiche** :
  - `Eleve football` → **2 phrases**, voix **`piper:upmc:1`** (une voix générique) ;
  - `Mike Coslaw` → **138 phrases**, voix `kyutai:5790_4893_000052-0001`.
  Or Mike Coslaw est bien un lycéen du livre (chapitre 15 : « *Michael Coslaw
  était là. En larmes* »). **Si c'est le même garçon, 2 répliques sont lues par
  une voix générique au lieu de la sienne** — micro-défaut, mais audible.
  *Question posée à Laurent : cet élève, est-ce Mike Coslaw ?*

  **Scène 2 — la bibliothèque (phrases #300-308, chapitre 14).** Le texte **nomme
  la personne noir sur blanc** : « *C'était la voix de **Hattie Wilkerson**, mais
  on aurait dit que la charmante vieille dame était coincée dans un tonneau en
  acier géant* ». Donc :
  - **la BASE a raison** (`Hattie Wilkerson`, 33 phrases, voix `kokoro:am_michael`) ;
  - `bibliothecaire_de_nokomis` / `bibliothecaire_nokomis` (ce que dit LOW) sont
    des **entrées fantômes de la fiche** : **0 phrase, aucune voix** → sans effet
    à l'oreille (c'est le « 28 % d'entrées mortes » vu en direct) ;
  - **MEDIUM se trompe franchement** : il donne la scène à `Sadie Clayton`, un
    personnage principal avec **1 599 phrases** — l'aurait-on suivi que la
    bibliothécaire aurait parlé avec la voix de Sadie.

  **Bilan de l'expérience « débridé », sans ambiguïté** : sur ces 12 phrases,
  **la base (Gemini LOW) avait le bon locuteur**, MEDIUM fait **une vraie erreur**
  (Sadie) là où LOW restait seulement **vague** (nom générique), et le niveau de
  réflexion n'a donc rien apporté. **On garde `LOW`**, définitivement — et les
  désaccords « de personne » étaient surtout des **écarts de NOM** (nom générique
  contre nom propre), pas des erreurs d'attribution.

  ### DÉFAUT TROUVÉ À L'OREILLE par Laurent (24/09/2026) : les incises « m'a-t-il dit »

  Retour de Laurent, mot pour mot : « *l'incise « m'a-t-il dit avec son plaisant
  accent du Sud. » est dite par Eleve football. Elle est passée au travers du
  découpage certainement.* » **Il a raison, et c'est mesuré.**

  **Le contrôle** (`_essais/_controler_incise_eleve.py`) : sur la phrase #150 du
  livre 28, `incises.incises(phrase)` renvoie **une liste vide** → le module ne
  reconnaît pas l'incise → **c'est bien le personnage qui la lit**. Or le livre 28
  est réglé sur `incises_narrateur = 1` : cette incise **devrait** être dite par
  le narrateur.

  **Pourquoi, exactement** (lu dans le code, pas supposé) : les motifs du module
  exigent une **virgule ou un tiret devant le verbe**
  (`MOTIF_PRONOM`/`MOTIF_NOM` : `[,—]\s*(verbe)...`), et le motif d'incise **en
  tête de phrase** (`MOTIF_DEBUT`) n'accepte qu'un **NOM** après le verbe
  (« *Fit celui-ci avec sa voix demi-railleuse…* »). Deux formes très courantes du
  français lui échappent donc :
  1. **l'incise en tête avec un PRONOM** : « *Demanda-t-elle.* », « *murmura-t-il.* »,
     « *dit-il.* » ;
  2. **le pronom objet AVANT le verbe** : « *m'a-t-il dit* », « *m'annonça-t-il* »,
     « *lui demanda-t-elle* » — et le roman est écrit **à la première personne**,
     donc cette forme y est partout.
  Un contrôle sur 12 formes exactes (`_essais/_tester_incises_formes.py`) le
  montre noir sur blanc : « *« Entre, dit-il.* » est reconnue, mais « *dit-il.* »,
  « *demanda-t-elle.* » et « *m'a-t-il dit* » ne le sont **pas**.

  **Combien ça pèse** (`_essais/_mesurer_incises_inversees.py`, gratuit, sur les
  vrais textes) :

  | Livre | Phrases | Incises de cette famille | Reconnues | **Laissées au personnage** |
  |---|---|---|---|---|
  | **28 — 22/11/63** | 25 216 | 139 | **7** | **132 (95 %)** |
  | **16 — Monte-Cristo t.5** | 5 127 | 68 | 16 | **52 (76 %)** |

  Exemples laissés au personnage : « *« Entre, m'a-t-il dit.* », « *« Je suis
  désolé mais c'était sans espoir, m'a-t-il dit.* », « *demanda-t-elle.* »,
  « *murmura-t-il.* » — c'est-à-dire les incises les plus ordinaires.

  **La piste de correction (à faire une prochaine session, rien n'a été touché)** :
  ajouter au module les deux formes manquantes — `[objet] + verbe + -t-il/-elle`
  (« m'annonça-t-il ») et `[objet] + auxiliaire + -t-il/-elle + participe`
  (« m'a-t-il dit ») — plus la forme en tête avec pronom, et quelques verbes
  absents de la liste (« gueula », « susurra »…). **Le gain se mesurera** avec les
  deux outils ci-dessus (avant/après sur les mêmes livres), et se **validera à
  l'oreille** par Laurent sur le chapitre 14 — dont on connaît maintenant les cas
  exacts. C'est une modification qui change ce qu'il ENTEND : donc niveau 3, et
  une écoute de contrôle obligatoire.

  **SIMULATION mesurée le 24/09/2026 au soir, outil
  `_essais/_simuler_incises_inversees.py`** (gratuit, lecture seule : les nouveaux
  motifs vivent dans le script, le module de l'application n'a pas été touché).
  Trois corrections simulées : objet + verbe + inversion (« , m'annonça-t-il »,
  « , me dit-il »), objet + auxiliaire + inversion + participe (« , m'a-t-il dit »),
  et incise en tête à pronom (« demanda-t-elle. »). Résultats :
  - **11 des 13 formes exactes passent** (avant : **3 sur 13**) : « demanda-t-elle. »,
    « murmura-t-il. », « dit-il. », « gueula-t-il. », « m'a-t-il dit »… Les deux
    qui restent dehors : « Fit celui-ci avec sa voix demi-railleuse… » (incise de
    NOM en tête MAJUSCULE — la variante qui la récupérait est écartée ci-dessous)
    et « m'a-t-elle dit de ce ton cassant » (il faudrait l'extension de
    `DEBUT_COMPLEMENT` à « de ce ton… », non retenue — voir la variante) ;
  - **la variante « majuscules » est ÉCARTÉE, et mesurée** : rendre `MOTIF_DEBUT`
    insensible à la casse récupère bien « Fit celui-ci… » / « Repondit Morrel. »,
    mais elle **abîme une réplique réelle** — « *Dis voir, Mike, vous nous
    préparez quoi…* » perd son « Dis voir, » (le verbe « dis » + le mot
    majuscule « Mike » sont pris pour une incise). **1 faux positif sur les
    30 343 phrases** : peu, mais sur une vraie parole, et sans contrepartie
    (1 seule incise de plus dans le tome 5). La bonne réponse est déjà dans le
    correctif : le motif d'incise EN TÊTE **à pronom** est, lui, insensible à la
    casse (c'est lui qui reconnaît « Demanda-t-elle. ») ; la forme à NOM
    (« Repondit Morrel. », « Fit celui-ci… ») **reste dehors et on l'assume** —
    c'est elle qui portait le faux positif ;
  - **la variante « suites de » (`DEBUT_COMPLEMENT`) n'est PAS retenue** : elle
    rattrape 2 phrases de plus dans le livre 28 (« , poursuivit-elle sur un ton de
    neutralité objective. »), toutes justes, mais c'est un autre sujet que
    l'inversion — et elle n'a pas été validée à l'oreille ;
  - **`VERSION_CACHE` n'a PAS besoin d'être incrémenté, et c'est vérifié dans le
    code** (l'item « Incises de participe et d'auxiliaire », plus bas, le
    demandait) : la clé du cache porte le texte **déjà nettoyé** — `modules/tts.py`
    appelle `_clean_text` **avant** `_tts_cache.get_audio`, et la clé est le
    hachage de ce texte (le commentaire du module le dit lui-même :
    « changer la table ne peut PAS resservir un ancien audio »). Une incise
    retirée, c'est un texte différent, donc une clé différente. Les entrées
    devenues inutiles restent dans le cache : du poids mort, pas un défaut.

  ### LE CORRECTIF D'INCISES, LIVRÉ le 24/09/2026 au soir

  *Fichiers* : `modules/incises.py` (nouveau bloc « LES INCISES INVERSÉES » +
  `_matches` qui l'inclut), **copie datée**
  `modules/incises.py.bak_avant_inversions_20260924` (le retour arrière tient en
  une commande) ; test neuf `test_voix/test_incises_inversees.py` (**37 contrôles**,
  enregistré dans `lancer_tous_les_tests.py` — sans quoi il ne tournerait jamais,
  piège du 21/09) ; section 5 de `test_voix/test_incise_seule.py` mise à jour
  (l'auxiliaire à la 3e personne est désormais reconnu : la phrase se TAIT sans le
  drapeau et SE DIT avec — c'est la preuve que le correctif est branché jusque
  dans le serveur).

  *Ce qui est reconnu* : objet + verbe + inversion (« , m'annonça-t-il », « , me
  dit-il »), objet + auxiliaire + inversion + participe (« , m'a-t-il dit avec son
  plaisant accent du Sud. » — **le cas que Laurent a entendu**), **sujet « je »**
  (« , ai-je répondu »), **auxiliaire sans objet** (« , a-t-il confirmé »), et
  l'incise en tête à pronom (« demanda-t-elle. »).

  *Ce qui reste dehors, et pourquoi* : « Fit celui-ci… » / « Repondit Morrel. »
  (incise de nom en tête à majuscule — la variante qui la récupérait abîmait
  « Dis voir, Mike… ») et **l'objet + verbe + nom** (« , me dit Annette
  Founijello. ») : cette dernière forme reste **le seul morceau de la famille
  laissé de côté**, avec son chiffre à prendre (`_moisson_incise_proto.py`).

  *Vérifié* : suite complète **TOUT EST OK** (tous les tests Python et JS, dont le
  nouveau), `py_compile` du module, et la mesure avant/après rejouée sur les deux
  livres **avec le module livré** (et non plus avec une simulation) : les chiffres
  ci-dessus sont ceux du code en place. **Restent à faire deux choses, à la main
  de Laurent** : l'**écoute du chapitre 14** de 22/11/63 (les cas exacts sont
  connus : phrases #31, #171, #339, #539, #588, #150) — et, si elle est bonne,
  la même écoute sur un passage de Shantaram (697 incises de la famille, le plus
  gros livre).
  - **livre 28 : laissées au personnage 157 → 77** (reconnues 7 → 87) ;
    **livre 16 : 56 → 22** (reconnues 16 → 50) — ce sont les chiffres du
    correctif **livré** (voir le paragraphe « LE CORRECTIF » plus bas) ;
  - **le sujet « JE » change tout, et il a été ajouté** : le premier correctif
    (objet + 3e personne) corrigeait **66 phrases** dans le livre 28 ; avec « je »
    et l'auxiliaire sans objet, il en corrige **203** (livre 16 : 48 → 51). C'est
    la forme du récit à la première personne — « ai-je dit », « ai-je pensé »,
    « ai-je répondu », « a-t-il confirmé », « a-t-il enchaîné » — et c'est la plus
    fréquente de ce livre. Mesure : **203 changements, 203 de la famille, ZÉRO
    effet de bord** (livre 16 : 51/51) ;
  - **effets de bord : ZÉRO** sur les 30 343 phrases des deux livres. Les 66
    (livre 28) et 48 (livre 16) phrases dont la **version parlée** change sont
    **toutes** de la famille visée ; **aucune** phrase vidée (garde-fou vital),
    **aucune** nouvelle « incise seule » ;
  - **le piège de la liste de verbes, à retenir** : `incises.VERBES` contient des
    **formes conjuguées** (« demanda », « soupira »), pas des radicaux — une liste
    tirée de `decoupage.VERBES_DE_PAROLE` (qui, lui, donne des radicaux) **ne
    trouve rien** : « gueul » ne matche pas, « gueula » matche. Première version
    de la simulation fausse pour cette raison.
  *Deux variantes mesurées* : la variante stricte (les trois motifs) et une
  variante qui élargit en plus `DEBUT_COMPLEMENT` à « de ce ton cassant » /
  « du même ton » (2 phrases de plus sur le livre 28, dont « , poursuivit-elle
  sur un ton de neutralité objective. » — juste, mais c'est un autre sujet).







  **Décisions de Laurent, le 24/09/2026 au soir** :
  - **Mistral : on laisse tomber** (mot pour mot). Conséquence assumée : le
    **bouton Mistral** de la fenêtre de choix du moteur reste en place et
    **échouerait** sur son compte (403 sur `mistral-large-latest`). Rien n'a été
    modifié dans l'appli ; si un jour ça devient gênant, les deux sorties sont
    connues : griser le bouton avec une explication (comme le bouton local quand
    Ollama est éteint), ou le pointer sur un modèle de son palier — en sachant
    que `mistral-small-latest` a mis **61 s** là où Gemini met **2,4 s** ;
  - **OpenAI : il refait une clé** (il n'a que ces réglages à sa disposition dans
    le tableau de bord). Ce qu'il faut choisir, et **pourquoi** : **Owned by
    You** (pas « Service account », qui demanderait des droits en plus) ;
    **Project** = un projet **autre que celui de la clé actuelle** (le projet
    actuel n'autorise aucun modèle : `GET /v1/models` renvoie une liste vide) ;
    **Permissions = All** (et surtout pas « Read only », qui interdit les appels
    de génération, ni « Restricted », qui demanderait de cocher à la main les
    autorisations de modèle) ; **Expiration** = la plus lointaine possible
    (« Never »), sinon la clé s'éteindra un jour sans prévenir. Nom suggéré :
    `nimm-epub`.
  - *Si la liste reste vide après ça* : le blocage n'est plus la clé mais
    **l'organisation / la facturation** côté OpenAI — on le saura en relançant le
    contrôle (`GET /v1/models`, gratuit, puis un essai sur un nom de modèle très
    courant comme `gpt-4o-mini` pour distinguer « mauvais nom » de « pas de
    droits »).
  - **Contrôle du 24/09/2026 à 20 h 35, après la nouvelle clé** : la clé est
    bien **neuve** (le fichier a changé à 20 h 33, une seule ligne
    `OPENAI_API_KEY`) et elle **s'authentifie** — mais elle a été créée dans
    **le même projet** que la précédente (même identifiant de projet dans chaque
    refus), et ce projet **refuse TOUS les modèles** : `gpt-4o-mini`, `gpt-4o`,
    `gpt-4.1-mini` et `gpt-5.4-mini` renvoient tous le même 403
    `does not have access to model` / `model_not_found`. **Ce n'est donc ni la
    clé, ni le nom du modèle : c'est le projet qui n'a aucun modèle ouvert.**
    Tous ces essais sont des **refus** : ils n'ont rien coûté.
    *La sortie* : prendre un **autre projet** dans la liste déroulante « Project »
    de l'écran de création (ou créer un projet neuf, qui vient avec les modèles
    ouverts), clé en **Permissions = All** — puis relancer le contrôle, qui est
    gratuit. Si la liste reste vide avec un projet neuf, le suspect suivant est
    l'**accès API de l'organisation** (facturation / vérification), et le message
    d'erreur changera de forme : c'est ce qui le dira.





- [ ] **🎭 Casting : tri par âge, libellé plus court dans les fenêtres étroites,
  et une voix qui ne doit pas être remplacée en silence** — trois demandes de
  Laurent, notées le **21/09/2026** (retour d'écoute de 6 h).
  1. **Tri par âge** : « des boutons juste pour trier les voix par âge pour le
     moment : Enfant 👦, Jeune 👨‍🦱, Adulte 🧑‍🦲, Vieux 👴 ». Les valeurs
     existent déjà dans ses **annotations d'écoute** (`CRITERES_VOIX["age"]` :
     `enfant`, `jeune`, `adulte`, `mur`, `vieux`) — **335 voix annotées** au
     21/09/2026 (enfant 7, jeune 84, adulte 157, **mûr 73**, vieux 14).
     **✅ LIVRÉ le 21/09/2026** :
     - **c'est un FILTRE** : quatre boutons 👦 Enfant / 👨‍🦱 Jeune / 🧑‍🦲 Adulte /
       👴 Vieux, plus « Tous les âges » ; cliquer sur « Jeune » **n'affiche que
       les jeunes**, et le bouton actif affiche la catégorie choisie ;
     - **un filtre Homme / Femme** sur les mêmes lignes (♀️ Femmes / ♂️ Hommes /
       « Hommes et femmes ») : l'âge est celui de la **voix portée**, le genre
       celui de la **fiche** du personnage ;
     - **« mûr » est retiré** : la valeur disparaît de `CRITERES_VOIX`
       (`main.py`), et les **73 voix** qui la portaient ont été **migrées vers
       « adulte »** (`data/annotations_voix.json`, copie datée
       `...bak_avant_4_ages_20260921_1904`) — sans cette migration, l'API aurait
       refusé toute modification sur ces 73 fiches (elle rejette les valeurs hors
       liste). Âges après migration : **adulte 230, jeune 84, vieux 14,
       enfant 7** ;
     - parce que le serveur sert **une seule liste**, les 4 âges valent **aussi**
       pour les menus d'annotation de la fenêtre **« Écouter les voix »** (c'est
       la question de Laurent : « tu peux modifier dans "écouter voix" également ? »
       → oui, et **sans double travail**) ;
     - une ligne jamais annotée (âge inconnu) **ne passe aucun filtre d'âge** :
       c'est voulu — on cherche ce qu'on a entendu, pas ce qu'on ignore ;
     - le filtre **se combine** avec la recherche et avec la barre d'état, et il
       est **remis à zéro** à la fermeture de la fenêtre (comme la recherche :
       jamais de filtre oublié qui ferait croire à des personnages disparus).
     *Vérifications* : `test_voix/test_filtre_age_casting.js` (**30 contrôles**,
     rien à allumer) ; `test_ids_ecran.py`, `test_lire_moi.py` et les autres tests
     au vert (**36 tests** au total).
     **Ses décisions, dans ses mots** (21/09/2026) :
     - c'est un **FILTRE**, pas un tri : « On filtre selon le critère
       sélectionné. Cliquer sur "jeune" n'affiche que les jeunes. Les boutons
       qui sont actifs affichent la catégorie. » ;
     - **« mûr » disparaît** des voix : « On garde juste enfant ; jeune ;
       adulte ; vieux » → les **73 voix annotées « mûr » sont rangées dans
       Adulte** (migration de `data/annotations_voix.json`, **avec copie datée**
       — et la valeur est retirée de la liste proposée, sinon elle réapparaît
       dans les menus) ;
     - **en plus, un filtre Homme / Femme** : « Idéalement un filtre ; Homme /
       Femme et les 4 âges. »
     *Où* : sur les **lignes de personnages** du casting (leur voix a un âge et
     un genre), à côté des deux barres existantes (« Femmes / Hommes » des voix
     proposées, « État des personnages »).
  2. **Le texte de l'aperçu des voix est trop long** dans les fenêtres étroites :
     « le texte est très gros, avant il tenait sur une ligne ». Diagnostic : ce
     n'est pas la police, c'est le **libellé** — `♀️ Amélie 🇫🇷🇬🇧 Mûre grave — 🎎`
     (symbole de genre + prénom + deux drapeaux + âge + timbre + icône du
     moteur) dans un menu large de **45 %** (`.cast-voice-select`) ; avant,
     « Amélie 🇫🇷 — Kokoro » tenait sur une ligne. Correctif proposé : **libellé
     court** (symbole + prénom + drapeau) dans les deux fenêtres étroites
     (casting et « Voir qui parle »), **libellé complet** là où il y a la place
     (fenêtre « Écouter les voix »).
     **22/09/2026 — suite : le « fond très clair » et la « grosse police » ne
     viennent PAS de l'application.** Laurent, en regardant le pied du lecteur :
     « Quand j'ouvre le menu où j'ai toutes les voix, la police de caractère est
     très grande, sur fond très clair. » Vérifié dans `frontend/styles.css` :
     **aucun fond blanc n'y existe** (toutes les couleurs sortent de `:root` —
     `--bg #0d0d0d`, `--bg-surface #161616`, `--bg-card #1c1c1c`…), et
     `color-scheme: dark` est déclaré depuis le **15/09/2026**. Ce qu'il voit est
     donc la **liste déroulante dessinée par le téléphone** (un `<select>`
     natif) : ses couleurs et sa taille de police appartiennent à Android, pas à
     nous — **aucun CSS ne les atteint**, ni `font-size`, ni `background`.
     Deux issues possibles, **à trancher avec Laurent** :
     **(A)** **raccourcir les libellés** (le correctif déjà proposé au point 2
     ci-dessus : symbole + prénom + drapeau dans les fenêtres étroites) — petit,
     sûr, et la ligne tient alors sur une ligne ; mais le fond clair **reste**,
     puisque c'est le téléphone qui le dessine ;
     **(B)** **remplacer la liste déroulante par une fenêtre de l'application**
     (fond sombre, police choisie, libellés complets comme il les demande) —
     c'est un chantier plus lourd, à mener sur les **trois** menus de voix (une
     ligne du casting, « Voix de cette phrase », et la voix du narrateur).
     **Sa question, et la réponse mesurée** : Laurent a demandé s'il était
     possible de **forcer un saut de ligne** dans le libellé d'une voix — « si
     oui, on laisse sur la 1ère ligne : Prénom - drapeaux - âge et timbre ; sur
     la 2ème ligne : moteur - nom du personnage portant la voix / LIBRE ».
     **La réponse est NON**, et elle a été **mesurée** le 22/09/2026
     (`test_voix/test_libelle_deux_lignes_rendu.py`, Chromium) : un libellé qui
     porte un saut de ligne occupe **exactement la même hauteur** qu'un autre —
     le navigateur **aplatit** le saut, même avec `white-space: pre-line` sur les
     options (la règle s'applique bien à l'option, la hauteur ne bouge pas).
     Seul reste le repli **automatique** d'un libellé trop long — c'est ce que
     Laurent voyait —, mais il est **subi** : on ne choisit pas où il tombe. Le
     saut de ligne et la règle CSS ont donc été **retirés le jour même** (garder
     du code sans effet ferait croire que ça marche) ; la trace est dans
     `app.js` (`_libelleVoix`) et `styles.css`, pour ne pas refaire l'essai.
     **Conséquence** : les deux voies ci-dessus restent les seules, et (B) est la
     seule qui donnera ses **deux lignes choisies**.
     **CHOIX DE LAURENT, 22/09/2026 : la VOIE (B).** Sa réponse : « B — remplace
     le menu par une liste NIMM : deux lignes comme je les veux, fond sombre,
     petite police. » La voie (A) — libellés courts — **n'est donc pas retenue**
     pour l'instant.
     *Ce que ça veut dire, concrètement* : le **menu déroulant** laisse la place à
     une **liste de l'application** — de vrais éléments de page, donc **fond
     sombre, police choisie**, et lisible sur **deux lignes** :
       1. symbole, prénom, drapeaux, âge et timbre ;
       2. icône du moteur, puis l'état de la voix (« · LIBRE », « · Edmond »,
          « · narrateur », « · partagée (2) »).
     Chaque ligne garde un **▶ d'écoute**, et l'on choisit en tapant la ligne (au
     lieu du changement dans le menu).
     *Plan en trois étapes* — une par session au plus, chacune utilisable seule :
       **1.** le panneau **« Voix de cette phrase »** (un personnage, un choix :
         le plus simple, et le plus rapide à juger à l'œil sur le téléphone) ;
       **2.** le **casting** : une ligne de personnage par menu déroulant, donc le
         plus gros morceau ;
       **3.** la **voix du narrateur**, dans le pied du lecteur.
     *Risque annoncé et accepté* : **un tap de plus** pour changer une voix (le
     bouton montre la voix actuelle, il ouvre la liste), là où le menu déroulant
     s'ouvrait d'un seul tap. En échange : plus de fond clair, plus de grosse
     police, plus de lignes coupées au hasard.
     *À faire dans le même mouvement, sinon la suite de tests rougit* (c'est
     voulu : ces tests disent la vérité sur l'écran) : `test_voix/test_voix_phrase.js`
     (il vérifie `voice-phrase-select` et extrait `_remplirMenuVoixPhrase`),
     `test_voix/test_filtre_genre.js`, `test_voix/test_voix_ecoutables.js` et
     `test_voix/test_etat_casting.js` (ils extraient `_construireMenuVoix`), plus
     les `getElementById` des menus dans `frontend/app.js` (contrôlés par
     `test_voix/test_ids_ecran.py`).
     **✅ ÉTAPE 1 LIVRÉE le 22/09/2026 — le panneau « Voix de cette phrase ».**
     Le menu déroulant `#voice-phrase-select` a **disparu de la page et du
     code**. À sa place : un **champ de recherche**, un **compteur** (« 175 voix »),
     et une **liste de l'application** — chaque voix sur **DEUX lignes**
     (`♀️ Anna 🇫🇷 adulte grave` puis `🧬 · LIBRE`), un **▶** par voix pour
     l'écouter, et **un tap sur la ligne** pour choisir ; la voix portée par le
     personnage est marquée d'un **✔** et d'un liséré doré.
     *Ce qui a été fait, dans l'ordre* : `_libelleVoix` **scindé** en
     `_identiteVoix()` (symbole, prénom, drapeaux, âge, timbre) et
     `_iconeMoteurVoix()` (l'icône du moteur), ce qui garde le libellé **d'une
     ligne** partout ailleurs (badges, tiroir des voix libres, fenêtre d'écoute) ;
     une fonction **pure** `_lignesVoixListe()` qui rend les lignes (groupes
     Femmes / Hommes / Autres, tri par prénom, recherche, voix **hors liste**
     gardée sous « ⚠️ Voix actuelle ») ; `_peindreListeVoixPhrase()` qui les
     dessine ; `_choisirVoixPhrase()` qui reprend **exactement** l'ancien
     gestionnaire `change` ; `_apercuVoixPhrase(voixId, btn)` pour que **chaque ▶
     écoute SA voix**.
     *Deux défauts trouvés par le test, et corrigés* : la 2e ligne affichait
     **deux espaces** avant le « · » (la marque d'état arrive **déjà** précédée
     d'une espace), et la voix **hors liste** n'avait aucune 2e ligne définie.
     *Fichiers* : `frontend/index.html` (`#voice-phrase-liste`,
     `#voice-phrase-recherche`, `#voice-phrase-recap`), `frontend/styles.css`
     (`.voix-liste-*`), `frontend/app.js` — copies datées
     `*.bak_avant_liste_voix_20260922`, assets en `?v=20260922-4`.
     *Tests adaptés* (ils vérifiaient le menu déroulant) :
     `test_voix/test_voix_phrase.js` (la fonction pure, **50 contrôles**),
     `test_voix/test_libelle_voix.js` (les deux morceaux du libellé),
     `test_voix/test_ids_ecran.py` (côté page). *Vérifications* :
     `LANCER_TOUS_LES_TESTS.bat` — **TOUT EST OK**.
     *À voir par Laurent* : taper sur une phrase, puis choisir une voix — deux
     lignes par voix, fond sombre, la voix portée marquée d'un ✔, et la
     recherche pour retrouver un prénom dans 175 voix.
     **Son essai, et l'ajustement demandé le soir même** : « C'est beau, j'adore !
     Sur la ligne qui montre [moteur][nom personnage/LIBRE] : police blanche. La
     taille est ok. » La **2e ligne** passe donc en **BLANC** comme la première
     (elle était en gris, `--text-muted`), la taille ne bouge pas, et le contrôle
     de rendu le vérifie désormais (`rgb(232, 227, 218)`). Assets en
     `?v=20260922-5`.
     *Suite* : **étape 2** (les menus du casting) puis **étape 3** (la voix du
     narrateur).
     **✅ ÉTAPE 2 LIVRÉE le 22/09/2026 — les menus du CASTING.**
     Le `<select>` de chaque ligne de personnage a disparu : à sa place, un
     **BOUTON** (« ♀️ Anna 🇫🇷 — 🧬 », ellipse si c'est long) qui **déplie la
     LISTE sous la ligne du personnage** (un seul encart ouvert à la fois,
     hauteur limitée à 240 px, défilement à l'intérieur — le personnage concerné
     reste juste au-dessus, on ne peut donc pas se tromper de destinataire).
     *Les règles du menu sont GARDÉES telles quelles* — c'est le point sensible,
     et les tests qui les protégeaient ont été **réécrits sur la nouvelle
     structure plutôt que supprimés** :
       - le **filtre « Voix proposées »** (Toutes / Femmes / Hommes) limite
         toujours la liste ;
       - la **voix actuelle reste TOUJOURS visible**, même si le filtre la cache
         (groupe « ⚠️ Voix actuelle ») ou si son moteur est éteint ;
       - « **Pas de voix (Kyutai éteint)** » et « **Voix introuvable** » restent
         distincts, et le prénom du catalogue s'affiche au lieu de l'identifiant
         technique ;
       - la règle de **partage / déplacement** (choix explicite, jamais de
         substitution muette) est **inchangée** : `choisirVoix()` reprend le corps
         de l'ancien gestionnaire `change` à la lettre.
     *Architecture* : `_lignesVoixPersonnage()` (fonction **pure**, éprouvée sans
     DOM), `_boutonVoixPersonnage()` + `_libelleVoixBouton()`,
     `_basculerListeVoixPersonnage()`. La fonction de liste du panneau a été
     renommée **`_lignesVoixListe`** : elle sert désormais les DEUX endroits, et
     son ancien nom (« Phrase ») serait devenu trompeur.
     *Défaut trouvé par les tests, et corrigé* : la voix hors liste s'affichait
     **au-dessus de son titre** (« ⚠️ Voix actuelle ») — un `unshift` de trop dans
     le bon ordre ; le titre passe maintenant en premier.
     *Tests réécrits* (ils éprouvaient le menu déroulant) :
     `test_voix/test_filtre_genre.js` et `test_voix/test_voix_ecoutables.js`
     (sur la fonction pure, **sans faux DOM** : on éprouve la règle, pas le
     dessin), `test_voix/test_etat_casting.js` (borne de tranche) et
     `test_voix/test_tiroir_voix_libres.js` (l'annulation ET le verrou remettent
     l'ancienne voix : les deux sont vérifiés maintenant, pas une seule).
     *Fichiers* : `frontend/app.js`, `frontend/styles.css` (`.cast-voice-btn`,
     `.voix-liste-encart`), assets en `?v=20260922-6` — copies datées
     `*.bak_avant_liste_voix_20260922` (prises avant l'étape 1).
     *À voir par Laurent* : ouvrir le casting, taper sur le bouton de voix d'un
     personnage — la liste se déplie dessous, deux lignes par voix, au thème.
     *Suite* : **étape 3** (la voix du narrateur, dans le pied du lecteur).
  3. **Une voix ne doit pas être remplacée toute seule** : quand le moteur
     Pocket TTS s'est endormi (panne du matin), Laurent a retrouvé **une autre
     voix** sur son personnage — « ça m'oblige à re-sélectionner la voix pocket
     et la remettre sur le personnage ». Cause **à établir** : le menu d'une
     ligne de personnage dont la voix n'est pas proposée retombe sur sa première
     option — reste à voir si cette valeur est **enregistrée** au passage.
     C'est exactement ce que la règle du 14/09/2026 interdit : *jamais de
     substitution silencieuse*. Son idée, notée telle quelle : un bouton
     **« sauvegarder le casting »**, pour pouvoir revenir à un état connu.
  *Vérifications à prévoir* : un test JS sur le **libellé court** et sur les
  **boutons d'âge** (même méthode que `test_recherche_casting.js`), et un test
  qui **échoue** si la voix d'un personnage change sans que Laurent l'ait
  demandé.

### Retours d'écoute du 18/09/2026

- [ ] **Kokoro allemand et thaï : ça EXISTE (vérifié le 19/09/2026)** — idée de
  Laurent : « il faudrait télécharger les voix Kokoro en allemand et thaï, je
  crois qu'elles existent. Je ferais des mélanges avec ces voix pour Kokoro dans
  NIMM Voix ». Vérification faite (page officielle **et** API Hugging Face) :
  **Kokoro v1.0 n'a NI allemand NI thaï** — ses langues sont l'américain (11F/9M),
  l'anglais britannique (4F/4M), le japonais (4F/1M), le mandarin (4F/4M),
  l'espagnol (1F/2M), le français (**une seule voix : `ff_siwis`**), le hindi
  (2F/2M), l'italien (1F/1M) et le portugais-brésilien (1F/2M).
  **Mais Laurent avait raison** : les fine-tunes communautaires existent, tous en
  **Apache-2.0** (licence notée d'avance : utilisables, et **mélangeables**).
  *Allemand* — le plus utile :
  - `cryptomilk/kokoro-german-kerstin` : fournit `voices/df_kerstin.bin` **et**
    `df_kerstin.pt` — même format que nos banques de voix, et la convention
    `df_` (deutsch féminin) suit celle de Kokoro, comme notre `ff_` français ;
  - `crane-local-ai/Kokoro-82M-v1.0-German-ONNX` (97 téléchargements) : un
    **Kokoro allemand COMPLET** (`onnx/model.onnx` + `voices/df_kerstin.bin`) →
    de quoi faire tourner un moteur Kokoro allemand de bout en bout ;
  - `kikiri-tts/kikiri-german-base-51speakers-synthetic` : **51 locuteurs**
    allemands, mais **un seul** voicepack livré (`voices/victoria.pt`) : les
    autres voix sont **dans** `kikiri_german_base_51spk_ep4.pth` (~2 Go), à
    extraire — travail technique, à ne tenter que si les autres ne suffisent pas.
  *Thaï* — le plus prêt à l'emploi : `kunato/wayu-kokoro-thai-v1` (Apache-2.0)
    fournit **12 voicepacks `.pt`**, déjà nommés par âge et timbre
    (`f_teen_bright`, `f_elderly_soft`, `f_mid_warm`, `m_elderly_deep`…) →
    directement mélangeables comme nos voix de l'atelier.
  *Où* : le travail se fait dans **NIMM Voix** (téléchargement, fusion des
  banques, mélanges), pas ici. *À vérifier là-bas, avant tout mélange* : que les
  vecteurs `.pt`/`.bin` allemands et thaïs ont bien la **même dimension de
  style** que les nôtres (256), sinon le mélange est impossible ; puis
  **écouter**, comme toujours (une mesure ne remplace pas l'oreille).
  *Note de licence* : Apache-2.0 pour les trois dépôts → aucune restriction, et
  la provenance est notée ici (règle d'or de l'atelier NIMM Voix).
  ⏰ **Laurent le redemande le 19/09/2026 au soir** : « on regarde si on peut
  importer la voix allemande ? » → **prochaine chose à faire, après les
  onglets** (chantier dans NIMM Voix, pas ici).
  ✅ **Suite du 20/09/2026 — l'import allemand EST FAIT dans le lecteur.** Le
  chantier NIMM Voix a abouti le matin même : trois lots écoutés, **10 voix à
  accent allemand retenues** (« je crois qu'on est plutôt pas mal avec ça »),
  figées dans `voix_generees/voices-accent-allemand.bin` (recettes et verdicts :
  `sorties/validation_accent_allemand_20260920/FICHE_VOIX.txt`). Côté lecteur,
  les **deux étapes** de la fiche ont été faites, dans l'ordre :
  (1) **timbres fusionnés** dans `voices-v1.0.bin` → **84 → 94 voix**, copie
  datée `.bak_avant_accent_allemand_20260920`, et **aucune des 84 voix d'avant
  n'a changé** (vérifié par empreinte md5 voix par voix) ;
  (2) **10 lignes** dans `KOKORO_VOICES` (`modules/tts.py`), région
  🇩🇪 **Allemagne (NIMM Voix)**, sur le modèle des voix NIMM
  (`kokoro:fa_eva`, `fa_victoria`, `fa_bernd`, `fa_martin`, `fa_bernd_fort`,
  `fa_victoria_trio`, `fa_martin_trio`, `fa_eva_aigue`, `fa_bernd_grave`,
  `fa_martin_grave`).
  ⭐ **Décision du 20/09/2026 : elles entrent à 0 étoile** — dans la « règle des
  paliers » (`voice_casting.py`), une voix notée 0 est **écartée du casting
  automatique mais reste choisissable à la main** : elles ne peuvent donc pas
  se glisser toutes seules dans un livre français. **C'est Laurent qui les
  notera** dans « 🎧 Écouter les voix » (toutes les rubriques), et le report
  (`_appliquer_annotations_voix.py`) a été **appliqué le 20/09/2026 :
  35 changements**, dont **Eva, Bernd, Martin, Greta et Wolfgang passés à
  ⭐⭐**. Ces voix restent pourtant **écartées du pool automatique** du casting,
  parce que leur rôle est annoté **« étranger »** (`_voix_reservee`,
  `voice_casting.py`) : c'est voulu, et c'est ce qui les empêche de tomber sur
  un personnage français. **Renommées le 20/09/2026** (demande de Laurent : « juste des prénoms
  allemands »), après son taggage dans « Écouter les voix ». Les **identifiants
  ne changent pas** (`fa_*`) : ses notes d'écoute (étoiles, âge, timbre, accent,
  rôle) **restent attachées**. Eva (`fa_eva`), **Viktoria** (`fa_victoria`),
  Bernd (`fa_bernd`), Martin (`fa_martin`), **Klaus** (`fa_bernd_fort`),
  **Greta** (`fa_victoria_trio`), **Otto** (`fa_martin_trio`), **Lena**
  (`fa_eva_aigue`), **Wolfgang** (`fa_bernd_grave`), **Heinrich**
  (`fa_martin_grave`). Les 10 prénoms ont été **vérifiés uniques** dans tout le
  catalogue (aucun doublon avec une voix d'un autre moteur), et la
  correspondance avec les timbres d'origine est écrite **en commentaire** dans
  `modules/tts.py` (Eva = df_eva 25 %, Lena = df_eva 50 %, Klaus = dm_bernd
  85 %, etc.).
  *Vérifié* : les 10 voix **parlent** par le vrai chemin du lecteur
  (`test_voix/_tester_voix_kokoro_importees.py` : 2,28 à 2,71 s d'audio, crête
  -4,0 à -5,7 dBFS, aucune muette), `/api/voices` en propose **110**,
  `test_pool_casting.py` (pool **inchangé**) et `test_voix_ecoutables.py` verts,
  et l'aperçu de `_appliquer_annotations_voix.py` lit bien les 10 nouvelles.
  *Outils* : `test_voix/_importer_voix_kokoro.py` (aperçu par défaut,
  `--ecrire` avec copie datée automatique) et
  `test_voix/_tester_voix_kokoro_importees.py`. Détails dans ARCHITECTURE.md.
  **Reste ouvert dans cet item** : le **thaï** (même route, quand Laurent
  voudra) et la mise à l'oreille des voix allemandes dans le lecteur.

- [ ] **Kokoro FRANÇAIS : quelqu'un a-t-il entraîné un modèle ?** — question de
  Laurent, 19/09/2026 : « vérifier si personne n'a fait du fine tuning Kokoro
  pour le Français (je rêve, mais c'est gratuit) ».
  *Première recherche, le 19/09/2026* : sur Hugging Face, `kokoro french` ne
  renvoie **rien**, et `kokoro-fr` **un seul** modèle, qui n'est pas du français
  (un anglais « espeak-free »). Donc **rien trouvé pour l'instant** — mais la
  recherche reste à reprendre plus finement : il faut éplucher les **fine-tunes
  déclarés** de `hexgrad/Kokoro-82M` (56 modèles sur sa page, plus les
  quantifications et les adaptateurs), car un modèle français peut porter un nom
  qui ne contient pas « kokoro » (comme l'allemand, signé `kikiri-tts`).
  *Pourquoi ça vaut le coup* : le français de Kokoro ne tient aujourd'hui qu'à
  **une seule voix** (`ff_siwis`) — c'est justement pour ça que l'atelier NIMM
  Voix a fabriqué ses 30 voix par mélange. Un vrai fine-tune français donnerait
  des voix natives, sans mélange.
  *À faire* : reprendre la recherche sur l'API Hugging Face par **modèle parent**
  (`base_model:finetune:hexgrad/Kokoro-82M`) et par **langue** (`fr`), puis
  écouter ce qui existe. **Rien ne sera intégré avant écoute** (règle de
  l'atelier).
  🔎 **Et pour l'entraîner soi-même : le chantier EXISTE DÉJÀ** (piste Gemini du
  19/09/2026 examinée le soir même). L'atelier **NIMM Voix** a ouvert un chantier
  « vraie voix française par entraînement » le **11/09/2026** : outil
  `voicepack_train` (`vivienhenz24/voicepack_train`, Apache-2.0) **installé et
  vérifié** (PyTorch 2.11 + CUDA 12.8, RTX 4060 reconnue, phonémisation française
  OK), corpus de **1 879 extraits d'entraînement + 99 de validation** préparé
  (le livre audio de Laurent, `outils/corpus/voix_pro/`, avec `manifest_ok.csv`).
  **Pourquoi ça s'est arrêté (trouvé le 19/09/2026 dans `logs/_train_pro.log`)** :
  lancé le 11/09 à 23h03, il a **échoué dès le step 1** sur
  `AssertionError: (758, 512)` — **Kokoro a une fenêtre de 512 phonèmes**, et un
  extrait du corpus en fait **758** : le programme refuse et s'arrête. C'est
  exactement le « **corpus à re-découper plus court** » déjà noté dans le
  `LISEZ-MOI_des_dossiers.md` de l'atelier.
  ✅ **La VRAM n'est PAS le problème** : le journal mesure **4,25 Go au pic** sur
  les 8 Go de la 4060.
  *Sur la piste de Gemini, le tri honnête* : **juste** sur « Kokoro est petit, la
  4060 suffit, 3-5 Go de VRAM » (mesuré : 4,25 Go) ; **faux** sur « 15-30 min
  d'audio suffisent » — l'essai de 7,5 min du 11/09 a donné une voix **quasi
  identique au départ**, et le trainer exige des extraits couvrant **les 510
  longueurs de phrase** (référence : 13 100 extraits, LJSpeech) ; **inutile** sur
  « prends les scripts de `kikiri-tts` » (l'outil est déjà installé ici) ; son
  « Stage 2 » correspond à l'option **`--lr-decoder > 0`** de l'outil, déjà
  repérée par l'atelier — **à garder pour plus tard**, quand l'entraînement du
  vecteur seul donnera déjà un résultat.
  *Prochaine étape, dans NIMM Voix* : (1) repérer et **redécouper les extraits
  au-delà de 510 phonèmes** (le `manifest_ok.csv` et `filtrer_manifest.py` sont
  là pour ça) ; (2) relancer `_train_pro2.cmd` ; (3) **écouter**. Rien ici ne
  demande de matériel nouveau.
  ⏱️ *Combien de temps ? — mesuré, pas deviné (19/09/2026)*. Question de Laurent :
  « quelques heures ? ». Le premier essai (VoxPopuli, **57 extraits**, 10 époques)
  a tourné de **15h45 à 16h16**, avec un checkpoint par époque : 15:45, 15:47,
  15:50, 15:51, 15:53, 15:56, 16:00, 16:06, 16:11, 16:16 → **570 étapes en
  ~31 min**, soit **≈ 3,3 s par étape** (et les époques **s'allongent** : 2 min
  puis 5 min 20 — les extraits longs coûtent cher).
  `_train_pro2.cmd` ne demande que **3 époques** sur **1 879 extraits** =
  **5 637 étapes** → **≈ 5 h** au rythme de VoxPopuli, **davantage** (8 à 12 h)
  car le livre audio a des extraits plus longs que VoxPopuli.
  → **Donc : une NUIT**, pas « quelques heures ». Bonne nouvelle :
  `--save-every-epoch` écrit `voice_pack_epoch001.pt`, `002`… → **on peut écouter
  et convertir après CHAQUE époque** sans attendre la fin.
  *Méthode de l'atelier, à appliquer* : ne pas se fier à cette extrapolation —
  **relancer et laisser tourner 20-30 min**, puis lire la croissance de
  `training/voix_pro/history.jsonl` (une ligne par étape) : c'est le **rythme
  réel** sur CE corpus.
  ⚠️ *Rappel de licence* : le corpus vient de **`Reference Pro/Stephen King -
  22_11_63`** (audiobook **acheté**) → **usage privé** : la voix obtenue ne se
  partage jamais, elle vit dans une banque séparée (`voix_privees/`) et sa fiche
  porte la mention « usage privé — ne pas diffuser ».
  ⏸️ *Mettre en pause et reprendre plus tard : OUI, c'est possible* (vérifié le
  19/09/2026 dans `kokoro/pipeline.py`, ligne 153 : `if voice.endswith('.pt')` —
  la voix de départ peut être un **FICHIER**). Il n'existe **pas** d'option
  `--resume`, mais on relance un entraînement en pointant `--voice-init` sur le
  dernier checkpoint :
  `--voice-init "..\training\voix_pro\voice_pack_epoch002.pt"`.
  *Les quatre choses à savoir* :
  1. l'optimiseur Adam **repart de zéro** — la reprise n'est pas
     mathématiquement identique à un entraînement continu, mais **ça
     fonctionne** : le pack garde ses acquis et continue de s'affiner ;
  2. il n'y a **pas de scheduler** de taux d'apprentissage (le `--lr` reste le
     même) : rien à recaler, tant mieux pour la reprise ;
  3. couper fait perdre l'**époque en cours** — les époques **terminées** sont
     sauvées (`voice_pack_epochNNN.pt`) ;
  4. `--save-every-epoch` numérote les époques **de la session** : à la reprise,
     utiliser un **autre `--out-dir`** (`training\voix_pro_2`) pour ne pas
     écraser les fichiers de la veille. Et `apres_train_pro.py` attend
     `voice_pack_trained.pt` (le **FINAL**) : pour écouter une session
     partielle, copier le checkpoint voulu sous ce nom.
  *Où ça se conduit* : dans **l'atelier NIMM Voix** (VS Code ouvert sur
  `G:\NIMM Voix`), là où sont le `.venv`, les scripts et les corpus — Cline y
  travaille avec les règles de CET atelier.

- [ ] **🎭 DONNER UNE « INTENTION » À UNE RÉPLIQUE (étonné, excité, inquiet…) — RÉPONSE TECHNIQUE DU 21/11/2026 : PAS AVEC LE MODÈLE ACTUEL.** Question de Laurent : « *Avec le moteur actuel, est-ce qu'on peut donner une "intention" aux voix ? Sur une phrase, est-ce qu'on peut demander au moteur de donner une intonation du genre "étonné ; excité ; inquiet" ?* »
  **LA RÉPONSE, PREUVES À L'APPUI** : le moteur **accepte** un champ d'instruction (`instruct`) — le binding Python installé l'expose (`QwenTTS.stream(..., instruct=...)`, `speaker=...`, vérifié le 21/11/2026) — mais **la variante chargée est `base`**, et `qwen.dll` répond mot pour mot : **« `--instruct` is not supported for base models »** et **« voice_design models require `--instruct` »** (chaînes lues dans la DLL du venv, le 21/11/2026 ; même constat que le 16/10/2026 pour la prononciation). Ce n'est donc **pas notre code** : c'est le **type de modèle**.
  **LES TROIS VARIANTES DE QWEN3-TTS** (vérifié sur le dépôt `ServeurpersoCom/qwentts.cpp` et les fiches Hugging Face) : **`base`** = synthèse + **clonage zero-shot** (ce qu'on a) ; **`customvoice`** = **9 timbres nommés** + contrôle de style en langage naturel (doc Qwen) ; **`voice_design`** = voix **créée par description** (`--instruct "male, young adult, moderate pitch"`), **1.7B seulement**. Conséquence à retenir : les deux variantes qui savent obéir à une instruction **ne prennent pas nos extraits de voix** — elles **sacrifient le clonage** (les 157 voix de la garde-robe, les clones de NIMM Voix).
  **CE QU'ON PEUT DÉJÀ FAIRE, SANS CHANGER DE MOTEUR** : (1) **la ponctuation**, notre levier n°1 **déjà mesuré** le 23/10/2026 — virgule = la voix reste en l'air (**+8,6 demi-tons**), point = elle tombe (**−6,0**), et le livre donné tel quel est le réglage retenu ; (2) le **contexte glissant** (3 mots) donne l'élan, pas l'émotion ; (3) la **température / graine** change le coloris général, pas l'intention d'une phrase ; (4) une **référence de voix « jouée »** (le mode ICL transmet une partie du style de l'extrait) — piste **non mesurée**, et coûteuse si elle demande un extrait par voix ET par intention.
  **LES PISTES CLASSÉES (gain / effort / risque)** : (a) **banc d'écoute de la ponctuation** comme porteur d'intention — coût **nul**, à faire d'abord ; (b) **Fish Audio S2** (déjà étudié le 19/09, section « Fish Audio » plus bas) — **marqueurs d'émotion dans le texte** (`(angry)`, `[whispers]`, `[laugh]`), clonage **10-30 s**, français, **la seule piste qui combine intention ET clonage** ; licence **non commerciale** (usage perso OK) et modèle **4B** (lourd) ; (c) **Qwen3-TTS customvoice / voice_design** — instruction réelle, mais **on perd les voix clonées** et `voice_design` est en 1.7B (même contrainte que Kyutai : un seul moteur lourd à la fois) ; (d) **ElevenLabs** (en ligne, payant, texte envoyé sur Internet — contraire à l'esprit local du projet).
  **CE QUE ÇA CHANGERAIT DANS NIMM ePub SI ON Y VAIT** : une donnée de plus **par réplique** (l'intention), que le casting IA pourrait **annoter en même temps que le locuteur** (ou une règle locale + une liste fermée), **corrigeable à l'écran** comme les voix ; l'intention doit entrer dans la **clé du cache** (sinon la phrase déjà lue ressort sans elle) ; et un **banc d'écoute** avant toute adoption, comme d'habitude. ⚠️ **Décision stratégique à prendre AVANT d'investir** : si l'intention compte, il ne faut pas produire 50 nouvelles voix Qwen avant d'avoir tranché le moteur — les extraits sont liés au clonage.
  📌 **DÉCISION DE LAURENT (21/11/2026, fin de session) : on PATIENTE.** Ses mots : « *dans quelques temps, des moteurs plus efficaces, et moins "lourds" vont faire leurs apparitions. Tout avance très vite, donc on va patienter, et surtout voir ce qu'il se fait.* » Rien n'est décidé côté moteur, et **rien ne doit être lancé côté production de voix** sur ce sujet. L'idée du **banc d'écoute de ponctuation** reste sur la table pour une prochaine session (coût nul, aucun téléchargement) — il servira de repère le jour où un moteur plus léger pointera son nez.

- [ ] **Fish Audio (S2 / S1-mini) : le clonage avec ÉMOTIONS et plusieurs voix —
  à évaluer** (question de Laurent, 19/09/2026 : « jette un œil sur Fish Audio,
  c'est un truc chinois qui clone des voix à la volée ; je ne sais pas si c'est
  embarqué dans un service web, ou s'ils ont partagé le logiciel à part du
  site »). **Réponse vérifiée le 19/09/2026 : les DEUX.** Il y a le service web
  (`fish.audio`, avec playground et API payante) **et** le logiciel complet,
  librement téléchargeable : dépôt GitHub `fishaudio/fish-speech` (« SOTA Open
  Source TTS », 32,7 k étoiles), documentation `speech.fish.audio`, poids sur
  Hugging Face, avec WebUI, ligne de commande, serveur d'inférence et Docker.
  *Ce qui le rend intéressant pour nous* (c'est exactement ce qui manque aux
  moteurs actuels) :
  - **clonage à partir de 10 à 30 s** d'audio (XTTS et Pocket TTS demandent
    davantage, ou tronquent à 30 s) ;
  - **marqueurs d'émotion dans le texte** : `(angry)`, `(whispering)`,
    `(laughing)`, `(sighing)`… et en langage naturel pour S2 (`[laugh]`,
    `[whispers]`, `[super happy]`) — de quoi donner un vrai JEU à un personnage ;
  - **plusieurs locuteurs dans un seul audio de référence**, avec les jetons
    `<|speaker:i|>` : une seule génération peut contenir plusieurs voix ;
  - **génération multi-tours** (le contexte précédent améliore la suite).
  *Pistes de « voix de qualité » demandées par Laurent : c'est la plus sérieuse
  rencontrée jusqu'ici.*
  *Modèles* : **S2-Pro (4B)** sur Hugging Face (le plus récent, le meilleur) ;
  **S1-mini (0.5B)** — version distillée **légère** — et **S1 (4B)**, qui lui est
  **propriétaire** (non téléchargeable : ne pas confondre).
  *Langues* : le **français est supporté** (13 langues pour S1, ~50 pour S2).
  *Licences — ATTENTION, c'est le point sensible* : le code **et** les poids sont
  passés à la **« Fish Audio Research License »** (révisée le 07/03/2026), qui
  autorise **gratuitement la recherche et le NON-COMMERCIAL** — la licence
  définit explicitement le « Non-Commercial Purpose » comme l'**usage personnel
  (hobbyist)** ou l'évaluation, donc le nôtre est **couvert** ; S1-mini est sous
  **CC-BY-NC-SA-4.0**. En revanche : **tout usage commercial exige une licence
  séparée** (business@fish.audio), il faut **garder la notice d'attribution** et
  afficher « Built with Fish Audio » si on distribue. À retenir pour les items
  « PARTAGE » et « Diffusion » : **aucun usage commercial** avec ces voix.
  S1-mini est de plus **« gated »** (compte Hugging Face + acceptation des
  conditions obligatoires).
  *Contrainte matérielle — MESURÉE le 19/09/2026, et c'est le point qui
  bloque* : la documentation d'installation (`speech.fish.audio/install`) exige
  **24 Go de VRAM** pour l'inférence, et un système **Linux ou WSL** (« System:
  Linux, WSL » ; le `torch.compile` n'est même **pas supporté sous Windows
  natif**). Or la machine de Laurent a une **RTX 4060 (8 Go de VRAM)** et 32 Go
  de RAM : **trois fois moins de mémoire graphique que nécessaire**. Les
  performances annoncées (RTF 0,195 ; ~100 ms avant le premier son) sont mesurées
  sur une **NVIDIA H200**, ce qui n'a rien à voir.
  → **S2-Pro est hors de portée en l'état** sur cette machine. Le dépôt prévoit
  heureusement un mode **CPU-only** (`BACKEND=cpu`), lent mais utilisable pour
  fabriquer quelques voix, et **S1-mini (0,5B)** — plus léger — mérite un essai
  (l'outillage actuel du dépôt ne vise plus que S2 : il faudrait une version
  antérieure du dépôt pour S1-mini).
  *Ordre conseillé, dans l'esprit de l'atelier (« on essaie sur un petit cas
  avant d'investir du temps »)* : (1) juger d'abord la **qualité du français et
  du clonage** avec le **playground web** (`fish.audio`, gratuit) sur nos propres
  extraits — 10 minutes suffisent ; (2) **seulement si** c'est nettement mieux
  que Pocket TTS / NeuTTS / XTTS, monter l'installation locale (WSL2 + GPU, ou
  S1-mini, ou CPU) ; (3) **rien n'est intégré ici avant d'avoir écouté**.
  ⚠️ Ne pas oublier la cohabitation GPU : Kyutai et XTTS ne peuvent déjà pas
  tourner en même temps sur cette machine (voir l'item correspondant).
  *Où* : l'essai se fait dans **NIMM Voix**, avec la règle de l'atelier :
  **licence notée d'abord**, puis écoute et mesure sur du français.


  remontée de Laurent (18/09/2026), après un essai dans l'atelier **NIMM Voix** :
  « j'ai écouté un extrait de POCKET TTS, qui est très prometteur. Apparemment on
  peut "fabriquer" des voix pour ce moteur aussi, et il me semble qu'il est très
  léger. »
  L'atelier le connaît déjà de nom — `test_voix/MEMO_pour_NIMM_Voix.md` a été
  écrit « à réutiliser sur Pocket TTS », et le mémo Kyutai parle de « la méthode,
  à rejouer sur Pocket TTS » : ce serait donc un candidat sérieux pour le
  **cinquième moteur**, **léger** (donc sans bataille pour la carte graphique,
  contrairement à Kyutai et XTTS qui ne peuvent pas cohabiter) et capable
  d'accueillir **nos propres voix**.
  *À faire, dans cet ordre* : (1) l'essai dans **NIMM Voix** — qualité sur du
  français, débit, poids, licence, stabilité ; (2) seulement ensuite, la question
  de l'intégration ici (branchement dans `modules/tts.py` sur le modèle des autres
  services, catalogue de voix, critères d'écoute).
  *Règle de l'atelier* : **ne rien intégrer avant d'avoir écouté et mesuré**.
  **POINT DE DÉPART — ce qui est DÉJÀ ÉTABLI au 20/09/2026** (rassemblé ici pour
  ne pas le refouiller ; tout vient de mesures d'atelier ou de vérifications
  faites ce jour-là) :
  - **moteur installé et opérationnel dans NIMM Voix** :
    `G:\NIMM Voix\outils\pocket_tts\.venv`, **Python 3.14** (`C:\Python314`,
    `torch 2.14.0+cpu`) ;
  - **il tourne sur le PROCESSEUR, pas sur la carte graphique** → il **cohabite**
    avec Edge, Kokoro et Piper… **et avec Kyutai**, le seul à occuper la carte
    (3,8 à 5,6 Go). C'est le premier moteur « lourd » dans ce cas ;
  - **Python 3.14 = la version du lecteur** : contrairement à Kyutai, XTTS et
    NeuTTS (Python 3.12 obligatoire), il n'est pas forcé de vivre à part pour
    cette raison (le README officiel annonce 3.10 → 3.14) ;
  - modèle **français `french_24l`** (641 Mo, dépôt **gated**), poids
    **CC BY 4.0**, code **MIT** ;
  - **recette validée à l'écoute** le 17/09 (verdict « C'est propre ») :
    nettoyage du texte + `--max-tokens 200` + réglages par défaut ;
  - **il CLONE** : un extrait de 3 à 15 s suffit (le moteur tronque à 30 s), et
    la voix **devient plus grave si l'extrait s'allonge** (**133 Hz à 2 s →
    116 Hz à 6,5 s**, mesuré et entendu) ;
  - **débit ≈ 1× le temps réel** en français (variante non distillée, « aperçu »
    chez Kyutai) : **1 h d'audio ≈ 1 h de calcul** → il faudra **pré-générer**,
    le **cache audio** du lecteur prenant le relais ensuite ;
  - **aucun réglage de vitesse dans le moteur** → même remède que Kyutai :
    post-traitement `atempo` du lecteur. **Testé le 20/09/2026 sur Kyutai** (même
    mécanisme) : à **−30 %** le timbre tient (Laurent n'entend qu'un « à peine
    plus grave »), et **−30 % tombe presque juste** pour ramener les ~22 car/s
    de Pocket TTS vers les ~15 car/s d'une lecture naturelle ;
  - **défauts connus, à traiter au montage** : pauses entre segments de **0,8 à
    1,6 s** (l'atelier les ramène à 0,40 s), **niveau irrégulier** (jusqu'à
    ~5 dB *à l'intérieur* d'une phrase — le `modules/audio_gain.py` du lecteur
    est fait pour ça), phrases **de plus de ~350 caractères sautées** ;
  - **vocabulaire limité** : apostrophe courbe (`’`) et tiret cadratin (`—`)
    **absents** → à nettoyer ; attention, il connaît `...` mais **pas** `…`
    (l'inverse du mémo XTTS/NeuTTS) ;
  - **extraits disponibles pour cloner** : `Extraits de voix\Découpage OK`
    (22 MP3 + la banque CML-TTS) ;
  - ⚠️ **une voix Pocket TTS ne se transvase PAS dans Kyutai 1.6B** (autre
    moteur, autres empreintes) : les deux mondes restent séparés.
  *Les trois décisions à prendre AVANT de coder* : (1) **où vit le moteur** —
    dossier `pocket_tts_service/` avec service HTTP local (modèle
    `kyutai_service`, port libre) **ou** intégration plus directe, puisqu'il
    accepte Python 3.14 ; (2) **quelles voix** au catalogue : les extraits de
    Laurent, la banque CML-TTS, et les futures **voix génériques** des petits
    rôles (une voix homme, une voix femme — pas encore choisies) ;
    (3) **allumage** : avec `START.bat` ou **à la demande** (il ne prend pas la
    carte, mais il prend le **processeur** — 6 cœurs, partagés avec Kokoro et
    Piper — et il est lent).
  **ÉTAPE 1 FAITE le 20/09/2026 — installation et MESURES.** Le moteur est
  installé **chez NIMM ePub** : `pocket_tts_service\.venv` (**torch 2.14.0+cpu**,
  `pocket-tts` **3.1.0**, les mêmes versions que l'atelier), dans un
  **environnement à part** (le lecteur reste sans PyTorch) ; les **18 voix** sont
  copiées dans `pocket_tts_service\voix\` (14,4 Mo). Le modèle français
  (641 Mo) était **déjà en cache** : rien à télécharger.
  *Mesures* (`_mesurer_debit.py`, voix **Femme001**, phrases de Monte-Cristo,
  `max_tokens 200`) : chargement du modèle **1,7 s** ; encodage d'une voix
  **3,8 s** ; 125 caractères → **8,9 s d'audio en 7,2 s** (ratio **0,81**) ;
  295 caractères → **14,5 s en 12,0 s** (ratio **0,83**) ; « Non. » → **0,99**.
  **Ratio moyen 0,82** = **1 h d'audio ≈ 49 min de calcul** : le moteur est
  **plus rapide que le temps réel** (×1,2), mieux que le « ~1× » annoncé par
  l'atelier. **Mémoire : 2,0 Go après calcul, pic 2,3 Go** (RAM seulement, la
  carte graphique n'est pas touchée).
  *Deux constats pour la suite* : (1) **brider à 4 cœurs ne coûte RIEN**
  (même 0,82) → on peut laisser 2 cœurs au lecteur, à Kokoro et à Piper ;
  (2) les **phrases courtes** ont un ratio proche de 1 (coût fixe par appel) →
  ne pas hacher le texte en minuscules morceaux.
  *Fichiers créés* : `pocket_tts_service\` — `INSTALLER_POCKET_TTS.bat`,
  `_mesurer_debit.py`, `ECOUTER_LA_MESURE.bat`, `LIRE_MOI.md`, `voix\` (18 WAV),
  `sortie_mesure\` (3 WAV + `rapport_mesure.txt`). **Rien d'existant n'a été
  touché** : aucun fichier du lecteur modifié.
  *Pièges payés au passage, à garder* : `cmd /c <script.bat>` échoue sous
  PowerShell (**lancer le .bat directement** avec `Start-Process`) ; `scipy`
  écrit des WAV **float32** que le module `wave` refuse (**écrire en int16**) ;
  sans `argtypes`/`restype` explicites, `GetProcessMemoryInfo` renvoie
  **toujours 0** (handle tronqué à 32 bits — c'est ce qui affichait « 0 Mo ») ;
  et `python.exe` **bufferise** sa sortie quand elle va dans un fichier
  (`line_buffering=True` dans les scripts de service).
  *Reste à faire* : l'**écoute de Laurent** (`ECOUTER_LA_MESURE.bat`), puis
  l'**étape 2** — le service sur le port **8085**, lancé **sans fenêtre**.
  **DÉCISIONS DU 20/09/2026 (soir) — prénoms, critères, prégénération.**
  *Écoute de Laurent : validée*, avec une réserve de timbre décrite par lui :
  « les voix un peu basse fréquence, comme si on limitait un peu la plage des
  Hertz, moins de grave surtout, et pas mal d'aigus — mais très convenable, la
  voix ne saute pas, la prosodie est bonne ». Essai approfondi prévu au travail
  le lendemain. *(Cette réserve est cohérente avec un codec audio à bas débit :
  c'est le moteur, pas l'extrait.)*
  *Les 18 voix ont DÉJÀ un passé* : ce sont les **mêmes extraits** que les voix
  **`dp_*` de XTTS** (`xtts:dp_femme001` = **Marthe**, `xtts:dp_homme002` =
  **Théodore**, `xtts:dp_homme004` = **Édouard**…), avec **prénom, genre,
  étoiles ET critères d'écoute déjà relevés** par Laurent (âge, timbre, débit,
  accent, registre). Donc : **on reprend les mêmes prénoms** pour
  `POCKET_VOICES` (il retrouvera ses voix) et **on hérite les annotations**,
  avec le même genre d'outil que
  `test_voix/_heriter_annotations_xtts_vers_neutts.py`.
  ⚠️ **Doublons de prénom assumés** : les mêmes extraits portent déjà les mêmes
  prénoms en Kyutai, XTTS et NeuTTS — c'est voulu, et **aucun test ne
  l'interdit** (`test_pool_casting.py` ne contrôle pas les doublons de prénoms).
  *Reste à nommer* : **JEAN_EDGAR** (validé le 18/09, avant le lot). « Jean » et
  « Edgar » sont **libres** parmi les **169 prénoms** déjà utilisés, mais
  « Jean » côtoie « Jeanne » (déjà pris) — à trancher avec Laurent.
  *Icône* : **🎒 Pocket TTS** (choix de Laurent), à ajouter dans
  `FAMILLES_VOIX` (`frontend/app.js`) **et** dans les tests qui la vérifient
  (`test_voix/test_ids_ecran.py`, `test_voix/test_libelle_voix.js`).
  *Prégénération — DÉCISION DIFFÉRÉE (choix de Laurent).* Il teste beaucoup et
  change souvent de voix : **on ne précharge rien pour le moment**. Quand les
  voix seront calées et qu'il écoutera ses livres tranquillement, **précharger
  le plus possible** redeviendra la meilleure option (mesure : 49 min de calcul
  pour 1 h d'audio). À rouvrir dans une session dédiée.
  **ÉTAPE 2 FAITE le 20/09/2026 — LE SERVICE.**
  `pocket_tts_service\servir_pocket_tts.py` (**port 8085**), écrit sur le même
  patron que `servir_kyutai.py` et avec le **même contrat** que les autres
  moteurs (`GET /sante`, `GET /voix`, `POST /tts` en JSON → WAV,
  `POST /recharger`) : le lecteur ne verra pas la différence. Deux
  particularités : **une seule génération à la fois** (le modèle n'est pas
  thread-safe) et **4 cœurs** par défaut (`NIMM_POCKET_TTS_COEURS`), les 2
  autres restant au lecteur, à Kokoro et à Piper. Le texte est **re-nettoyé
  côté service** (apostrophe courbe, tiret cadratin, `…` → `...`) en plus du
  nettoyage du lecteur.
  *Éprouvé* : modèle chargé en **1,6 s**, **18 voix** annoncées, phrases
  générées par HTTP aux ratios attendus (**0,85** et **0,86**) ;
  `tester_service.py` écrit un lot d'écoute (`pocket_tts_service\sortie_ecoute\`)
  avec son `index_ecoute.txt`.
  *À savoir* : la **première phrase d'une voix paie son encodage** (**3,8 s**)
  — le « Non. » a coûté 4,4 s de calcul pour 0,7 s d'audio ; c'est normal, une
  seule fois par voix et par démarrage.
  *Fichiers* : `servir_pocket_tts.py`, `DEMARRER_POCKET_TTS.bat` (allumage à la
  main, pour voir ce que dit le moteur), `tester_service.py`, `LIRE_MOI.md`.
  *Reste* : le lancement **sans fenêtre par `START.bat`**, le **voyant** dans le
  lecteur, puis le **catalogue** (prénoms hérités, icône 🎒) et le
  **branchement** — étapes 3 et 4.
  **ÉTAPES 3 ET 4 FAITES le 21/09/2026 — CATALOGUE ET BRANCHEMENT.** Laurent :
  « si tu es partant pour continuer les étapes 3 et 4, et j'écouterais dans NIMM
  ePub directement ce que ça donne ? »
  *D'abord le « tic » signalé par Laurent* (« j'ai juste le premier audio “non”
  qui ne fait quasi aucun son, juste un tic de quelques millisecondes »).
  Mesure : sur **5 prises** du même texte court, la crête vaut **0,8 / 0,7 /
  45,5 / 18,0 / 4,5 %** — le moteur n'a **aucune graine**, il sort donc un
  quasi-silence **environ une fois sur deux** sur 1 ou 2 mots. Remède mesuré :
  le service **régénère** tant que la crête reste sous **5 %** (4 essais au
  plus, on garde le meilleur). Après correction : **42,8 / 8,2 / 40,1 / 19,2 /
  35,8 %**. Coût nul sur les phrases normales (toujours au-dessus de 60 %).
  *(À savoir : la durée minimale d'un WAV est **0,72 s** — deux textes courts
  donnent des fichiers de même taille mais de contenus différents. C'est le
  moteur, pas le cache.)*
  *Le catalogue* : `POCKET_VOICES` = **18 voix**, prénoms **repris des voix
  jumelles** (Marthe, Solange, Yvette, Henriette, Georgette, Thérèse, Colette,
  Juliette, Madeleine, Marius, Théodore, Édouard, Victor, Robert, Paul, Jules,
  Arthur) + **Edgar** (option A retenue par Laurent pour `JEAN_EDGAR`).
  *Les critères d'écoute* : **hérités** des 17 jumelles NeuTTS par le nouvel
  outil `test_voix/_heriter_annotations_neutts_vers_pocket.py` (copie datée de
  `data/annotations_voix.json` faite — 350 voix au total) : **Laurent n'a rien à
  ré-annoter**. Restent à son oreille : **Edgar** (aucune jumelle) et l'**accent**
  des 18 voix (Pocket TTS garde la diction de l'extrait, jamais mesurée ici).
  *Le branchement* : branche `pocket:` dans `POST /api/tts`, client
  `synthesize_pocket()`, exposition dans `/api/voices` (seulement si le service
  est **prêt**) et dans `/api/voix_catalogue`, icône **🎒** dans `FAMILLES_VOIX`
  (`app.js`) et dans le filtre de la page (`index.html`).
  *La cohabitation* : Pocket TTS porte le drapeau **`cohabite: True`** dans
  `MOTEURS_VOIX` — la bascule de moteur du lecteur ne l'éteint **jamais** (c'est
  le seul moteur qui n'occupe pas la carte graphique) — et `START.bat` le lance
  **sans fenêtre** en même temps que Kyutai (demande de Laurent du 21/09/2026).
  Comme il tourne caché, il **s'éteint tout seul** après **30 min sans une
  seule phrase** (`NIMM_POCKET_TTS_INACTIF`), pour ne pas garder 2,3 Go pour
  rien : c'est le garde-fou ajouté le jour même.
  *Fichiers touchés* : `modules/tts.py` (`POCKET_VOICES`, `synthesize_pocket`,
  `_demander_au_moteur_pocket`, `PocketIndisponible`), `main.py` (branche
  `/api/tts`, `MOTEURS_VOIX`, `basculer_moteur_voix`, `/api/voices`,
  `/api/voix_catalogue`), `frontend/app.js` (`FAMILLES_VOIX`),
  `frontend/index.html` (filtre + `?v=20260921-1`),
  `pocket_tts_service/servir_pocket_tts.py` (garde-fou anti-tic,
  auto-extinction), `START.bat` (lancement sans fenêtre),
  `test_voix/_heriter_annotations_neutts_vers_pocket.py` (**nouveau**),
  `test_voix/LIRE_MOI.md`, `ARCHITECTURE.md`.
  *Vérifications* : **19 tests JavaScript** (0 échec), `test_bascule_moteur.py`,
  `test_import_main.py`, `test_pool_casting.py`, `test_lire_moi.py`,
  `test_ids_ecran.py`, `test_pas_de_secrets.py`, `test_js_syntax.py` : OK.
  Bout en bout **à travers le lecteur** (le vrai chemin : nettoyage, vitesse,
  hauteur, normalisation, cache) : **163 voix** proposées dont **18 Pocket
  TTS**, et 3 phrases synthétisées avec `pocket:Femme001` — crêtes **37,7 /
  46,1 / 69,2 %**.
  *Sauvegarde* : `data/annotations_voix.json` (copie datée par l'outil
  d'héritage). Les fichiers du lecteur sont dans Git, les modifications sont
  décrites ci-dessus.
  **Ce que Laurent doit écouter** : dans NIMM ePub, choisir une voix
  **🎒 Pocket TTS** (par ex. **Marthe**) et lire un chapitre. À juger : la voix,
  la prosodie, et surtout le **débit** (20 à 25 caractères/seconde contre ~15
  pour une lecture naturelle) — le curseur de vitesse du casting, ou le menu du
  narrateur, peuvent compenser.
  *Reste* : le **voyant** détaillé du moteur dans la fenêtre du lecteur (l'état
  est déjà exposé par `/api/moteurs`), **Edgar** (étoiles + critères),
  l'**accent** des 18 voix, et la **prégénération** (différée à la demande de
  Laurent).

- [ ] **XTTS : l'INÉGALITÉ du moteur — constat de Laurent, 16/09/2026**
  Après une écoute longue de Monte-Cristo : « les voix XTTS sont très inégales,
  même pour une même voix : 3 phrases excellentes, puis il hachure, bafouille,
  traîne, monte dans les aigus, ou la prosodie part en vrille. Avec Kokoro, la
  même phrase 50 fois de suite serait lue de la même façon — Kokoro tient mieux
  la route sur le long terme, même si la qualité brute est discutable. »
  *Cause, mesurée* : XTTS **échantillonne** (`temperature` 0,75 par défaut) :
  chaque synthèse est un **nouveau tirage**. Kokoro est **déterministe** par
  construction. Ce n'est pas une question de qualité, mais de **nature**.
  Preuves du même jour : `Non.` a donné 0,53 / 0,79 / 1,03 / 1,11 s selon le
  tirage ; sur 20 tirages de deux phrases, la prosodie jugée « vivante » a varié
  de 2/6 à 8/10 ; et 5 segments de parole sur une phrase de 18 caractères (le
  « hachurage » entendu).
  *Levier jamais testé : la TEMPÉRATURE de génération.* Le service expose
  désormais des **réglages optionnels** (`temperature`, `top_k`, `top_p`,
  `repetition_penalty`, `length_penalty`) via `{"reglages": {...}}` dans POST
  `/tts` — **sans réglage, le comportement ne change pas**. Banc de mesure :
  `test_voix/_banc_stabilite_xtts.py` (même phrase 5 fois × 3 réglages :
  défaut / 0,60 / 0,45), qui compare l'**écart de durée** et le nombre de
  segments. Lanceur double-clic : `test_voix/LANCER_TEST_STABILITE.bat`.
  **Verdict de Laurent après écoute (16/09/2026) : « c'est presque pire. »**
  La série `tres_sage` (0,45) est la **plus mauvaise** : « il accélère, il
  ralentit, les intonations sont étranges ». Et surtout : **à l'oreille, on ne
  peut pas dire quel extrait a la température la plus haute ou la plus basse** —
  le réglage n'apporte donc **rien de lisible**. *Conclusion : baisser la
  température ne stabilise PAS XTTS ; la variabilité est structurelle, pas un
  simple réglage.* Le moteur **reste en place** (avec ses 79 voix) mais ce n'est
  pas la solution à long terme : il faudra expérimenter autre chose (voir les
  pistes ci-dessous et l'item « État de l'art TTS français »).
  *Note de fond (question de Laurent, 16/09/2026)* : « les voix Edge, c'est
  comme Kokoro ? La même phrase sera toujours lue de la même façon ? » **Oui** —
  et c'est la distinction qui explique tout : les moteurs **classiques**
  (Edge, Kokoro, Piper, MMS, MeloTTS — réseaux non autorégressifs) sont
  **déterministes** : un texte → un audio ; les moteurs **génératifs** (XTTS,
  Gemini TTS, NeuTTS — modèles autorégressifs type LLM audio) **échantillonnent**
  → chaque tirage diffère. Or **le clonage zero-shot vient de la famille
  générative** : c'est pourquoi « clonage » et « stabilité » sont aujourd'hui en
  **tension**. La sortie de cette tension passe par le **fine-tuning** d'un
  moteur déterministe (Piper, par exemple) sur une voix donnée.
  🔎 **À ROUVRIR — 27/09/2026 au soir.** Après avoir écarté Pocket (« j'arrête
  avec Pocket, on verra demain »), Laurent regarde vers XTTS : « *il reste XTTS,
  je crois que je l'ai pas optimisé celui-là, et c'est le seul qui reste qui
  clone et qui est assez rapide* ». **Ce que le projet sait déjà, et qu'il ne faut
  pas repayer** : (1) la variabilité d'XTTS est **mesurée et structurelle**
  (échantillonnage, 16/09) ; (2) **baisser la température a déjà été essayé à
  l'oreille** (0,60 puis 0,45) — verdict : « *c'est presque pire* », et rien de
  lisible à l'écoute ; (3) ses **79 voix** ont été **retirées du pool automatique
  du casting le 17/09** (le moteur n'est jamais allumé par `START.bat` : une voix
  attribuée chez lui **ne lit rien**, 503) ; (4) il ne **cohabite pas** avec
  Kyutai (3,8 Go chacun sur 8) ; (5) son service expose déjà des **réglages
  optionnels** jamais utilisés par le lecteur (`temperature`, `top_k`, `top_p`,
  `repetition_penalty`, `length_penalty`).
  **Ce qui est NEUF depuis le 27/09, et n'a jamais été essayé sur XTTS** : ce
  n'est pas *le tirage* qu'il faut régler, c'est **le jugement de la prise**.
  Toute la soirée Pocket s'est jouée sur un garde-fou qui ne mesurait pas ce qui
  compte (le **pic** au lieu de la **parole**) ; le même raisonnement s'applique
  ici : tirer la phrase plusieurs fois, **garder la meilleure** (durée cohérente
  avec le texte, pas de hachurage, niveau normal) et **la mettre en cache** — dès
  lors, c'est la bonne prise qui est resservie à chaque relecture, et la
  variabilité ne s'entend plus que sur les phrases jamais lues. C'est la seule
  piste XTTS **qui n'a pas encore été payée**, et elle se mesure **à froid**, sur
  des WAV (aucun moteur à allumer, aucun appel facturé).
  *Question de Laurent, en attente* : « est-ce que je l'ai optimisé, celui-là ? »
  — la réponse est **à mesurer** (débit réel, bords, réglages réellement utilisés
  par le lecteur), pas à supposer.

- [ ] **Pistes de sortie : des voix personnalisées QUI NE VARIENT PAS**
  (ouvert le 16/09/2026, après le verdict XTTS). Trois pistes, dans l'ordre de
  simplicité ;
  **(1) Entraîner une voix sur un moteur DÉTERMINISTE.** Kokoro est un modèle
  de type StyleTTS2 : le fine-tuning existe mais **sans recette publique
  simple** (plusieurs heures d'audio propre + GPU + risque d'abîmer le modèle).
  **Piper** est la piste réaliste : entraînement **documenté**, résultat
  **déterministe** et qui tourne **sur processeur**. C'est la seule voie connue
  pour « ma voix, stable, hors ligne ».
  **(2) Services Google — tarifs relevés le 16/09/2026**
  (`cloud.google.com/text-to-speech/pricing` et la doc Gemini TTS) :
  - **Gemini TTS** (modèles `gemini-2.5-flash-tts`, `-pro-tts`, `3.1-flash-tts`) :
  voix **prédéfinies** (une trentaine, multi-locuteurs possible pour un
  dialogue), mais **le style, l'accent, le rythme et le ton se pilotent en
  langage naturel** — c'est exactement la piste « prosodie adaptée au
  personnage » née le même jour. Tarif : entrée 0,50 $/M tokens texte,
  sortie **10 $/M tokens audio** (25 tokens = 1 s d'audio) → environ
  **0,015 $ la minute d'audio** (≈ 1,4 c€), soit **≈ 9 $ pour 10 heures**.
  Limites annoncées par Google : qualité qui **dérive au-delà de quelques
  minutes** (d'où un découpage), erreurs 500 aléatoires (prévoir des reprises)
  et le modèle peut **lire les instructions** si le prompt est brouillon.
  - **Cloud TTS classique** : Neural2 **16 $/M caractères**, Chirp 3: HD
  **30 $/M**, Studio **160 $/M**, WaveNet / Standard **4 $/M**, avec 1 à 4 M de
  caractères **gratuits** par mois selon la gamme.
  - **Instant Custom Voice (CLONAGE Google)** : **60 $/M caractères**, à partir
  d'un extrait de voix **avec consentement**. Le modèle de voix est **entraîné**
  → clonage **stable**, contrairement à XTTS. Ordre de grandeur : un roman de
  500 000 caractères ≈ **30 $** ; la saga Monte-Cristo entière (≈ 2,5 M
  caractères) ≈ **150 $**.
  **(3) Autres moteurs gratuits** : **NeuTTS-Nano-French** (clonage 3-15 s,
  194 Mo, **sur processeur** — licence « gated » à accepter et dérive possible) ;
  **Kyutai TTS 1.6B** (déjà installé, 35 voix françaises natives — stabilité à
  mesurer).
  *Fiche NeuTTS-Nano-French, relevée le 16/09/2026 sur le dépôt officiel*
  (`github.com/neuphonic/neutts` + Hugging Face `neuphonic`) — **c'est la piste
  retenue par Laurent** :
  - modèles : `neuphonic/neutts-nano-french` (+ variantes **GGUF Q8/Q4**, plus
    légères et plus rapides) ; 0,2 B de paramètres ; **tourne sur CPU en temps
    réel, sans GPU** ; aussi en anglais, espagnol et allemand ;
  - installation : **`pip install neutts`** (PyPI) — le dépôt fournit
    `examples/` et un **`TRAINING.md`** (donc fine-tuning possible plus tard) ;
  - **clonage** : il faut **deux fichiers** — un extrait **`.wav`** (mono,
    16-44 kHz, **3 à 15 s**, propre, parole continue) **et le texte exact de cet
    extrait** (contrairement à XTTS, qui n'a pas besoin du texte) ; le dépôt
    fournit un exemple français : `samples/juliette.wav` ;
  - ⭐ **POINT CAPITAL — la génération est ÉCHANTILLONNÉE mais avec une GRAINE
    (seed)** : sans seed, chaque appel tire au hasard ; **avec un seed imposé,
    mêmes entrées + même seed = audio IDENTIQUE**, sur les deux moteurs (PyTorch
    et GGUF). C'est précisément « la stabilité de Kokoro avec le clonage »
    recherchée le 16/09/2026 — **à vérifier à l'oreille** (le seed est imprimé à
    chaque appel, donc une prise qu'on aime peut être rejouée à l'identique) ;
  - chaque audio généré porte par défaut un **watermark Perth** (marque
    inaudible) — bon à savoir avant tout partage.
  *Reste à faire dans l'atelier NIMM Voix* : installer (`pip install neutts`
  dans un petit venv), télécharger le modèle français, préparer une référence
  (3-15 s + son texte), puis **mesurer la reproductibilité avec un seed fixe**
  (même phrase × 5) et écouter.
  **Suite du 16/09/2026 (annonce de Laurent, atelier NIMM Voix) : NeuTTS est
  installé.** Objectif visé par Laurent : un **moteur unique** qui reprendrait
  les voix déjà construites — les voix Kokoro (dont les 30 « France (NIMM
  Voix) » et leurs mélanges), les voix de la banque CML-TTS, et les 35 voix
  clonées XTTS — donc « unifier Kokoro + XTTS dans le même moteur ». Il parle
  d'un possible **moteur principal de NIMM ePub** « si la piste se confirme ».
  Rien n'est mesuré à ce jour, et **rien n'est ajouté ici** : ce bloc fige les
  questions à remonter à l'atelier NIMM Voix, toutes nées de ce qui a déjà
  invalidé XTTS (cf. ci-dessus).
  1. **Reproductibilité avec un seed fixe** : même phrase × 5, même seed →
     audio identique ? C'est le point qui a fait condamner XTTS ici
     (variabilité structurelle, insensible à la température). Sans cette
     réponse, l'intérêt est limité.
  2. **Babil sur les phrases courtes** : NeuTTS est **aussi autorégressif**.
     Refaire les trois phrases témoins du 16/09/2026 (« Que préférez-vous ? »,
     « Manger ? », « Non. ») et comparer au babil XTTS ; s'il apparaît, les
     deux filets de `xtts_service` (bornage par `max_new_tokens` + rognage du
     résidu après silence) devront être repris.
  3. **Vitesse sur processeur** : temps de synthèse par phrase rapporté à la
     durée audio. La lecture se fait **phrase par phrase avec cache** : un
     moteur plus lent que le temps réel reste utilisable, mais pas agréable à
     la **première** écoute d'un chapitre.
  4. **Tenue sur un long texte** : un chapitre enchaîne 20 à 40 phrases (la
     dérive du clonage instantané est le risque annoncé).
  5. **Accent** : le français de `neutts-nano-french` est-il **natif** ? C'est
     le reproche fait aux voix Kokoro qui a lancé toute cette recherche.
  6. **Référence = wav + texte exact** : les 35 extraits
     (`kyutai_service\voix_fr\cml-tts\fr\`) ont-ils leur transcription
     disponible (CML-TTS en fournit peut-être) ? Sinon, à transcrire une fois.
  7. **Réutilisation des voix Kokoro** : les 30 voix « France (NIMM Voix) »
     sont des **mélanges de styles internes** au modèle Kokoro — on ne peut
     pas en extraire un wav. Les « récupérer » dans NeuTTS suppose donc de les
     **générer puis cloner**. **CORRECTION du 16/09/2026, le test ayant eu
     lieu : l'hypothèse écrite ici est DÉMENTIE.** J'avais prévu que le clonage
     reprendrait l'**accent forcé** du modèle anglais et ne ferait donc que
     déplacer le défaut. Résultat inverse, au verdict d'écoute de Laurent sur
     les 30 voix passées dans NeuTTS
     (`sorties\test_neutts_lot30_20260916\`) : « les accents Kokoro ont
     disparu, les voix ont du caractère (murmure, accent très très léger),
     tout est lu en français très compréhensible ». *Explication retenue, à
     confirmer* : l'extrait de référence ne porterait que le **timbre** — la
     prononciation venant du modèle **français** de NeuTTS, pas de la source.
     Si c'est confirmé, le procédé s'applique à **n'importe quel extrait**,
     même synthétique. ⚠️ **Constat à l'oreille, pas mesure** : la comparaison
     chiffrée de l'index (durée + hauteur face aux voix d'origine) reste à
     regarder, et **la stabilité (point 1) n'est toujours pas tranchée**.
  *Suite du chantier dans NIMM Voix (16/09/2026, annonce de Laurent)* :
  **30 voix Kokoro sur 30** produites en `.wav` par NeuTTS ; chaîne en 3 étages
  (lot Kokoro → **79 références** préparées + transcrites par Whisper → les
  **19 voix libres de droits**) ; nouveaux outils `_preparer_references.py`
  (conversion, rognage, recadrage à 12 s sur le passage le plus parlé,
  transcription) et `tester_neutts.py --dossier-references` (clonage d'un
  dossier entier, chaque référence avec son propre texte). Restent en attente :
  les **60 voix CML-TTS** (préparées, non clonées), les **54 Kokoro
  officielles** (WAV déjà disponibles dans NIMM Voix, texte connu), et le
  **test de stabilité**. *Piste LibriVox évoquée par Laurent* : à vérifier
  l'intérêt, puisque **CML-TTS est déjà du LibriVox** (lecteurs bénévoles de
  livres du domaine public, CC BY 4.0) et que le gisement français y a déjà
  été relevé comme **quasi épuisé** — ~67 lecteurs au total, 25 déjà versés
  (voir l'item « Voix françaises supplémentaires : creuser CML-TTS »). Un
  balayage LibriVox direct apporterait donc surtout des **lecteurs absents du
  jeu**, à trier au cas par cas (audio plus bruité : c'est ce qui avait fait
  écarter le jeu `mls`).
  **Suite du 16/09/2026, fin de soirée (NIMM Voix)** : l'inventaire des
  79 références est confirmé — **35 CML-Kyutai + 25 CML-XTTS + les 19 voix
  libres de droits**. La préparation des **60 CML-TTS** est terminée
  (**523,8 s** d'audio traitée en **114 s**, transcription à **1,4 s** par
  extrait ; leurs extraits font **7 à 8 s**, donc **sans recadrage**), et leur
  clonage a été lancé **automatiquement** par le veilleur 3.
  **Décision de Laurent (16/09/2026), sur la crainte de perdre les accents des
  54 voix Kokoro officielles si elles sont clonées** : « il me reste les voix
  Kokoro, qui elles ont les accents, plus ou moins atténués. Donc je ne perds
  rien, j'ai juste un peu plus de timbre, avec ou sans accents. » Autrement
  dit : les voix Kokoro **restent en place** (moteur local, sans moteur à
  allumer) et les clones NeuTTS ne les remplacent pas — ils les **doublent**
  d'une version française. La question « que perd-on ? » est donc tranchée :
  rien, au prix d'une **liste de voix plus longue** (et des étoiles / critères
  d'écoute à renseigner pour les nouveaux timbres).
  *Si la piste se confirme, l'intégration est déjà cadrée* : licence tranchée
  le 14/09/2026 (composant **externe**, jamais embarqué — NIMM ePub reste
  GPL-3.0 pur) ; le traiter **exactement comme `xtts_service`** (dossier
  `neutts_service\`, port après 8082/8083, `/sante` + `/voix` + `/tts`,
  `INSTALLER_` / `DEMARRER_` en double-clic, gardien de fenêtre) et branche
  `neutts:` dans `/api/tts` (`main.py`).
  **MESURES DU 16/09/2026** (mémo NIMM Voix,
  `G:\NIMM Voix\MEMO_NeuTTS_pour_la_session_NIMM_ePub.md`) — dont une
  **CORRECTION d'une affirmation écrite ici même** : le « modèle de 194 Mo qui
  tourne sur processeur » laissait croire qu'il cohabiterait avec Kyutai ou
  XTTS. **C'est faux** : au pic, NeuTTS occupe **3,50 Go de mémoire vidéo** (sur
  8) — à comparer aux 3,8 Go de Kyutai et d'XTTS : **les trois ne cohabitent pas
  sur la carte**. Sur processeur, en revanche, il cohabite (aucune mémoire
  vidéo) mais il est **~6 fois plus lent**.
  - **Pas de babil** : sur 8 phrases de 4 à 117 caractères, **aucun
    débordement**, durée **proportionnelle au texte** — « Manger ? » **1,10 s**
    (XTTS : 8,49 s), « Que préférez-vous ? » **1,40 s** (XTTS : 9,11 s),
    « Non. » **1,10 s** (XTTS : un résidu de 0,26 s après silence). Les deux
    filets d'`xtts_service` sont donc **inutiles au départ** — à garder
    seulement en secours si une dérive apparaissait un jour.
  - **Vitesse** : **×0,7 le temps réel** sur la RTX 4060 (33,4 s de calcul pour
    25,0 s d'audio) ; **×3 à ×4 sur processeur**. Chargement **~10 s** à chaud.
    Piste de vitesse **non essayée** : les backbones **GGUF Q8/Q4** (195-253 Mo
    au lieu de 915 Mo), via `llama-cpp-python`.
  - **Graine** : `neutts 1.4.1` exécute `torch.manual_seed(seed)` **à chaque
    appel** de `infer` → avec un `seed` fixé dans le constructeur, la
    reproductibilité est **structurelle**. Sans `seed`, le moteur **imprime**
    celle qu'il a tirée (`Using seed N`, sur **stdout**) : une prise peut donc
    être rejouée. L'épreuve d'identité **octet à octet** (SHA-256, 5 prises,
    `seed=42`) est en cours côté NIMM Voix.
  - **Fenêtre** : 2048 tokens ≈ **30 s d'audio, référence comprise** → découper
    le texte à **200 caractères** et recadrer les références à **12 s**, sinon
    **troncature silencieuse**.
  - **Premier téléchargement : 4,2 Go** et non 2,6 — le codec tire en plus
    `facebook/w2v-bert-2.0` (2,2 Go). **Ici, tout est déjà en cache**
    (`C:\Users\Supalol\.cache\huggingface`, 5,3 Go) → installation **sans
    téléchargement**.
  - **Dépôts « gated »**, codec compris ; **`espeak-ng` inutile** (la roue
    `neutts` embarque la DLL et les dictionnaires français) ; filigrane **PerTh**
    invisible sur chaque audio.
  - **Deux pièges d'installation** : torch **≥ 2.11** imposé par `torchtune`
    (2.8 échoue : `cannot import name 'ScalingType'`) ; **`torchao==0.16.0`**
    épinglée en `--no-deps` (la 0.18 a supprimé `torchao.dtypes.nf4tensor`,
    réclamé par torchtune).
  **FAIT le 16/09/2026 (soirée) — le service existe, et il est VÉRIFIÉ.**
  `neutts_service\` est en place (port **8084**, sur le modèle d'`xtts_service`) :
  installation réussie en quelques minutes (roues PyTorch et modèles **déjà en
  cache** sur le PC), **109 voix** annoncées (60 CML-TTS + 19 voix libres +
  30 Kokoro), et **essai de bout en bout réussi sur le processeur**
  (`test_voix/test_neutts_bout_en_bout.py`, 11 contrôles) :
  - **STABILITÉ PROUVÉE, AU BIT PRÈS** : deux synthèses de la même phrase
    donnent exactement le même fichier (**empreintes SHA-256 identiques**).
    C'est la réponse à la question qui avait fait condamner XTTS ici.
  - phrases courtes : « Non. » **0,97 s**, « Manger ? » **1,10 s**,
    « Que préférez-vous ? » **1,46 s** (XTTS : 1,07 / **8,49** / **9,11**) →
    **aucun babil**, et des durées cohérentes avec les mesures de l'atelier
    (1,10 / 1,40).
  - phrase longue : 240 caractères → **12,8 s**, non tronquée.
  **BRANCHEMENT FAIT le 16/09/2026 (soirée, sur le go de Laurent)** :
  `modules/tts.py` (`NEUTTS_VOICES` **généré** par
  `test_voix/_generer_catalogue_neutts.py`, plus `synthesize_neutts`) ;
  `main.py` (branche `neutts:`, fiche moteur 8084 dans `MOTEURS_VOIX`,
  `/api/voices`, `/api/voix_catalogue`) ; `voice_casting.py` (pool : NeuTTS
  **en dernier** dans chaque palier d'étoiles, la raison est écrite dans
  `_pool_par_paliers`) ; `START.bat` (**allume NeuTTS, ne lance plus XTTS ni
  Kyutai** — les deux restent disponibles à la main) ; interface (entrée NeuTTS
  dans la fenêtre de choix du moteur et dans le filtre des familles de voix).
  *Vérifié le soir même* : **288 voix proposées au lecteur, dont 109 NeuTTS**,
  moteur vu comme allumé et prêt, et toute la batterie de tests du projet au
  vert (`test_pool_casting.py` étendu à la 4e famille, `test_import_main.py`,
  `test_ids_ecran.py`, `test_libelles_voix.py`, les tests JavaScript, plus les
  deux tests NeuTTS). Copies de sûreté : `*.bak_avant_neutts_20260916`
  (`main.py`, `START.bat`, `modules/tts.py`, `modules/voice_casting.py`,
  `frontend/app.js`).
  **BASCULE DES VOIX DES LIVRES — FAITE le 16/09/2026 au soir** (objectif de
  Laurent : remplacer les voix de NIMM ePub par NeuTTS à la place d'XTTS et/ou
  Kyutai). **8 livres, 160 personnages** passés de `xtts:` à leur jumelle
  `neutts:` (mêmes prénoms, mêmes timbres) par
  `test_voix/_basculer_voix_xtts_vers_neutts.py` — rapport seul par défaut,
  `--ecrire` copie la base **avant** d'écrire. Après bascule : **160 personnages
  en NeuTTS, 0 en XTTS** (sur 1238 personnages en base). Copie de sûreté :
  `data/nimm_epub.db.bak_avant_bascule_neutts_20260916_2103`.
  *Le cache audio n'a PAS été purgé, et n'a pas besoin de l'être* : les clés de
  cache sont un hachage de (texte + voix + vitesse + hauteur), donc les voix
  NeuTTS ont de **nouvelles clés** et l'audio se régénère tout seul ; les
  anciens fichiers XTTS deviennent simplement inutilisés. Purger ne libérerait
  que **299 Mo** (1885 fichiers) et ferait perdre la relecture instantanée — et
  hors ligne — de tout ce qui a déjà été écouté, tous moteurs confondus.
  **BASCULE DES VOIX KYUTAI — FAITE le 17/09/2026** (demande de Laurent ce
  jour-là : « remplacer les voix XTTS par celles de NeuTTS dans mes castings » —
  or il ne restait **aucune** voix XTTS : c'est le **Kyutai** qui restait).
  *Pourquoi ça comptait double* : `START.bat` n'allume plus Kyutai (seulement
  NeuTTS) — les **63 personnages** concernés (livres 16, 17, 26, 30, 31, 32 et
  **Notre-Dame de Paris**) s'appuyaient donc sur un moteur **éteint**, autrement
  dit un audio injouable : la bascule **répare** ces livres en plus de
  simplifier.
  Outil : `test_voix/_basculer_voix_kyutai_vers_neutts.py` (nouveau, calqué sur
  la version XTTS). Il **vérifie que chaque jumelle `neutts:` existe vraiment**
  chez le moteur *et* dans le catalogue du lecteur, et **refuse d'écrire** si une
  seule voix manque — on ne distribue jamais une voix inexistante.
  *Résultat* : **223 personnages en NeuTTS** (160 + 63), **0 en XTTS, 0 en
  Kyutai**. Copie de sûreté :
  `data/nimm_epub.db.bak_avant_bascule_kyutai_20260917_0511`.
  *Verrous* : les 63 personnages concernés n'étaient **pas** verrouillés, mais le
  script bascule **aussi** les verrouillés — c'est voulu, et c'est la réponse à
  la question de Laurent. Un **verrou protege du re-cast automatique** (il fige
  la voix d'un personnage) ; il n'interdit pas de **corriger un moteur à la
  main**, et il **suit le personnage** : un personnage verrouillé le reste, sur
  sa voix NeuTTS. Les verrous de la base, en clair : **18 Edge, 36 Kokoro,
  11 NeuTTS = 65 au total** (`voices.locked`).
  *Nouvel outil de contrôle* : `test_voix/_etat_familles_voix.py` (lecture seule)
  — combien de personnages par moteur, combien de verrous, et **santé** : chaque
  voix attribuée existe-t-elle dans le catalogue du lecteur ? (état au
  17/09/2026 : **323 voix au catalogue, aucune voix attribuée manquante**).
  Lanceur double-clic : `test_voix\LANCER_OU_SONT_MES_VOIX.bat`.
  *Ce qui reste hors NeuTTS* (sur 1238 personnages) : **470 Edge**, **371
  Kokoro**, **93 Piper**, **81 sans voix**. Edge et Piper **n'ont pas de jumelle
  NeuTTS** (ce sont d'autres voix, figées) ; Kokoro en a 30 — un choix à faire
  plus tard, ce n'est pas une bascule automatique.
  *Le cache audio, une fois de plus, n'a rien besoin de* : les clés sont un
  hachage de (texte + voix + vitesse + hauteur), les voix NeuTTS ont de
  nouvelles clés, l'audio se régénère.
  **RÉVISION D'ÉCOUTE — 17/09/2026 : le verdict de Laurent est NÉGATIF.**
  « La lecture est trop aléatoire en qualité », après écoute des livres basculés
  la veille. C'est un **démenti direct** de ce qui avait justifié la bascule :
  les mesures d'alors portaient sur la **STABILITÉ** (durée d'une phrase,
  empreinte SHA-256 identique entre deux prises) — **jamais sur la qualité
  d'écoute**. Leçon à garder : **stabilité n'est pas qualité**.
  *Deux causes identifiées dans le code, le jour même* :
  (1) **la recollure** — le service redécoupe toute unité de plus de ~200
  caractères en morceaux, génère **chacun séparément** (sa propre attaque, sa
  propre fin) puis les recolle sans silence : une phrase longue s'entend comme
  2 à 4 prises collées. Mesure sur le chapitre IV de *Notre-Dame de Paris* :
  **19 unités sur 196 (10 %)**, jusqu'à **3 morceaux**.
  (2) **le nettoyage des signes de dialogue n'a JAMAIS été reporté sur NeuTTS** :
  le service XTTS retire les guillemets et traite le tiret cadratin avant l'envoi
  (`servir_xtts.py`, `nettoyer_pour_xtts` — mesure du 15/09 : sinon le moteur les
  **prononce**), le service NeuTTS ne nettoie rien. Mesure sur le même chapitre :
  **33 unités sur 196 (17 %)** portent des guillemets ou un tiret.
  *Outils livrés le jour même* : `test_voix/_diagnostic_neutts_phrase.py` (où le
  texte sera découpé : morceaux par phrase, limite de chaque voix, signes reçus
  bruts, phrases courtes — **hors ligne, lecture seule**) et
  `test_voix/_banc_ecoute_neutts.py` + `LANCER_BANC_ECOUTE_NEUTTS.bat` (lot
  d'écoute : vraies phrases du livre, puis la même phrase avec/sans les signes,
  phrases courtes, phrase longue d'un bloc puis coupée en deux).
  *Premières mesures du banc* (`ecoute_neutts_20260917_1234`, voix Frollo,
  livre 34) : la variante **« garder le guillemet ouvrant, retirer le fermant »
  est la PIRE** — 6,30 s au lieu de 3,64 s pour la phrase, et **13,30 s** pour
  la réplique à tiret (contre 3,84 s en brut), avec des silences internes
  jusqu'à 0,96 s ; les **phrases courtes** gardent des silences internes de 0,3 à
  0,4 s (« Non. » = 1,34 s dont **0,4 s de silence**) ; la **phrase longue**
  sort en 17,4 s / **19 segments** d'un bloc contre 16,2 s / 12 segments coupée
  en deux requêtes. **À confirmer à l'oreille** : ce sont des mesures, pas un
  verdict.
  *Pistes du brief extérieur (Lia, 17/09/2026)* : normalisation conditionnelle
  par moteur, fusion des phrases courtes, bascule vers un moteur stable sous un
  seuil. Les trois sont réalisables — mais les deux premières **recouvrent en
  grande partie ce qui existe déjà** (`_clean_text`, `nettoyer_pour_xtts`), et la
  troisième demande une **voix de secours par personnage** (la table `voices`
  n'a qu'une voix). Deux affirmations du brief sont **démenties par le code** :
  « texte envoyé brut » (faux) et « non reproductible, car chaque génération est
  différente » (faux pour NeuTTS : graine fixe, empreinte SHA-256 identique sur
  processeur **et** carte graphique).
  **VERDICT D'ÉCOUTE DE LAURENT (lot `ecoute_neutts_20260917_1234`)** —
  notation 1 diction qui accroche, 2 débit irrégulier, 3 mot inventé,
  4 gargouillis, 5 prosodie qui repart :
  01 réplique à tiret (voix Frollo) : **4** · 02 la même (autre voix) : **propre** ·
  03 guillemets (Frollo) : **2**, « le [éééé] en début de phrase » ·
  04 la même (autre voix) : **propre** · 05 narration (Frollo) : **propre** ·
  06 narration (autre voix) : **2** · 07 guillemets **bruts** : **propre** ·
  08 guillemets nettoyés comme XTTS : **propre** · 09 guillemet ouvrant seul :
  **1, 2, 4** · 10 tiret **brut** : **propre** · 11 tiret nettoyé comme XTTS :
  **2** · 12 tiret remplacé par une virgule : **1, 2, 3, 4** ·
  13 « Non. » : **3** · 14 « — Oui. » : **4** · 15 « Manger ? » : **propre** ·
  16 « Il partit. » : **3**, « dit deux fois le même mot » ·
  17 phrase longue d'un bloc : **propre** · 18 la même coupée en deux : **5**.
  *Ce que ce verdict ÉLIMINE* :
  - **les signes de dialogue** : 07 et 10 (**bruts**) sont propres → « reporter
    le nettoyage XTTS sur NeuTTS » est une **fausse piste**, et ce nettoyage
    **dégrade** (11 = 2 alors que 10 était propre) ;
  - **le découpage du service** : 17 (19 segments) est propre ;
  - **la règle « garder le guillemet ouvrant »** : 09 et 12 sont les pires
    (12 cumule les quatre défauts) — mesures et oreille d'accord, deux fois.
  *Ce qu'il DÉSIGNE* :
  - **les phrases courtes** : 01, 03, 13, 14, 16 dérapent (13 à 16 caractères) ;
    la seule qui passe est **« Manger ? »** — l'interrogation porte l'intonation ;
  - **la VOIX** : les mêmes phrases de 13 caractères sont **sales avec Frollo**
    (01 : 4 ; 03 : 2) et **propres avec la voix 4193** (02 et 04) → une part du
    défaut tient à l'**extrait de référence** et à sa transcription ;
  - **la coupe arbitraire** : couper au milieu (18) s'entend (5), la coupe du
    service aux virgules (17) ne s'entend pas.
  *Sur le « résidu » comme indicateur automatique* : il a vu juste sur 7 des
  10 fichiers fautifs, mais s'est déclenché 3 fois sur des fichiers **propres**
  (07, 08, 10 : ce sont des respirations) → bon pour **trier**, pas pour
  condamner. Le nombre de « segments » n'est pas un indicateur (05 : 8 segments,
  propre).
  *Proportions à retenir* : chapitre IV (196 unités) → **10 % de phrases
  courtes**, **17 % avec guillemets ou tiret** ; chapitres X et XXV → ~1 % de
  phrases courtes. Le défaut n'est donc pas réparti uniformément dans un livre.
  *Suite ouverte le même jour* : volet `--volet voix` du banc (les mêmes phrases
  courtes lues par 6 voix du livre) pour trier les voix **propres** des voix
  **sales**, avant tout chantier sur le contexte des phrases courtes.
  **VOLET « QUELLES VOIX DÉRAPENT ? » — lot `ecoute_neutts_20260917_1617`
  (4 phrases courtes × 6 voix du livre), verdict de Laurent** :
  V1 (1770, Frollo) : 4 / 4 / propre / 3 (« il partit » dit deux fois) ·
  V2 (4193) : propre / 1 (silence avant « oui ») / 4 (« mang[é]ér ») / propre ·
  V3 (4937) : 4 / propre / « manger » dit deux fois / propre ·
  V4 (12205, Esmeralda) : 4 / 4 / propre / 4 ·
  V5 (1591) : propre / 4 / propre / 4 ·
  V6 (5790) : 3 / 1 et 4 / propre / 1.
  *Conclusion : la piste « la voix » est DÉMENTIE à son tour.* **Aucune voix
  n'est propre** : chacune dérape sur 2 ou 3 des 4 phrases. Mon observation de
  la veille (« le défaut suit la voix » : 01 contre 02) reposait sur **deux**
  fichiers — l'échantillon était trop petit. Le volet voix a été fabriqué pour
  cela, il a tranché contre moi.
  *Ce qui reste est en revanche très net* : **« Manger ? » passe chez 4 voix sur
  6**, alors que **« — Oui. » dérape chez 5 voix sur 6** et **« Non. » chez 4**.
  Les défauts sont des **gargouillis**, des **répétitions de mot** (« il partit »
  deux fois, « manger » deux fois), un **chevauchement de syllabes**
  (« mang[é]ér ») et un **silence parasite avant le mot** — jamais une erreur de
  sens : c'est un moteur qui **démarre à froid sur un texte trop court**.
  *Trois mécanismes trouvés dans le service, jamais réglés* :
  1. **la TEMPÉRATURE de génération** — `neutts.infer()` a pour défaut
     **`temperature=1.0`** et `top_k=50`, et le service l'appelle **sans rien
     préciser**, donc à 1,0 : très élevé pour un TTS de clonage, et c'est le
     réglage qui pilote exactement ces symptômes. **Jamais essayé** sur NeuTTS
     (l'atelier n'avait testé la température que sur XTTS, sans effet) ;
  2. **le plancher du filet de rognage** — `duree_max_derivee()` vaut
     `max(3.0 s, …)` : une phrase de 4 caractères peut donc durer **3 secondes**
     sans être coupée, et tout le dérapage passe sous le filet (mesuré : « Non. »
     à **2,68 s** avec Esmeralda) ;
  3. **aucun rognage de TÊTE** — `rogner_queue()` ne traite que la fin de
     l'audio (le service XTTS, lui, rogne aussi le début) : le « silence avant
     oui » entendu deux fois reste dans le fichier.
  *Reste aussi, non testé* : `neutts.infer()` n'offre **aucune longueur max**
  (`max_length` = la fenêtre du modèle, pas le texte) → le seul bornage possible
  est le rognage après coup, et il faut donc le calibrer.
  **COMPARAISON NeuTTS / KYUTAI sur les mêmes voix — 17/09/2026** (proposition de
  Laurent : « Kyutai me semble le plus solide des trois neuronales » ; les deux
  moteurs partagent les mêmes extraits, donc les mêmes identifiants de voix, ce
  qui rend la comparaison honnête). Même chapitre, mêmes 4 phrases courtes,
  mêmes 6 voix, banc identique (`--moteur kyutai`, port 8082) :
  - « **Non.** » : NeuTTS de **1,06 à 2,68 s** (jusqu'à 3 segments, silence de
    0,68 s) contre Kyutai **0,56 à 0,88 s, toujours 1 segment** — moyenne
    **1,55 s contre 0,72 s** ;
  - « **— Oui.** » : NeuTTS **1 seul fichier sur 6 en un seul segment** (silences
    jusqu'à 1,14 s) contre Kyutai **6 sur 6, aucun silence** ;
  - « **Manger ?** » : NeuTTS de **0,65 à 2,26 s** (très variable) contre Kyutai
    **1,20 à 1,60 s** (régulier) ;
  - « **Il partit.** » : comparable (les deux découpent en 2-3 segments).
  *Vitesse* : le lot Kyutai des 24 fichiers s'est fabriqué en **une minute**
  (NeuTTS mettait ~4 minutes).
  *Outils* : banc étendu à `--moteur neutts|kyutai` (le livre 34 n'a plus de voix
  Kyutai depuis la bascule : le banc **transpose** les voix du casting — mêmes
  identifiants — et écarte celles absentes du moteur) ; nouveau lanceur
  `LANCER_BANC_ECOUTE_KYUTAI.bat`. Rappel : les deux moteurs **ne cohabitent
  pas** sur la carte graphique.
  *Reste à faire* : **l'écoute** du lot `ecoute_kyutai_20260917_1639` (mêmes
  numéros V1..V6 que le lot NeuTTS → comparaison directe fichier par fichier).
  **DÉCISION DU 17/09/2026 : KYUTAI L'EMPORTE.** Verdict de Laurent sur le lot
  `ecoute_kyutai_20260917_1639` : « **tout est propre** » — « parfois les mots
  traînent un peu, parfois ils sont dits rapidement, mais en l'état, tout est
  propre ». Les mêmes fichiers en NeuTTS donnaient des gargouillis, des
  répétitions de mots et des pauses parasites.
  *Ce que Laurent retient* : « ce moteur est plus lourd, mais de qualité bien
  supérieure » ; et **c'est un moteur en partie français** (Kyutai est un
  laboratoire français) — un argument qui compte pour lui, sans chauvinisme.
  Il ajoute : « je ne regrette pas d'avoir essayé d'autres pistes, c'est bien de
  ratisser large » (les pistes NeuTTS et les mesures ont servi à comprendre).
  *Suites ouvertes* :
  (1) **rebasculer les 223 personnages NeuTTS vers Kyutai** (même opération que
  la bascule du matin, **en sens inverse**) et faire allumer **Kyutai** par
  `START.bat` au lieu de NeuTTS ;
  (2) **améliorer la PROSODIE** (demande de Laurent : nettoyage du texte,
  ponctuation, « des astuces »). Levier propre à Kyutai trouvé dans le code :
  **`cfg`** — le « guidage par la voix », `NIMM_KYUTAI_CFG`, aujourd'hui **2.0**,
  valeurs valides **1.0 à 4.0 par pas de 0.5** (`valid_cfg_conditionings`,
  `moshi/models/tts.py`). **Jamais essayé** ;
  (3) **fabriquer des voix Kyutai** (voir ci-dessous).
  **CRÉER DES VOIX KYUTAI — oui, c'est possible (vérifié le 17/09/2026).**
  Une voix Kyutai n'est ni un modèle ni un audio : c'est un petit fichier
  `.safetensors` contenant les **jetons audio d'un extrait**, encodés par le
  codec **Mimi** du moteur. Vérifié sur les 35 empreintes françaises
  (`kyutai_service/_inspecter_empreinte.py`) : clé `speaker_wavs`, forme
  **(1, 512, 125)** — 125 jetons ≈ **5 secondes** d'audio ; le moteur accepte
  jusqu'à **5 empreintes par voix** (`make_condition_attributes`).
  *Convention de nommage* (lue dans `servir_kyutai.py`, `_repertorier_voix`) :
  `voix_fr/` → `<nom>_enhanced.wav.<suffixe>.safetensors` (identifiant = partie
  avant `_enhanced.wav`) ; `voix_autres/<famille>/` →
  `<nom>.wav.<suffixe>.safetensors` (identifiant préfixé par la famille). Le
  suffixe (`1e68beda@240`) dépend du modèle et n'est pas codé en dur.
  *Ce que cela ouvre* :
  - **importer chez Kyutai les voix qu'on n'a que chez NeuTTS** — les 19 extraits
    libres `dp_*` et les 30 voix Kokoro, dont les WAV sont dans
    `neutts_service/references/` → **49 voix de plus** chez le moteur retenu ;
  - **créer des voix personnelles** (la voix de Laurent) depuis un extrait de
    ~5 s ;
  - la piste de Laurent « **créer avec XTTS, puis importer dans Kyutai** » est
    valable — un WAV produit par XTTS s'encode comme un autre — mais elle
    n'apporte rien de plus que l'extrait source, **sauf** quand cet extrait est
    court ou bruité : XTTS peut alors en produire un long et propre.
  *À vérifier avant de promettre* : l'encodage d'un WAV par Mimi demandera un
  petit script dans l'environnement du moteur (`get_prefix()`, dans
  `moshi/models/tts.py`, montre la voie). **Rien n'a encore été fabriqué.**
  **FABRICATION D'EMPREINTES — ESSAI RÉUSSI le 17/09/2026.** Outil :
  `kyutai_service/_fabriquer_empreintes.py` (à lancer avec le python du moteur,
  **service éteint** : il charge le modèle pour lui, ~4 s).
  *Trois pièges rencontrés, tous résolus, à garder* :
  1. `mimi.encode()` rend les **codes discrets** (32 codebooks) — ce n'est PAS
     une empreinte ; il faut **`encode_to_latent(..., quantize=True)`** pour
     obtenir les **latents à 512 dimensions** (`moshi/models/compression.py`) ;
  2. Mimi attend un audio de forme **(lot, canaux, échantillons)** : sans la
     double dimension, il refuse ;
  3. les voix françaises vivent dans **`voix_fr/cml-tts/fr/`** (constante
     `DOSSIER_VOIX` de `servir_kyutai.py`), **pas** dans `voix_fr/` : un fichier
     déposé un cran trop haut reste **invisible** (le service n'annonce pas une
     voix de plus — c'est ainsi que le piège a été vu).
  *Preuve* : la voix libre `Femme001` (extraite de
  `neutts_service/references/voix_libres_dp/`) a donné une empreinte
  **(1, 512, 75)** — même structure que la banque — le service annonce **42 voix
  au lieu de 41**, et cette voix importée lit « Non. » en **0,56 s / 1 segment**
  (NeuTTS allait jusqu'à 2,68 s avec des pauses). Lot de contrôle :
  `test_voix/ecoute_kyutai_20260917_1659`.
  *Ce que ça débloque, DANS CET ORDRE* :
  (1) fabriquer les **29 empreintes manquantes** (19 voix libres `dp_*` + les
  voix `cml####` dont les WAV sont dans `neutts_service/references/`) → les
  **26 voix sans jumelle Kyutai** rentrent dans le rang et la bascule devient
  possible ; **basculer avant cela laisserait ces personnages en NeuTTS, donc
  deux moteurs à allumer — impossible, ils ne cohabitent pas sur la carte** ;
  (2) **basculer** les 222 personnages (`_basculer_voix_neutts_vers_kyutai.py`,
  rapport seul par défaut, copie de la base avant écriture) ;
  (3) faire allumer **Kyutai** par `START.bat` (aujourd'hui il allume NeuTTS) ;
  (4) **ensuite seulement**, l'idée de Laurent : fabriquer des empreintes pour
  les voix **Edge, Kokoro et Piper** — il faudra d'abord **leur faire lire** un
  extrait de ~5 s, puisque ces voix n'ont pas de WAV de référence → « tous les
  timbres avec un seul moteur ».
  **DÉMENTI LE MÊME SOIR : les 44 empreintes étaient INAUDIBLES.** Verdict de
  Laurent à l'écoute : « les voix sont des gargouillis, inaudibles ». Erreur de
  méthode de ma part : fabrication **en série** sur la foi d'une **forme de
  tenseur** correcte (1, 512, 125), **sans faire écouter un seul essai avant**.
  Tout a été **supprimé** le soir même (fichiers datés du 17/09 ; les **35
  empreintes de la banque, datées du 12/09, n'ont pas été touchées**) et le
  moteur est revenu à **41 voix**.
  *La cause est mesurée* : l'**échelle** du latent. Empreintes de la banque :
  écart-type **0,66** (valeurs de -3,9 à 3,4). Les miennes : **0,069** sans
  réglage, **3,03** avec le codec du modèle TTS. Facteur 9,5 dans un sens,
  4,6 dans l'autre — le moteur ne sait plus quoi faire de la voix.
  *Deux réglages essayés sans succès* : un gain RMS cible (-19 dBFS) **sature**
  ces extraits (très faibles au départ) ; viser l'écart-type de la banque par
  itérations ne suffit pas (le codec normalise en interne).
  *Ce qui manque, identifié précisément* : le **codec Mimi dédié aux voix**. Le
  script OFFICIEL de Kyutai (`moshi/scripts/tts_make_voice.py`, récupéré comme
  référence dans `kyutai_service/_reference_tts_make_voice.py`) fait
  `loaders._quantizer_kwargs["n_q"] = 16` puis charge un Mimi séparé
  (`<poids>_mimi_voice.safetensors`, **16 codebooks**) — alors que le codec du
  modèle TTS en a **32**. C'est ce codec qui produit des latents à l'échelle
  0,66.
  *Où le trouver : introuvable pour l'instant.* Le dépôt `kyutai/tts-1.6b-en_fr`
  ne contient que **6 fichiers** (aucun `*_mimi_voice*`) ; `kyutai/mimi` a
  `model.safetensors` et `tts_b6369a24.safetensors` (autre signature) ;
  `kyutai/tts-voices` n'en a pas non plus.
  *Outils laissés sur place* : `_lister_depot_modele.py` (liste les fichiers
  d'un dépôt Hugging Face), `_inspecter_empreinte.py` (forme **et statistiques**
  — c'est lui qui révèle une empreinte fausse), `_fabriquer_empreintes.py`
  (étalonnage + commentaires de tous ces pièges).
  *Leçon de méthode, à garder* : **une empreinte ne se valide pas par sa forme,
  mais à l'oreille** — et **jamais en série avant l'essai**. Une empreinte fausse
  ne casse rien (le moteur rend des gargouillis), mais elle abîme la confiance.
  *Pistes pour reprendre* : demander à l'atelier **NIMM Voix** comment il a
  fabriqué ses propres empreintes (il a peut-être déjà ce codec, ou le cache du
  poids), ou chercher `*_mimi_voice.safetensors` dans les **révisions** du dépôt
  Hugging Face.
  ⚠️ **Conséquence sur la suite** : tant que ce codec n'est pas trouvé, les voix
  sans empreinte Kyutai (26 voix de casting) **ne peuvent pas être importées**,
  donc la bascule des 222 personnages reste **bloquée** — et `START.bat` doit
  continuer à allumer **NeuTTS** en attendant.
  **LA CAUSE EST TRANCHÉE, PREUVE À L'APPUI (17/09/2026, avec l'atelier NIMM
  Voix)** : ce n'est **ni le niveau, ni la normalisation** — c'est le **codec**.
  Outil : `kyutai_service/_calibrer_encodage.py` (nouveau). Il encode **le WAV
  exact de la banque** (`10087_11650_000028-0002_enhanced.wav`, pris dans
  l'atelier voisin) avec le codec Mimi du modèle, à **8 niveaux (×1 à ×40)**, et
  compare chaque latent à l'empreinte officielle :
  - **corrélation 0,010 puis 0,008** — aucune corrélation, à aucun niveau ;
  - l'écart-type du latent **ne bouge pas** (0,0703 → 0,0723) : le codec
    **normalise en interne**, le volume d'entrée n'a donc aucun effet ;
  - dès ×2 le signal **sature** (le WAV de la banque est déjà fort) : voilà
    l'origine de mon écart-type 3,03 — un signal écrasé, pas un réglage.
  *Conclusion* : les empreintes officielles viennent d'un **codec différent**
  (le `*_mimi_voice.safetensors` à 16 codebooks), **publié nulle part** —
  vérifié par l'atelier NIMM Voix sur les trois dépôts possibles
  (`kyutai/tts-1.6b-en_fr`, `kyutai/mimi`, `kyutai/tts-voices` : 404). Le nom
  `1e68beda_240_mimi_voice.safetensors` est une **convention de nommage du
  script officiel de Kyutai**, pas un fichier réel.
  *Conséquence définitive* : **fabriquer une voix Kyutai à partir d'un WAV est
  impossible avec ce qu'on a**. L'idée de Laurent (« prendre des extraits de
  Edge, Kokoro, Piper pour tout ramener dans un seul moteur ») reste **bloquée**
  jusqu'à ce codec.
  *Piège à connaître, rencontré ce soir* : nos outils plantaient avec
  `TritonMissing` au chargement du codec — sous Windows `torch.compile` est
  impossible, il faut `NO_TORCH_COMPILE=1` **avant** l'import (le service le
  fait déjà ; `_fabriquer_empreintes.py` et `_calibrer_encodage.py` corrigés).
  *Ce qui reste ouvert* : rebasculer les **196 personnages** (sur 222) dont la
  voix existe chez Kyutai, en donnant aux **26** restants une voix Kyutai proche
  (choix à faire à l'oreille) — ou **rester en NeuTTS**. Décision de Laurent.
  **BASCULE COMPLÈTE FAITE le 17/09/2026 au soir** (choix de Laurent : « re-cast
  automatique ») : **222 personnages en Kyutai, 0 en NeuTTS**.
  - **180 personnages** transposés à l'identique (`neutts:X` → `kyutai:X`) par
    `_basculer_voix_neutts_vers_kyutai.py --ecrire` — même extrait, même timbre ;
  - **42 personnages** dont la voix n'avait pas de jumelle (19 extraits libres +
    voix `cml####`) ont reçu une voix Kyutai choisie **par profil d'écoute**
    (`_remplacer_voix_sans_jumelle.py --ecrire`) : les 35 voix Kyutai ne sont
    **pas** annotées, mais leurs **jumelles NeuTTS le sont** (mêmes extraits) →
    le choix se fait sur **timbre, âge, débit, registre**, jamais au hasard.
    **4** de ces 42 partagent une voix (livres à 40 personnages : les **17 voix
    masculines Kyutai** sont épuisées) — c'est le comportement habituel du
    lecteur quand le pool est vide (« voix partagée »).
  - Copies de sûreté : `nimm_epub.db.bak_avant_remplacement_voix_20260917_1752`
    et `nimm_epub.db.bak_avant_bascule_kyutai_20260917_1752`.
  - **`START.bat` allume désormais Kyutai** (port 8082) et non plus NeuTTS ;
    `data/moteur_voix.txt` (réglage propre à la machine, lu par le lanceur) est
    passé à `kyutai`. NeuTTS et XTTS restent lançables à la main.
  - *État final mesuré* : **kyutai 222 · edge 471 · kokoro 371 · piper 93 ·
    81 sans voix** = 1238 personnages ; **santé des voix : OK** (toutes les voix
    attribuées existent au catalogue) ; **65 verrous** préservés.
  - *Piège documenté au passage* : la **base** écrit le genre **H**, les
    **catalogues de voix** écrivent **M** — toute comparaison de genre doit
    passer par la famille (`== "F"`), comme le fait déjà `voice_casting.py`.
  **INCIDENT DU 17/09/2026 À 18h00, PUIS CORRECTIF** : après la bascule, Laurent
  a lancé un **re-cast** sur le livre 28 (*22/11/63*). Le lecteur a alors affiché
  « erreur » sur beaucoup de personnages : **31 voix XTTS et 47 voix NeuTTS**
  leur avaient été attribuées, plus **84 personnages sans voix** — or seul Kyutai
  était allumé, et **une voix dont le moteur est éteint ne lit rien**.
  *Cause, écrite dans le code* : `voice_casting.py`, fonction `_kyutai_pool` —
  « **cette fonction n'est PLUS utilisée** pour composer DEDICATED_VOICES_F/M —
  **Kyutai a été retiré du pool automatique** au profit de XTTS v2 (décision du
  14/09/2026) ». Ce choix datait d'avant Kyutai comme moteur principal : tout
  re-cast distribuait donc des voix Edge/XTTS/Kokoro/NeuTTS, **jamais Kyutai**.
  *Réparation (choix de Laurent : « répare tout »)* :
  (1) **base** — restauration de `bak_avant_bascule_kyutai_20260917_1752` (état
  d'avant la bascule), puis re-bascule → **222 personnages en Kyutai, 0 en
  NeuTTS ou XTTS** ; l'état fautif est gardé sous
  `nimm_epub.db.bak_avant_reparation_20260917_1847` ;
  (2) **code** — `_pool_par_paliers` compose désormais le pool ainsi :
  **Kyutai d'abord** (le moteur que `START.bat` allume), puis **Edge**, puis
  **Kokoro** ; **XTTS et NeuTTS en sont RETIRÉS** (leur moteur n'est plus allumé
  automatiquement, donc leurs voix ne liraient pas) mais restent choisissables
  **à la main**.
  *Conséquence assumée* : sur les très gros livres (pool de 68 voix max) des
  voix sont **partagées** — c'est préférable à des voix muettes.
  *Tests mis à jour* : `test_pool_casting.py` vérifie maintenant que Kyutai est
  **en tête** du pool et qu'XTTS/NeuTTS en sont **absents** (l'ancien test
  l'interdisait explicitement). Toute la batterie est au vert.
  *Outil de contrôle ajouté* : `test_voix/_controler_voix_kyutai.py` (lecture
  seule) — compare la **base**, le **catalogue du lecteur** et les **empreintes
  du moteur**, liste les voix qui demandent un **autre** moteur et les
  personnages **sans voix**. C'est lui qui a localisé le problème en une commande.
  **SUITE À 19h — UN SECOND CHEMIN ÉTAIT RESTÉ EN ARRIÈRE.** Malgré le correctif
  du pool par paliers, un nouveau re-cast du livre 28 a remis **31 voix XTTS et
  48 NeuTTS**, toutes muettes : le lecteur répondait **503 Service Unavailable**
  (message visible seulement dans la console du serveur) et Laurent n'entendait
  rien, sans rien voir s'afficher dans NIMM ePub.
  *Cause* : `_index_voix()` — l'index utilisé par le **re-cast par critères** et
  par le **re-cast avec l'IA** — contenait encore `XTTS_VOICES` et
  `NEUTTS_VOICES`. Le correctif précédent n'avait touché que
  `_pool_par_paliers`.
  *Correctif* : `_index_voix()` ne contient plus que **Kyutai, Edge et Kokoro**.
  Et pour que les voix Kyutai (qui ne sont pas annotées) restent choisies sur des
  critères **entendus**, `_classement_voix` lit désormais l'annotation de leur
  **jumelle NeuTTS** (`_jumelle_neutts` — mêmes extraits, donc même profil).
  *Effet de bord mesuré* : les voix de vieux sont rares dans le pool restreint
  (et beaucoup sont **réservées par rôle**) ; pour « homme âgé », il ne reste
  parfois **qu'une** voix, dont le timbre n'est pas « grave ». Le test
  `test_attribution_criteres.py` a été ajusté (il exigeait un timbre grave,
  calibré sur l'ancien catalogue) — l'âge reste exigé.
  *Base réparée* : **263 personnages en Kyutai**, aucun sur un autre moteur,
  aucun muet. Copies : `bak_avant_remplacement_voix_20260917_1858` et
  `bak_avant_bascule_kyutai_20260917_1858`.
  *À améliorer (noté)* : le **503 ne s'affiche pas côté client** — le lecteur ne
  sait pas qu'une voix demande un moteur éteint, et l'utilisateur n'entend
  simplement rien. Un message clair serait préférable (« cette voix demande un
  autre moteur »).
  *Leçon* : **corriger un endroit ne suffit pas** — le même catalogue de voix est
  lu par DEUX chemins (pool par paliers, index par critères). Les deux ont été
  traités, et `_controler_voix_kyutai.py` vérifie l'état final.
  **RÉGLAGES DE PAUSE — 17/09/2026 au soir (écoute de Kyutai par Laurent).**
  Trois remarques de Laurent, mesurées avant d'y toucher :
  « le point passe très très vite » ; « je crois qu'on a réduit la pause, même
  pour Edge et Kokoro ? » ; « il faudrait augmenter la pause de peut-être
  100 millisecondes ».
  *Mesures* (`test_voix/_mesurer_pause_phrases.py`, nouveau — silence de tête /
  parole / silence de queue, via le lecteur) : **Kyutai 300 à 430 ms** de queue,
  **Edge 231 à 238 ms**, **Kokoro 96 à 109 ms**, **Piper 106 à 111 ms**.
  *Ce que Laurent avait senti, et c'était juste* : `frontend/app.js`,
  `PARAGRAPH_PAUSE_MS` — la pause **entre paragraphes** (et chaque réplique de
  dialogue est un paragraphe) valait **300 ms**, elle a été mise à **0** le
  15/09/2026 parce qu'elle s'additionnait au rognage de l'époque. Elle touche
  **tous** les moteurs : d'où sa remarque sur Edge et Kokoro.
  *Réglages appliqués (+100 ms demandés par Laurent)* :
  1. `PARAGRAPH_PAUSE_MS` : 0 → **100 ms** (un tiers de l'ancienne valeur, pour
     ne pas recoller les répliques) ;
  2. `modules/audio_trim.py` (Edge) : marge de fin 0,25 s → **0,35 s** ;
  3. `kyutai_service/servir_kyutai.py` : nouvelle constante
     `SILENCE_QUEUE_S` = **0,10 s** ajoutée en fin de chaque phrase (réglable par
     `NIMM_KYUTAI_SILENCE_QUEUE`). Mesure après réglage sur une phrase inédite :
     Kyutai **630 ms** de queue.
  *À savoir* : deux réglages ne prennent effet qu'au **redémarrage** — le
  rognage Edge au redémarrage du **lecteur** (`audio_trim` est chargé en
  mémoire), et la pause de paragraphe au **rafraîchissement de la page**.
  *Reste ouvert* : la **hauteur qui varie d'une phrase à l'autre** (constat de
  Laurent : « parfois il part sur la phrase suivante avec une intonation assez
  différente »). Cause : chaque phrase est générée **indépendamment**, le moteur
  tire sa prosodie à chaque fois. Levier à tester : **`cfg`** (`NIMM_KYUTAI_CFG`,
  aujourd'hui 2,0 ; valeurs valides 1,0 à 4,0 par pas de 0,5) — banc à l'aveugle
  à faire, comme pour le reste.
  **QUATRE DEMANDES DE LAURENT — 17/09/2026 (écoute de Kyutai).**
  (1) **Voix du narrateur sauvegardée, PAR LIVRE** — livré. Elle n'était gardée
  nulle part (aucun `localStorage`, aucune colonne) : le menu repartait donc de
  la voix par défaut à chaque rechargement. Choix de Laurent : « **par
  utilisateur**, et idéalement **par livre** — je n'ai pas la même pour
  Monte-Cristo et pour 22/11/63 ». Fait ainsi : colonne
  **`books.narrator_voice`** (migration non destructive dans `init_db`, même
  méthode que `saga`), route **`PUT /api/books/{id}/narrator`**, restauration à
  l'ouverture du livre (`_restaurerVoixNarrateur`) et enregistrement au
  changement du menu. La voix voyage donc **avec le livre**, d'un appareil à
  l'autre. Vérifié en direct : deux livres gardent bien deux voix différentes.
  (2) **`;` remplacé par `,`** dans `_clean_text` — les moteurs neuronaux
  essaient de **prononcer** la ponctuation forte et le point-virgule sortait
  parfois en « euh ».
  (3) **`(` et `)` remplacés par des virgules** — le moteur les ignorait, donc
  l'incise n'était entourée d'**aucune pause**, d'où la demande de Laurent
  (« il faudrait l'équivalent d'une virgule »).
  (4) **Cache ramené de 20 Go à 2 Go** — Laurent : « le cache ne me sert pas, je
  ne réécoute que très rarement un passage déjà entendu ». La purge automatique
  fait le reste ; le bouton « vider le cache » reste à faire.
  *Et une confirmation utile* : le **casting Monte-Cristo** a été fait avec
  **DeepSeek** comme moteur principal, et Laurent le juge insuffisant pour le
  découpage des dialogues. Or `main.py` dit déjà
  `MOTEURS_DE_SECOURS = ["deepseek", "local"]` : DeepSeek **n'est** qu'un
  moteur de **rattrapage**, Gemini reste le principal. Il suffit donc de
  **relancer le casting avec Gemini** — rien à changer dans le code.
  **CONTEXTE GLISSANT — INTÉGRÉ le 17/09/2026 au soir** (idée de Laurent,
  validée par son écoute : « plus de sautes de volume, les voix paraissent plus
  chantantes »). C'est la réponse au défaut le plus tenace du projet : le moteur
  démarrait **à froid** sur chaque phrase.
  *Principe* : pour la phrase B, on envoie « les 6-8 derniers mots de A, puis B »,
  le moteur lit tout, et **on coupe l'audio pour ne garder que B** — l'auditeur
  n'entend jamais le contexte.
  *Où, dans le code* :
  - `frontend/app.js` — `_buildPlaylist` donne à chaque unité le contexte de la
    précédente (`CONTEXTE_MOTS = 8`), `_fetchAudio` l'envoie (`context`) ;
  - `main.py` — champ `context` dans `TTSRequest`, transmis à Kyutai seulement ;
  - `modules/tts.py` — `synthesize_kyutai(..., contexte)`, et **le contexte
    entre dans la clé de cache** (même phrase après un autre contexte = autre
    audio) ;
  - `kyutai_service/servir_kyutai.py` — `generer_wav(..., contexte)` génère le
    contexte SEUL pour connaître la fin de son dernier son, puis
    « contexte + phrase », et coupe **dans le premier silence franc**
    (`SILENCE_COUPE_S = 0,12 s`, `MARGE_CONTEXTE_S = 0,25 s`).
  *Garde-fou mesuré* : un contexte trop long **sature la fenêtre** du modèle et
  **tronque la phrase** — avec la phrase précédente ENTIÈRE, une phrase de 9,6 s
  est sortie en **1,4 s**. D'où `CONTEXTE_CARACTERES_MAX = 90` côté service et
  8 mots côté page.
  *Effet mesuré, mêmes phrases* : **moins de micro-coupures** (11 segments au
  lieu de 13 ; 20 au lieu de 23) et des durées comparables.
  *Piège rencontré* : `simple_generate` rend un **tenseur PyTorch** (parfois sur
  la carte graphique) — un `np.asarray` direct provoquait une **erreur 500**. Il
  faut passer par `.detach().cpu()` (`_en_numpy` dans le service).
  *Vérifié de bout en bout* : service seul (115 Ko avec contexte) **et** via le
  lecteur (148 Ko).
  *Mémo transmis à NIMM Voix* : `test_voix/MEMO_pour_NIMM_Voix.md` — le nettoyage
  du texte, le contexte glissant, les pauses, le piège des phrases courtes et la
  méthode, à rejouer sur **Pocket TTS**.
  **RÈGLE DU MÊME LOCUTEUR — ajoutée le 17/09/2026 au soir** (idée de Laurent, en
  entendant deux effets secondaires : un « tic » avant chaque phrase, et une
  pause de plusieurs secondes à chaque changement de personnage).
  *Le tic* : on coupait **pile** à la fin du dernier son du contexte, ce qui
  laissait passer quelques échantillons du dernier mot (discontinuité audible).
  On coupe désormais **40 ms dans le silence** (`_ou_commence_la_phrase`).
  *La pause* : cause mesurée — **chaque appel au moteur paie un coût fixe
  d'environ 3 s** de préparation. Le contexte faisant **deux appels par phrase**,
  ce coût était payé deux fois : phrase de 150 caractères, **6,38 s seule contre
  10,13 s avec contexte** (et **4,12 s** pour le contexte seul, 8 mots !). La
  génération devenait **plus lente que la lecture** → attente, surtout au
  changement de personnage (tout part d'un coup, et le service ne génère qu'une
  phrase à la fois).
  *La règle de Laurent* : **le contexte ne s'applique qu'entre deux phrases du
  MÊME locuteur** (même voix). Au changement de personnage, pas de contexte —
  c'est **plus juste prosodiquement** (un locuteur ne prête pas son élan à un
  autre) **et** ça supprime la double génération là où elle coûtait le plus. Le
  narrateur suit la même règle : s'il porte la voix d'un personnage (cas de
  *22/11/63*, où le narrateur **est** Jake Epping), la continuité est conservée.
  *Implémentation* : `frontend/app.js`, `_buildPlaylist` —
  `if (units[i].voice !== units[i - 1].voice) continue;` **et**
  `if (units[i].paraIdx !== units[i - 1].paraIdx) continue;`.
  *Complément du même soir (idée de Laurent, en entendant le résidu de coupe)* :
  **aucun contexte après un saut de ligne**. Un nouveau paragraphe ouvre un
  **nouveau propos** : le modèle n'a pas besoin de l'élan du précédent, c'est le
  cas où le résidu s'entendait, et le double travail du moteur s'y paie sans
  bénéfice. Le contexte ne sert donc plus qu'à une **suite de phrases du même
  locuteur dans le même paragraphe** — les longues tirades et les narrations
  continues, là où l'enchaînement s'entend vraiment.
  *Piste notée pour la suite* : générer **deux phrases en un seul appel**
  (`contexte + A + B`), puis couper en deux — le coût fixe serait amorti et B
  aurait son contexte naturellement. Chantier (le lecteur reçoit une phrase par
  requête aujourd'hui), à ouvrir plus tard.
  **DEUX AJOUTS DU MÊME SOIR (constats de Laurent, 17/09/2026).**
  (1) **Le cache pouvait rejouer un ANCIEN rendu** : Laurent entendait
  « l'ancien défaut sur quelques lignes, puis les mises à jour ». Cause : la clé
  de cache ne dépend que du texte, donc les phrases dont le texte **n'avait pas
  changé** étaient servies depuis les fichiers d'**avant** les corrections.
  Correctif : **`VERSION_CACHE`** (`modules/tts_cache.py`, aujourd'hui **2**)
  entre dans la clé — tout fichier produit par une version antérieure n'est plus
  servi, donc une correction de prétraitement ne peut plus être contredite par
  le cache. **À incrémenter** dès que le texte envoyé au moteur change. Le stock
  existant a été **purgé** (2 766 fichiers, 406 Mo).
  (2) **` : ` → `, `** dans `_clean_text` : Laurent n'entendait **aucune pause**
  sur les deux-points. On ne touche qu'au deux-points **précédé d'une espace**
  (typographie française), ce qui préserve « 14:30 » et les adresses.
  **COUPE DU CONTEXTE — trois corrections successives, le même soir.** Laurent
  entendait **le dernier mot du paragraphe précédent** devant la phrase du
  paragraphe suivant (« montagne. Va faire un petit tour, avait dit Al. »).
  *Cause 1* : la coupe tombait sur une **virgule du contexte** (le contexte en
  contient), donc trop tôt. *Cause 2, plus fine* : la durée du contexte mesurée
  **seul** sous-estime sa place dans la version longue — suivi d'une phrase, le
  modèle le lit un peu plus lentement. *Cause 3* : **sans séparateur**, le modèle
  enchaîne contexte et phrase **sans pause détectable** (0,31 s de silence au
  mieux, mesuré) : aucun repère pour couper.
  *Correctifs, mesurés à chaque fois* (`test_voix/_essai_separateur.py`,
  `_diag_coupe_contexte.py`, `_verifier_contexte_service.py`) :
  1. **points de suspension** entre le contexte et la phrase → le modèle marque
     une **vraie pause de ~1,2 s** (mesuré : 0,31 s sans eux, 1,18 s avec) ;
  2. on génère le **préfixe exact** (`contexte + " ... "`), et non le contexte
     nu : le texte est **identique jusqu'à la frontière**, donc sa durée mesurée
     est fiable (l'estimation par proportion, elle, ne l'était pas) ;
  3. on **ne coupe jamais avant la fin du contexte** (marge de 0,20 s), et on
     choisit le silence **le plus long** parmi ceux qui sont à la frontière ou
     après (c'est la pause des points de suspension).
  *Résultat mesuré* : la coupe tombe à **0,08 s de la frontière** (journal du
  service : « frontière a 7,28 s, coupe a 7,20 s »), contre **1,5 s de résidu**
  au départ.
  *Réserve honnête* : le moteur **varie d'une génération à l'autre**, donc la
  comparaison des durées n'est pas un juge parfait (un même cas mesuré « −0,32 s »
  puis « +1,09 s »). **C'est l'oreille de Laurent qui tranche** ; s'il reste un
  résidu, le réglage suivant est simple (couper un peu plus loin après la
  frontière).
  **DERNIER AJUSTEMENT DU SOIR — la tolérance de coupe était trop large.**
  Laurent entendait encore « **pas marché** » à la fin de la phrase ET au début
  de la suivante (extrait de *22/11/63*). Cause : le code **tolérait** de couper
  jusqu'à **0,20 s AVANT** la fin mesurée du contexte — or un mot comme
  « marché » dure 0,3 à 0,4 s, donc il restait. Correctifs :
  - tolérance ramenée à **50 ms** (juste de quoi absorber l'imprécision) ;
  - s'il n'y a aucun silence franc à la frontière, on prend le **premier silence
    qui suit** la fin du contexte (même court), et en dernier recours le passage
    le plus calme **juste après** — **jamais dans le contexte**.
  *Contrôle après réglage* (`_verifier_contexte_service.py`, **4 cas** dont les
  deux de Laurent) : **TOUT EST OK** — saut de ligne à **−0,02 s**, « pas
  marché » à **+0,60 s sur une phrase de 13,9 s** (une respiration, plus un
  mot).
  **INCISES DE DIALOGUE (« il m'a demandé ») — le prompt demandait le
  contraire.** Constat de Laurent, 17/09/2026 : dans *22/11/63*, la phrase
  « Vous êtes qui, putain ? il m'a demandé. » faisait lire **« il m'a
  demandé »** par Carton Jaune au lieu du narrateur.
  *Cause* : la consigne 8 du prompt de la passe 1 disait exactement l'inverse —
  « attribue TOUJOURS la phrase entière au personnage qui parle, **même si
  l'incise elle-même est techniquement de la prose narrative** » — et la
  consigne 9 (« tant que la citation n'est pas refermée, TOUTES les phrases
  gardent le même locuteur ») s'appliquait d'autant mieux que le guillemet
  fermant **manque** dans ce passage. L'IA appliquait donc les règles **à la
  lettre**.
  *Correctif* : la consigne 8 distingue maintenant deux cas — une phrase qui
  **contient** une réplique entre guillemets va au personnage ; une phrase qui
  n'est **qu'une incise de parole** (« il m'a demandé. », « dit-il. »,
  « répondit le comte. », « demanda-t-elle. ») est de la **NARRATION**, même si
  la citation précédente n'a pas été refermée. La consigne 9 porte l'exception.
  *Périmètre* : cela vaut pour les **prochains castings et re-casts** ; un livre
  déjà casté garde son attribution (elle vient de l'IA) — pour le corriger, il
  faut **relancer le casting**.
  *Manque signalé au passage* : il n'existe **aucun outil pour corriger le
  locuteur d'une phrase à la main** (le panneau « voix de cette phrase » change
  la voix d'un personnage ou celle du lecteur, **pas** l'attribution). À prévoir
  si le cas se reproduit souvent — c'est un outil d'atelier à part entière.
  **« SI JE RE-CASTE LES TOMES 5 ET 6, VAIS-JE RETROUVER LES VOIX ? » — OUI.**
  (question de Laurent, 17/09/2026, inquiet du changement de moteur survenu
  entre-temps). *Vérifié dans le code* : `_fetch_saga_voix_figees` (`main.py`,
  1284) reprend les voix des autres tomes de la même saga — **le tome le plus
  anciennement ajouté fait référence** en cas de divergence — et il ne regarde
  **que l'identifiant de la voix, jamais le moteur**. Le passage d'XTTS/NeuTTS à
  Kyutai ne casse donc rien, **tant que les identifiants suivent** : c'est
  exactement ce qu'a fait la bascule (mêmes identifiants, empreintes Kyutai).
  *Contrôlé* : la saga « Monte Cristo » (5 tomes) est **cohérente** —
  **134 personnages communs, une seule voix pour chacun** d'un tome à l'autre
  (nouvel outil `test_voix/_controler_saga.py`).
  *Les deux seules nuances à connaître* :
  1. la **voix du narrateur** n'est pas couverte par la saga : elle est **par
     livre** (mis en place le 17/09/2026) → à choisir une fois pour le T5 et une
     fois pour le T6, la même que les tomes précédents si on veut la continuité ;
  2. les personnages dont la voix n'existait pas chez Kyutai ont une voix de
     remplacement — dans Monte-Cristo, **Beauchamp seul** (`cml3060` →
     `kyutai:4482_3103_000063-0001`), mais **la même dans tous les tomes**.
  *Re-caster le T5/T6* reprend donc ces voix automatiquement (le re-cast gratuit
  comme le casting complet).
  **FABRICATION EN SÉRIE — FAITE le 17/09/2026 (soirée).** 44 empreintes
  fabriquées à partir de `neutts_service/references/` : **25 voix CML-TTS**
  (`cml####`, dont les WAV faisaient défaut chez Kyutai) et **18 voix libres**
  (`dp_*`, la 19ᵉ — `Femme001` — avait été fabriquée pour l'essai). Les **35
  empreintes de la banque officielle n'ont PAS été touchées** (`--manquantes`).
  Le moteur annonce désormais **85 voix** (41 + 44). Toutes sortent avec la
  forme **(1, 512, 75)** et l'extrait est **tronqué à 6 s** (une empreinte trop
  longue mange la place du texte dans la fenêtre du modèle).
  ⚠️ **Reste à faire avant de basculer** : ces 44 voix existent **chez le
  moteur** mais **pas dans le catalogue du lecteur** (`KYUTAI_VOICES`, dans
  `modules/tts.py`) — or le script de bascule refuse toute voix absente du
  catalogue. Il faut donc **compléter `KYUTAI_VOICES`** en **préservant les
  prénoms déjà choisis à la main pour les 35 voix existantes** (Éléonore,
  Bertrand, Gaston… ne doivent pas être écrasés) et en **héritant** des prénoms,
  genres et étoiles du catalogue NeuTTS (les identifiants sont les mêmes) pour
  les 44 nouvelles. Ensuite seulement : bascule des 222 personnages, puis
  `START.bat` sur Kyutai.
  *Reste à relever au moment du chantier* : la **liste exacte des voix
  françaises** disponibles chez Google (doc « list-voices-and-types »), le
  nombre de voix **Gemini TTS** et leur caractère (homme/femme/âge) — au doigt
  mouillé, non.
  *Si ça ne suffit pas* — pistes déjà recensées (voir « État de l'art TTS
  français », priorité 2) : **Kyutai TTS 1.6B** (déjà installé, 35 voix
  françaises **natives**, pas d'accent forcé → à tester pour la stabilité) ;
  **NeuTTS-Nano-French** (clonage 3-15 s, 194 Mo, **tourne sur processeur**) ;
  Piper / MMS-TTS / MeloTTS (déterministes, comme Kokoro, mais peu de voix).
  ⚠️ **Le vrai choix à poser** : **aucun autre moteur ne sait cloner les voix de
  Laurent** — Kokoro/Piper/MMS ont des voix figées, et Kyutai exige des
  empreintes qu'on ne sait pas fabriquer. Abandonner XTTS, c'est abandonner le
  clonage maison (sauf NeuTTS-Nano, ou un Piper entraîné sur sa voix).


- [ ] **Re-cast : ne pas distribuer les voix à ACCENT au hasard** (constat de
  Laurent, 16/09/2026). Question posée : « les Cavalcanti vont-ils recevoir une
  voix italienne ? » Réponse : **non** — l'attribution des voix n'utilise jamais
  l'IA (ni au casting, ni au re-cast) : elle ne connaît que le **genre**, l'**âge**
  et les **étoiles/annotations**. La fiche des personnages (`cast_fiche`) ne
  contient **aucune** information de nationalité ou d'accent.
  *Ce qui se passe aujourd'hui* : les voix **étrangères** (Kokoro `im_`, `em_`,
  `fm_`, `pm_`, `hm_`, `jm_`, et les voix Edge `fr-CA-*`) parlent français
  **avec un accent**. Deux origines bien distinctes, à ne pas confondre :
  (1) **le choix de Laurent** — c'est **lui** qui a assigné à la main les voix
  italiennes et espagnoles aux personnages concernés (Cavalcanti, Bertuccio,
  Haydée, Ali-Tebelin, Vampa, Peppino, l'abbé Faria…) : rien d'automatique, et
  c'est du travail qu'il ne veut pas perdre ;
  (2) les **attributions automatiques** — quand le pool neutre s'épuise (livres
  à 60-175 personnages), les voix accentuées restantes sont distribuées sans que
  personne ne l'ait demandé.
  Mesure du 16/09/2026 sur la saga Monte-Cristo
  (`test_voix/_personnages_a_accent.py`) : **307 personnages** portent une voix
  accentuée, dont seulement **38 verrouillés**.
  ⚠️ **Piège à connaître** : assigner une voix **à la main ne la protège pas** —
  seul le **verrou** (case « garder ») survit à un re-cast.
  *Risque* : un re-cast redistribue toutes les voix **non verrouillées** → ces
  accents (justes ou non) seraient perdus, et l'accent pourrait tomber sur des
  personnages français. À l'inverse, les voix dont le **rôle** est annoté
  `étranger` (18 voix, dont `im_nicola`, `em_santa`) sont **exclues du pool
  automatique** : elles ne partiront pas au hasard.
  *Pistes, dans l'ordre de simplicité* : (1) **verrouiller** à la main les
  personnages étrangers qui comptent (l'outil `_personnages_a_accent.py` les
  liste livre par livre) ; (2) dans `_classement_voix`, **reléguer les voix
  accentuées en fin de classement** pour les personnages dont on ne sait rien,
  afin qu'un accent ne tombe pas sur un Français par épuisement du pool ;
  (3) **étape 2 (« Re-caster avec l'IA »)** : le LLM lit le texte et peut
  déduire qu'un personnage parle étranger — il faudrait alors ajouter un champ
  d'accent à la fiche des personnages. À trancher avec Laurent.

- [ ] **Piste : donner un caractère « chantant » ou « plat » à un personnage**
  — idée de Laurent, 16/09/2026, née des tests sur le point final (« dans une
  narration, parfois le côté plat fait partie de la prosodie adaptée » ; « on
  pourrait forcer un peu le côté chantant d'un personnage… à voir »).
  *Ce qui existe déjà, gratuitement* : le **re-cast par critères** choisit la
  voix d'après les annotations d'écoute — un personnage qu'on veut vivant peut
  déjà recevoir une voix notée `debit = vif` avec le timbre adapté.
  *Ce qui manquerait pour aller plus loin* : l'expressivité **d'un tirage** ne se
  règle pas aujourd'hui. Il faudrait exposer les paramètres de génération du
  moteur XTTS (`temperature`, `length_penalty`), les faire passer du lecteur au
  service, les stocker par personnage (table `voices`) et les rendre réglables
  dans la fenêtre du casting. **Chantier complet** : à ouvrir seulement si le
  besoin se confirme à l'usage.
  *À savoir* : les deux tests à l'aveugle du 16/09/2026 montrent que la prosodie
  d'un tirage **varie beaucoup** d'un essai à l'autre (moteur stochastique) — un
  réglage par personnage agirait donc sur une **tendance**, jamais sur chaque
  phrase. Et le côté plat n'est pas un défaut : c'est parfois la bonne couleur.

- [ ] **Voix XTTS créées à partir d'extraits LIBRES DE DROITS (chantier de
  Laurent, ouvert le 15/09/2026)** — *en cours, décision de Laurent : ajout au
  catalogue **groupé à la fin***.
  Laurent récupère des extraits de voix du **domaine public**, les nettoie dans
  **Audacity**, et les dépose en **MP3** dans `Extraits de voix\` (dossier
  ignoré par Git, comme tout l'audio — voir `.gitignore`).
  *Méthode retenue* (reprise de l'atelier NIMM Voix,
  `G:\NIMM Voix\outils\xtts_tts\_preparer_reference.py`) : conversion en **WAV
  mono 24 000 Hz 16 bits** (format natif du moteur) + **rognage des silences de
  bord** (ffmpeg -45 dB, marge 0,10 s), puis versement dans
  `xtts_service\voix_fr\` sous `<identifiant>_enhanced.wav`.
  *Repères de durée* (valeurs de l'atelier, confirmées par la config du modèle
  installé : `max_ref_len = 30 s`) : **idéal 10-20 s** ; **6 s = minimum** ;
  au-delà de 30 s le moteur ne garde rien de plus.
  *Outils créés pour ce chantier* :
  - `xtts_service/_preparer_extraits.py` — conversion + mesures (durée, silence
    de tête, silence de queue) + verdict, **refus d'écraser** une voix en
    place, mode `--verser` qui écrit dans la banque **et recharge le moteur à
    chaud** (`POST /recharger`, aucun redémarrage) ;
  - `xtts_service/_ecouter_extraits_dp.py` — fabrique le **lot d'écoute**
    comparatif : pour chaque voix, `..._reference.wav` (l'extrait entendu par
    le moteur) puis `..._clone.wav` (le même passage lu par le clone), plus
    `index_ecoute.txt` et `ECOUTER_LE_LOT.cmd` (lecture à la suite) ;
  - `xtts_service/sortie_ecoute_dp/` (sortie, ignorée par Git) ;
  - `xtts_service/VOIX_LIBRES.txt` — **tableau de suivi** : identifiant ↔ prénom
    ↔ genre ↔ durée ↔ fichier source, plus la réserve de prénoms et les étapes
    finales. C'est le document à relire pour l'ajout groupé.
  **État au 15/09/2026** : **19 voix préparées et versées dans le moteur (79
  voix au total**, 60 CML + 19 libres) **et AJOUTÉES AU CATALOGUE le même
  jour** — Laurent a choisi de les verser **sans attendre son verdict sur le
  lot 2** (option : « je te dirai après écoute dans le lecteur si l'une
  m'énerve ») ; le retrait d'une voix est possible à tout moment (une entrée à
  retirer de `XTTS_VOICES` + son WAV à retirer de la banque). **Lot 1 (7 voix)
  VALIDÉ À L'OREILLE** par Laurent (« elles sont top ») ; **lot 2 (12 voix)** en
  écoute. Identifiants et prénoms **attribués** (détail complet
  dans `xtts_service/VOIX_LIBRES.txt`) —
  **lot 1** : `dp_femme001` → **Marthe**, `dp_femme002` → **Solange**,
  `dp_femme003` → **Yvette**, `dp_femme004` → **Henriette**, `dp_homme001` →
  **Marius**, `dp_homme002` → **Théodore**, `dp_homme004` → **Édouard** ;
  **lot 2** : `dp_femme121235456` → **Rose**, `dp_femme32321312445` →
  **Georgette**, `dp_femme48897` → **Thérèse**, `dp_femme65465464` →
  **Colette**, `dp_femme6566554478` → **Juliette**, `dp_femme65699878` →
  **Madeleine**, `dp_homme1122544987` → **Victor**,
  `dp_homme1122545656487` → **Robert**, `dp_homme313213265` → **Paul**,
  `dp_homme45788656512` → **Albert**, `dp_homme65462104` → **Jules**,
  `dp_homme87976454321` → **Arthur**.
  *Nomenclature* : Laurent a nommé ses fichiers avec **des numéros « au
  hasard »** (`Femme121235456.mp3`…) — les identifiants de voix reprennent donc
  ces numéros (peu importe : seul le **prénom** est visible dans le lecteur).
  Les anciens extraits sont rangés dans `Extraits de voix\Découpage OK\`.
  *Réserve de prénoms vérifiée libre* (aucun doublon avec les 151 voix de toutes
  les familles) : femmes — Yvonne, Angèle, Clémence, Germaine, Sidonie,
  Bertille, Adeline, Lucile, Nadine, Virginie, Élise, Fernande, Martine,
  Simone, Odile, Pascale, Brigitte, Monique ; hommes — Raoul, René, Roger,
  André, Casimir, Théophile, Anatole, Barnabé, Firmin, Gédéon, Ismaël, Joachim,
  Léandre, Narcisse, Ovide, Pamphile.
  *Ajout au catalogue : **FAIT** le 15/09/2026.* Les 19 entrées ont été
  ajoutées à **`XTTS_VOICES`** (`modules/tts.py`, bloc commenté « Voix issues
  d'extraits LIBRES DE DROITS »), avec le format habituel
  `{"id": "xtts:dp_xxx", "name": …, "region": "🇫🇷 France (XTTS)",
  "gender": "F"/"M", "stars": 2}` — cette liste alimente **à la fois** les
  **menus** du lecteur **et** le **pool du casting automatique**. Vérifié :
  **79 voix XTTS** au catalogue, **10 femmes + 9 hommes** libres, **aucun
  doublon de prénom**, et **chacune des 19 est présente dans la banque du
  moteur**. *Vérification* : `modules/tts.py` compile ; `test_libelles_voix.py`,
  `test_ids_ecran.py`, `test_pool_casting.py`, `test_voix_ecoutables.py`/`.js`,
  `test_etat_casting.js`, `test_filtre_genre.js` → **tous OK**.
  *Reste à faire* : **relancer le lecteur** (la liste est lue au démarrage :
  avant relance, il annonce encore 60 voix XTTS) ; puis écouter dans la fenêtre
  « Écouter les voix » et **fixer les étoiles** définitives (2 partout pour
  l'instant) ; le tableau de suivi `VOIX_LIBRES.txt` reste la référence pour les
  prochains lots (34 prénoms encore libres).
  *Rappel licence* : XTTS v2 est en CPML (usage **non commercial**), donc
  l'audio produit ne se partage pas — voir `xtts_service/ATTRIBUTION.md`.





- [ ] **Décider du sort des 6 voix « de rôle » NIMM dans le pool auto**
  Mamie, Papi, Narrateur, Enfant, Mystère, Jeune sont notées 3 étoiles, donc
  en tête du pool automatique : un casting (ou un re-cast) peut les attribuer
  à des personnages au hasard, alors qu'elles visent des rôles précis. À
  trancher : les exclure de `DEDICATED_VOICES_F/M` (réservées à la main) ou
  les laisser participer.

- [ ] **Édition du pitch par personnage dans la fenêtre du casting**
  (Déjà listé dans ARCHITECTURE, « pistes ouvertes ».) La colonne `pitch`
  existe en base ; seul le réglage manuel manque. Attention Kokoro : pas de
  pitch natif, mais post-traitement serveur existant (`_apply_pitch_shift`)
  — à valider à l'oreille et à documenter dans l'UI.

- [ ] **Regroupement `<optgroup>` des voix par pays dans les menus**
  Le catalogue (12 Edge + 54 Kokoro + Piper) devient long à parcourir sur
  mobile.

- [ ] **Ajouter MMS-TTS Meta (français)** comme voix de secours hors ligne
  Modèle `facebook/mms-tts-fra`, licence CC-BY-NC 4.0 (OK usage privé).
  Une seule voix — pas pour la diversité, plutôt une alternative neutre.

- [ ] **Voix de personnages sur mesure (clonage) — long terme**
  Coqui XTTS-v2 (17 langues dont le français, licence non commerciale) ou
  modèles récents (Qwen3-TTS, CosyVoice3...) : créer des voix uniques par
  personnage à partir d'échantillons de 6-10 s. Lourd (1-8 Go, GPU conseillé)
  → utilisable en **pré-génération offline** grâce au cache audio. Nécessite
  une carte graphique ou de la patience CPU.
  *Relevé du 25/09/2026 (fiche Hugging Face vérifiée, pas une rumeur)* :
  **Qwen3-TTS-12Hz** (`Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`, écrivain Qwen)
  est en **Apache-2.0** — donc **libre**, à la différence d'**XTTS v2**
  (CPML, usage **non commercial**) : ses voix seraient **partageables**, ce qui
  règle d'un coup le frein de licence relevé plus haut pour XTTS. Caractéristiques
  relevées : **10 langues dont le français**, **1,92 Md de paramètres** (poids
  BF16 de **3,83 Go**, soit la **même contrainte que Kyutai** — un seul moteur
  lourd à la fois sur la carte), **contrôle du ton, du débit et de l'émotion**
  par le sens du texte, **streaming** basse latence, **clonage** de voix.
  *Essai fait dans l'atelier **NIMM Voix** (25-26/09/2026)* — verdict de
  Laurent : **la version Qwen est au-dessus de Kyutai**, qui était déjà très
  bon. Moteur retenu : **Qwen3-TTS-12Hz-0.6B-Base** (déjà en cache). Mesures
  sur sa RTX 4060 : **×1,2 à ×1,6 le temps réel** en lots de 4 phrases,
  **1,3 à 2,7 s** de calcul par phrase seule, phrases courtes parfois **×0,9**,
  **2,6 à 3,8 Go** de mémoire vidéo, modèle chargé en 4,3 à 5,8 s. Deux défauts
  à prévoir : une **phrase vide** de temps en temps (2 à 5 % selon la voix — il
  faut relancer la phrase) et un **son parasite d'entame** quand l'extrait de
  référence est coupé en plein mot (cause trouvée et corrigée le 26/09/2026 :
  les références livrées ont leurs bords propres). **Pas de streaming** dans la
  version installée (`qwen-tts` 0.1.1 : la classe Qwen3TTSModel n'expose
  aucune méthode de flux, generate_voice_clone() rend l'audio entier) →
  premier son **2 à 4 s** après la demande. La **garde-robe** compte **119
  voix** déjà clonées (30 NIMM, 10 à accent allemand, 35 Kyutai/CML, 19 domaine
  public, 25 CML-TTS), chacune avec son extrait de 10-12 s **et le texte exact**
  dit dans l'extrait (`references.csv`) : Qwen a besoin **des deux**, là où
  Kyutai, Pocket TTS et XTTS se contentent de l'extrait. Licence **Apache-2.0**
  (code et poids, donc audio partageable) ; l'attribution « **Kyutai +
  CML-TTS** » reste obligatoire sur les 35 voix CC BY 4.0.

  > **Mise à jour du 28/09/2026 (fin de soirée)** — ce relevé est
  > **l'historique**. Deux **vagues de clonage** ont été faites chez NIMM Voix
  > (chantier demandé par Laurent : « cloner les voix disponibles pour ce moteur,
  > par vagues ») : leur service expose désormais **157 voix** — les **35
  > Kyutai** (inchangées), **94 Kokoro** et **28 « Découpage OK »** (les 28
  > références Pocket). Le document de **référence** est
  > `MEMO_SERVICE_PRET_28-09-2026_pour_la_session_NIMM_ePub.md` (mis à jour à
  > 23h03, autoportant) ; le mémo du 26/09 et celui des leviers sont
  > l'historique — pas faux, mais dépassés sur le nombre de voix. **Chez nous**,
  > le moteur installé le 28/09/2026 a **ses 35 voix** (les 122 autres sont à
  > rapatrier : item dédié).
  *Relevé chez nous le 26/09/2026* (`_essais/_etat_voix_moteurs.py`, lecture
  seule, rapport `_essais/_essai_voix_moteurs_26_09.txt`) : **les 35 voix
  `kyutai:` du catalogue sont exactement les 35 références de la garde-robe
  Qwen** (aucun identifiant absent, dans un sens comme dans l'autre) — et ce
  sont **les mêmes enregistrements** que ceux du service Kyutai
  (`kyutai_service/voix_fr/cml-tts/fr/` porte la source WAV **et** son
  empreinte de 256 Ko, 35 paires ; la colonne `source` du CSV Qwen les nomme à
  l'identique). **Conséquence : les voix, les prénoms et les annotations
  d'écoute ne bougent pas** — seul le moteur qui les fait parler change. Ce qui
  dépend de Kyutai aujourd'hui : **224 personnages** sur **15 livres**
  (Shantaram 40, 22/11/63 35, Notre-Dame-de-Paris 31...) et **3 narrateurs**,
  plus **35 entrées** dans `data/annotations_voix.json`.
  *Les cinq modifications que l'intégration demanderait* (relevées dans le
  code, **aucune n'est faite**) : (1) une **branche `qwen:`** dans
  `modules/tts.py` (un catalogue des 35 voix sur le modèle de `KYUTAI_VOICES`,
  et une fonction de synthèse sur le modèle de `synthesize_kyutai`) **et** dans
  la table de `/api/tts` de `main.py` — le point d'insertion déjà nommé plus
  haut ;
  (2) un **service à part** (`qwen_tts_service/`, Python 3.12 + PyTorch, port
  **8086**, libre ; lanceur, entrée dans `MOTEURS_VOIX` et dans `START.bat`,
  soumis à la règle « un seul moteur lourd à la fois » — 3,8 Go contre 3,8 Go
  pour Kyutai) ; (3) le **texte de référence** à faire suivre avec la voix
  (voir ci-dessus) ; (4) la **`VERSION_CACHE`** (à **20** aujourd'hui) à
  incrémenter si le préfixe restait `kyutai:` — sinon le cache resservirait de
  l'audio **Kyutai** sous une voix Qwen, la leçon du 17/09/2026 ; (5) le
  **contexte glissant** (fin de la phrase précédente, apporté au service Kyutai
  le 17/09/2026) n'a **pas d'équivalent connu** chez Qwen : à écouter avant de
  le promettre.
  *Restent à trancher* (les trois questions de NIMM Voix, mémo
  `G:\NIMM Voix\passerelle_NIMM_ePub\ENVOYES_par_NIMM_Voix\MEMO_QWEN3_TTS_pour_la_session_NIMM_ePub.md`) :
  mode **A** (préchargé + génération en avance, le plus sûr), **B** (à la volée
  avec tampon de 2-3 phrases) ou **C** (rien en temps réel pour l'instant, Qwen
  servant à préparer l'audio) ; **copie des références** chez nous (~60 Mo) ou
  lecture directe chez NIMM Voix ; **5ᵉ moteur** ou seulement la préparation.
  La marge est **mince** (×1,2-1,6) : si un autre service occupe la carte en
  même temps, elle disparaît. Un point **en faveur du temps réel** : le lecteur
  **précharge déjà** (fenêtre de 5 000 caractères et 2 phrases d'avance,
  `frontend/app.js`) — l'absence de flux est donc absorbée par le tampon
  existant. L'essai « **Qwen sur un chapitre** » reste à faire avant de
  décider.
  *FAIT le 26/09/2026 (soir) — le 5ᵉ moteur est BRANCHÉ, et MESURÉ.* Ce qui
  existe maintenant : `qwen_tts_service/` (service HTTP sur le port **8086**,
  calqué sur le service Kyutai : mêmes routes, même veilleur de fenêtre, plus
  deux choses propres à Qwen — le **texte de référence** lu dans un
  `references.csv` copié chez nous, et une **empreinte calculée une fois par
  voix** puisque Qwen n'en fournit aucune), `DEMARRER_QWEN_TTS.bat`,
  `TESTER_QWEN_TTS.bat` (lot d'écoute + rapport au temps réel),
  `tester_service.py`, `LIRE_MOI.md`, `ATTRIBUTION.md`, et les **35 extraits
  avec leur texte** (10,7 Mo, copiés de la garde-robe NIMM Voix le 26/09 —
  c'est la réponse à la question 2 du mémo : **copie chez nous**, le service ne
  dépend d'aucun autre dossier). Côté lecteur : `QWEN_VOICES` (les 35 voix,
  construites à partir de `KYUTAI_VOICES` pour ne jamais diverger),
  `synthesize_qwen()` et sa branche `qwen:` dans `/api/tts`, l'entrée `qwen`
  dans `MOTEURS_VOIX` (moteur **lourd**, un seul à la fois), `START.bat` (qui
  démarre Qwen quand `data\moteur_voix.txt` le dit) et l'icône **👥** dans
  `FAMILLES_VOIX` — la page, ce BACKLOG, `ARCHITECTURE.md` et le contrôle des
  faits sont passés de **sept** à **huit** moteurs dans le même mouvement.
  Vérifié de bout en bout le 26/09 : `/api/moteurs` voit `qwen` prêt,
  `/api/voices` propose bien **35 voix `qwen:`**, `/api/voix_catalogue` les
  nomme « Adèle — 🇫🇷 France (Qwen) », et une phrase réelle revient du service
  en WAV.
  **La mesure qui compte, et elle est mauvaise** : en demandant **une phrase à
  la fois** (notre façon de faire, la surbrillance est par phrase), Qwen tourne
  à **×0,45 à ×0,51 le temps réel** sur la RTX 4060 — soit **deux fois trop
  lent** pour suivre la lecture. Détail des mesures (journaux gardés dans
  `qwen_tts_service/` : `journal_mesures_26_09.txt`,
  `journal_mesures_parallele_26_09.txt`, `journal_mesure_sdpa_26_09.txt`) :
  cinq phrases entre ×0,43 et ×0,51 ; l'attention **`sdpa`** ne change rien
  (×0,49) ; **deux générations de front** ne changent rien non plus (×0,50
  global, chaque phrase deux fois plus longue) alors que la carte n'est qu'à
  **27 %** pendant la génération — l'attente est donc dans la boucle
  autorégressive du modèle, pas dans la carte. L'écart avec le **×1,2-1,6** de
  NIMM Voix s'explique par les **lots de 4 phrases** (leur mesure) contre une
  phrase par appel (la nôtre).
  *VERDICT DE LAURENT, le 26/09/2026 au soir, après écoute* — mot pour mot :
  « Nan c'est pas bon. Trop de blanc… On retourne sur Kyutai… On referme le
  dossier Qwen… » → **le dossier Qwen est CLOS pour la lecture en temps réel**.
  Le livre 28 a été rebasculé vers Kyutai le soir même
  (`test_voix/_basculer_voix_qwen_vers_kyutai.py`, copie datée
  `nimm_epub.db.bak_avant_retour_kyutai_20260926_2015`, **35 personnages**) :
  **aucune voix `qwen:` ne reste dans la base**, le moteur en service est
  redevenu **Kyutai**, et côté lecteur rien n'a bougé. Le constat de l'oreille
  confirme la mesure, sans la contredire : **×0,45 le temps réel**, ça ne se
  voit pas dans un lot de quatre phrases, ça s'entend tout de suite sur un
  chapitre — la réserve du lecteur se vide et la lecture s'arrête à chaque
  phrase. *Leçon, du même genre que « déterministe contre génératif » : une
  vitesse annoncée « en lots » ne dit rien de la vitesse **phrase par phrase**,
  et c'est la nôtre.*
  *Les deux pistes, désormais **sans suite*** : (1) **envoyer quatre phrases par
  appel** — le gain mesuré chez NIMM Voix est de **×2,2**, ce qui remettrait
  Qwen juste au-dessus du temps réel, mais le lecteur devrait demander des
  groupes et récupérer quatre audios (la surbrillance par phrase existe déjà,
  c'est l'échange avec le service qui changerait) ; (2) **pré-générer** un
  chapitre dans le cache audio avant de l'écouter (mode A du mémo) — rien à
  changer au lecteur, mais ~2,2 h de calcul pour 1 h de lecture.
  *À savoir aussi* : le moteur a été essayé avec **l'environnement Python de
  l'atelier NIMM Voix** (`G:\NIMM Voix\outils\qwen3_tts\.venv`), que le lanceur
  **emprunte** — installé chez nous, il prendrait la main tout seul
  (`qwen_tts_service\.venv`). L'outil de bascule d'un livre existe dans les deux
  sens (`test_voix/_basculer_voix_kyutai_vers_qwen.py` et
  `test_voix/_basculer_voix_qwen_vers_kyutai.py`, tous deux **rapport seul par
  défaut**, copie datée de la base avant d'écrire : ils ont servi le 26/09 dans
  les deux sens) et ils couvrent **224 personnages de 17 livres**, sans une
  seule voix sans jumelle.

- [ ] **⏱️ Le chronomètre de 20 s abandonnait les phrases longues des moteurs
  lents — APPLIQUÉ le 28/09/2026, reste à écouter.** C'est la cause probable des
  « trop de blancs » de l'essai Qwen du 26/09, trouvée le 28/09 en relisant les
  mesures de `qwentts.cpp` (et non à l'oreille) : dans `frontend/app.js`,
  **seules les voix `kyutai:`** avaient droit au délai large (90 s, sous un nom
  qui ne parlait que de Kyutai) ; **toutes les autres**, dont `qwen:`,
  héritaient de `FETCH_TIMEOUT_MS = 20000`. Or un morceau de phrase peut
  atteindre `SPLIT_SEGMENT_CHARS = 450`, soit **~30 s de parole** : à ×0,45-0,51
  (mesure du 26/09, chaque phrase demandée deux fois sa durée de lecture) comme
  à ×0,8 (mesure du 28/09), la requête était **abandonnée EN PLEIN CALCUL puis
  relancée** — à l'oreille : un blanc, puis la phrase qui reprend, exactement
  ce que Laurent a entendu. *Appliqué le 28/09/2026* : `VOIX_MOTEUR_LENT =
  ['kyutai:', 'qwen:']` et `MOTEUR_LENT_TIMEOUT_MS = 90000` (l'ancien nom, qui
  ne parlait que de Kyutai, disparaît ; **aucun test ne le citait**, vérifié) —
  `node --check frontend/app.js` au vert, et **`?v=` monté à `20260928-1`** dans
  `frontend/index.html` (copie datée `index.html.bak_avant_version_cache_20260928`) :
  sans cette montée, le téléphone aurait gardé **l'ancien chronomètre de 20 s** en
  cache, et le correctif serait resté invisible — la leçon du 17/09 appliquée.
  Copies datées du 28/09 :
  `frontend/app.js.bak_avant_delai_moteur_lent_20260928`,
  `BACKLOG.md.bak_avant_delai_moteur_lent_20260928`,
  `ARCHITECTURE.md.bak_avant_delai_moteur_lent_20260928`. **À confirmer à
  l'oreille** : blancs du chronomètre et lenteur du moteur sont **deux choses
  différentes**, et c'est la première fois qu'on pourra les séparer.

- [ ] **🧬 `qwentts.cpp` (28/09/2026) : le chemin optimisé est mesuré — et la
  carte graphique n'a JAMAIS travaillé.** Le mémo de NIMM Voix
  (`MEMO_QWENTTS_CPP_28-09-2026_pour_la_session_NIMM_ePub.md`, déposé à la
  racine de l'atelier le 28/09) annonce le portage **C++/GGML** de Qwen3-TTS
  (dépôt qwentts.cpp de ServeurpersoCom, MIT ; modèle et codec Apache-2.0) : chargement
  **1,4-1,5 s**, premier son **0,51-0,53 s**, **1,2 Go de fichiers**, et il
  tourne **sur le processeur** — donc **la carte reste libre**, plus de règle
  « un seul moteur lourd à la fois » pour lui. Chiffres relus dans le journal de
  mesure (le journal de mesure de NIMM Voix du 28/09) : phrase de 125
  caractères = **10,0 s d'audio en 12,5 s → ×0,80** ; détail inédit, Talker
  2,1 s + prédicteur 4,5 s + **décodage du codec 5,5 à 9,0 s (≈45 % du temps)**.
  **La découverte** : le bloc « sur la CARTE GRAPHIQUE (CUDA) » du même journal
  affiche `[Load] Talker backend: CPU (CPU threads: 6)` — **la RTX 4060 n'a
  jamais servi** : le paquet CUDA (0.2.0, natif du 31/08) retombe **en silence**
  sur le processeur, alors que le paquet processeur (0.4.2, natif du 27/09) est
  **plus récent** que lui, et le « docteur » du paquet ne signale **aucune
  erreur**. Le mémo concluait « le GPU n'aide pas » : ce n'est pas ce que dit le
  journal, il n'a pas été **utilisé**. Les chiffres cités par Laurent (TTFT
  ~35 ms, onset ~80,9 ms, **RTF 0,108**) n'ont **pas été retrouvés** dans le
  dépôt principal (son README et sa documentation technique n'ont **aucun tableau
  de débit**) : à re-vérifier, et de toute façon ils sont mesurés sur une
  **4090**. Trois leviers, du moins cher au plus cher : (1) l'outil
  d'introspection des paramètres d'initialisation — **écrit le 28/09 par NIMM
  Voix, jamais lancé** (aucun journal ne le montre) : il indique si le moteur a
  le **droit** d'aller
  sur la carte (une valeur de « couches GPU » à 0 = tout sur le processeur,
  comme dans llama.cpp) ; (2) **sans carte** : le décodage du codec peut
  **chevaucher** la génération (des fils dédiés au décodage, une livraison par
  tranches de 2 images, et un réglage de priorité d'entame pour 18-23 ms : le
  fabricant annonce une baisse du temps de calcul de 23 à 26 %) — de quoi
  passer de ×0,80 à ≈×1,0 ; (3) **compiler nous-mêmes** (les deux scripts de
  compilation du dépôt : version CUDA, ou version Vulkan qui n'exige **pas** le
  CUDA Toolkit) — **aucun binaire
  précompilé n'existe** : le dépôt principal n'a **aucune release**, et le
  dépôt de builds tiers est **vide**. **Les trois réponses à renvoyer à NIMM
  Voix** : (a) **notre lecteur ne parle pas OpenAI** — il lit **une phrase par
  requête** (`/api/tts`), et `modules/tts.py` appelle les services en français
  (`POST /tts` avec `{"texte","voix"}` → **un WAV complet**, plus `GET /sante`
  et `/voix`) : le « streaming qui perd ~2 s en fin de génération » **ne nous
  concerne donc pas**, et ce qu'il faut est un **adaptateur** exposant ces trois
  routes par-dessus le serveur HTTP du paquet — `NIMM_QWEN_URL` (**déjà prévue**)
  permet de le brancher **sans une ligne de code** (seul détail : le bouton
  « Réparer les moteurs » viserait alors notre lanceur) ; (b) le service vit
  **chez NIMM Voix**, même machine, sur un port libre (8087 proposé) ; (c)
  **le chapitre de test, c'est le livre 28** (35 personnages `kyutai:`, jumelles
  `qwen:` prêtes, outils de bascule dans les deux sens) — **pas le livre 37**,
  dont les voix sont **12 Pocket + 1 Kyutai + 1 Kokoro + 1 Piper**, donc **sans
  aucune jumelle Qwen à basculer**. À savoir aussi : le **mode A** du mémo
  (quelques WAV) se serait écouté **hors de l'app** — le lecteur ne propose les
  voix `qwen:` que si le service répond. **Cache** (leçon du 17/09 vérifiée le
  28/09, pas supposée) : **aucun rendu Qwen du 26/09 ne peut être resservi** —
  les **31 fichiers** du cache audio datent tous du **28/09 après minuit**, donc
  d'après `VERSION_CACHE` 20. **Notre réponse écrite à NIMM Voix** vit **chez
  nous** — `test_voix/MEMO_REPONSE_qwentts_cpp_28-09-2026_pour_NIMM_Voix.md`
  (règle 3 de la passerelle : un mémo reste chez son auteur, NIMM Voix vient le
  lire ; `passerelle_NIMM_ePub\RECUS_de_NIMM_ePub\` reste vide, et **rien n'a été
  écrit chez l'autre atelier**).

  **Réponse de NIMM Voix le 28/09/2026 au soir (14h41)** — nos deux demandes
  traitées dans l'heure : (1) **la carte n'a pas le droit.** Leur outil
  d'introspection a cette fois été **lancé** (et il **écrit désormais son
  journal** — notre remarque « un outil lancé sans trace ne prouve rien » est
  reprise telle quelle) : les paramètres d'initialisation des **deux** paquets
  comptent **sept champs, les mêmes**, et **aucun** ne concerne les couches GPU.
  La bibliothèque CUDA est bien présente et chargée, le « docteur » est vert,
  mais **le repli sur le processeur est décidé par le natif, sans être exposé** :
  il n'existe donc **aucun levier Python** pour envoyer les poids sur la carte.
  Conséquence nette : la carte demanderait de **compiler** (CUDA, ou **Vulkan**
  qui n'exige pas le CUDA Toolkit) — **chantier reporté, pas décidé**, chez eux
  comme chez nous. (2) **Le levier processeur paye, mais en streaming
  seulement** : ×0,79 → **×0,99** (+25 %, soit le temps réel) avec 4 fils de codec
  + tranches de 2 images + priorité d'entame — cohérent avec les −23/−26 %
  annoncés par le paquet. **Réserve dite telle quelle** : en génération
  **complète**, aucune prise n'a battu la référence (×0,67 et ×0,50 contre
  ×0,85, avec une variance reconnue entre deux réglages voisins) → **prises
  répétées, machine au repos**, avant tout chiffre définitif. **Contrainte
  découverte** : la priorité d'entame **exige** des fils de codec **et** un flux
  de 2 ou 4 images — le moteur **refuse** au lieu de dégrader en silence.
  **La piste qui découle de nos deux lectures** : consommer le **flux** dans
  l'adaptateur et rendre un **WAV complet** — notre contrat ne bouge pas, leur
  mode le plus rapide sert, et le défaut des « 2 s perdues » disparaît. **Le
  contrat pratique leur a été renvoyé, relevé dans `main.py` et `modules/tts.py`**
  (sections 6 et 7 de notre mémo de réponse) : `/voix` n'est **jamais** appelé par
  le lecteur (diagnostic seul) ; c'est **`/sante` qui décide de tout** (`pret` à
  vrai, sinon la page considère le moteur éteint et **ne propose aucune de ses
  voix**) ; `/tts` reçoit **deux champs seulement** (`texte`, `voix`), **sans**
  contexte ni identifiant de livre — le contexte glissant est propre à Kyutai ; et
  l'adaptateur doit enregistrer les **35 identifiants** (nom du fichier de
  référence **sans** son suffixe technique), **pas 3 ou 4**, sinon l'essai sur le
  livre 28 serait tronqué. Le **mode A est définitivement écarté** (il ne
  s'écouterait pas dans l'app) : il faut bien l'adaptateur. Suite, dans l'ordre :
  **leurs prises répétées**, puis l'**adaptateur port 8087**, puis l'essai
  **dans l'app sur le livre 28**. Copies : le mémo de réponse est déposé chez
  nous sous `MEMO_REPONSE_LEVIERS_ET_GPU_28-09-2026_pour_la_session_NIMM_ePub.md`
  (instantané ; le maître reste chez NIMM Voix).

  **Le service est PRÊT (28/09/2026, 15h00) — essai 4 préparé des deux côtés.**
  Chiffre **définitif** des leviers, 3 prises par configuration, machine au
  repos : en **streaming**, ×0,66 → **×0,94** (**+42 %**, et les deux fourchettes
  **ne se chevauchent pas** : ce n'est pas du bruit) ; en **génération complète**,
  le levier **coûte ~7 %** (×0,74 → ×0,69, fourchettes séparées). Conséquence
  écrite par NIMM Voix et **validée par la mesure** : ce levier ne se justifie
  **que si l'on consomme le flux** — donc notre idée « consommer le flux dans
  l'adaptateur et rendre un WAV complet » n'est plus une intuition, c'est la
  bonne architecture. Le premier son est un peu meilleur avec le levier
  (0,588 s contre 0,634 s), mais les valeurs se recoupent : **non acquis**, dit
  tel quel. L'**adaptateur** est écrit, testé et conforme au contrat relevé chez
  nous : `/sante` renvoie `pret: true` avec **35 voix** et l'appareil
  « processeur » (chargement **2,2 s**), `/voix` les **35 identifiants** de notre
  catalogue Kyutai, `/tts` des **octets WAV** en 24 kHz mono, `/recharger` pour
  ajouter une voix sans redémarrer. **Port 8087** ; côté Laurent, un seul geste :
  `G:\NIMM Voix\DEMARRER_QWENTTS_CPP.cmd`. **Une réserve à connaître** : le
  **premier appel d'une voix** est plus lent (×0,53 puis ×0,93 — préparation de
  l'empreinte, une fois par voix) ; notre précharge l'absorbe, et le préchauffage
  des 35 empreintes au démarrage est **proposé, pas fait**.

  **Ce que nous avons fait de notre côté le 28/09 pour que l'essai tienne debout**
  (sans quoi il aurait échoué pour une raison invisible) : `main.py` lisait
  l'adresse de Qwen **en dur** (8086) — la variable `NIMM_QWEN_URL` n'était lue
  que par `modules/tts.py`, si bien que `/sante` aurait été interrogé sur 8086,
  le moteur aurait semblé **éteint** et **aucune voix `qwen:` n'aurait été
  proposée** : c'est maintenant lue **dans les deux fichiers** (+ `import os`).
  Nouveau lanceur double-clic **`test_voix/LANCER_ESSAI_QWENTTS_CPP.bat`** : il
  pose la variable sur 8087, **vérifie que le moteur de NIMM Voix répond** et
  dit quoi faire sinon, puis lance `START.bat`. **Livre 28 basculé** : 35
  personnages en `qwen:` (copie datée
  `nimm_epub.db.bak_avant_bascule_qwen_20260928_1513`), plus aucune voix Kyutai
  dans ce livre (48 Kokoro, 86 Piper, 5 Edge, 2 Pocket et le narrateur
  `kokoro:bf_alice` inchangés). **Retour arrière** : `REVENIR_A_KYUTAI.bat`, ou
  la copie datée. **Pendant l'essai** : ne pas toucher au bouton « Réparer les
  moteurs » (il viserait **notre** lanceur, pas celui de NIMM Voix). **Deux
  pièges notés par NIMM Voix** : une parenthèse dans un message `echo` d'une
  boucle `for` **casse la boucle** en batch (payé le 28/09), et la première
  phrase d'une voix est plus lente. **Licences, pour rassurer** : voix
  **CC BY 4.0** (Kyutai + CML-TTS), port **MIT**, modèle et codec **Apache-2.0**
  → l'audio produit **peut sortir** des ateliers avec attribution, contrairement
  à XTTS v2. **À savoir sur le cache** : les rendus de l'essai seront écrits sous
  le préfixe `qwen:` ; le jour où l'on remettrait l'**ancien** service
  (Transformers) derrière ce même préfixe, il faudra **monter `VERSION_CACHE`**
  — sinon l'oreille réentendrait l'essai d'aujourd'hui (leçon du 17/09).

  **Le banc d'écoute « Sadie 100 % Qwen » (28/09/2026, 15h55).** Constat de
  Laurent : « je ne vois pas les voix qui sont utilisées lors de l'écoute. Il y a
  du kokoro, du Kyutai, edge… » — **deux causes distinctes**, à ne pas confondre :
  (1) le lecteur **cache les voix d'un moteur éteint** (choix du 14/09 : on ne
  propose que des voix écoutables tout de suite), donc les 35 voix Qwen
  n'apparaissent **que moteur allumé** ; (2) un grand livre comme le 28 garde
  **48 Kokoro, 86 Piper, 5 Edge et 2 Pocket** — un livre entier ne sera jamais
  100 % Qwen sans casser un casting fait à la main. **Solution retenue** : le
  chapitre d'essai **Sadie** (livre 37) mis **entièrement en Qwen** — 15
  personnages **et** le narrateur. Outil neuf :
  **`test_voix/_basculer_tout_en_qwen.py`** (rapport seul par défaut, **livre
  obligatoire**, `--narrateur` pour forcer, `--ecrire` avec copie datée) : les
  voix Kyutai prennent leur **jumelle exacte** (Sadie garde donc **Blanche**),
  toutes les autres reçoivent une voix Qwen du **même genre**, prise parmi les
  mieux notées et **tournante** ; le genre de la base est `F`/`H`, là où les
  catalogues écrivent `F`/`M` — conversion explicite, vérifiée sur 1 271
  personnages. **Résultat vérifié en base** : **15/15 en `qwen:`**, narrateur
  `qwen:1406_1028_000009-0003` (Augustin), **14 voix distinctes**, aucun autre
  moteur. Copie datée : `nimm_epub.db.bak_avant_tout_qwen_20260928_1555` — c'est
  **le** retour arrière, puisqu'il n'existe pas d'outil « Qwen → Pocket ».
  Contrôle par `_essais/_verif_sadie_qwen.py` (lecture seule). **Leçon du jour,
  écrite pour de bon** : le **rapport seul** a attrapé un **bug de l'outil** avant
  toute écriture (une édition avait supprimé l'attribution des voix génériques :
  le rapport n'annonçait plus qu'**un** personnage sur 15) — sans le rapport, la
  bascule aurait été **partielle et muette sur 14 personnages**, et Laurent
  l'aurait découvert à l'oreille.

  **Le piège du chemin, payé le soir même (28/09/2026, ~18h45).** Laurent a lancé
  le **lecteur par `START.bat`** — son geste habituel, et c'est le bon — et a
  obtenu, phrase après phrase : « Le moteur de voix Qwen3-TTS ne repond pas
  (ConnectError) », avec le **narrateur lu par Edge (Ariane)** — c'est le repli
  automatique du front quand la voix écrite est indisponible. Diagnostic (lecture
  seule, ports + processus) : le **moteur de NIMM Voix répondait parfaitement**
  (`pret: true`, 35 voix, appareil « processeur », chargé en 1,4 s), le lecteur
  tournait sur 8081 et Kyutai sur 8082 — mais **8086 était éteint**, et le
  branchement sur 8087 n'existait **que dans le lanceur séparé**. **Un
  branchement rangé dans un deuxième fichier ne sert à rien** : le geste de
  Laurent, c'est `START.bat`. **Corrigé** : `START.bat` teste maintenant
  `http://127.0.0.1:8087/sante` **avant de lancer le lecteur** et pose
  `NIMM_QWEN_URL` dessus si le moteur répond — sinon 8086, comme avant. Le jour
  où le vrai moteur sera installé chez nous, ce bloc deviendra inutile. Copie
  datée : `START.bat.bak_avant_branchement_8087_20260928`. **Deuxième constat, à
  retenir pour le mode d'emploi** : Laurent avait lancé le moteur **trois fois**
  (15h54, 18h39, 18h40) — trois moteurs chargés, **3,2 Go chacun** (≈9,8 Go de
  RAM), dont **un seul** tient le port 8087 ; les deux autres ne servent à rien
  et peuvent ralentir la machine **pendant** l'écoute. Règle simple : **une seule
  fenêtre de moteur**.

  **Nettoyage et test de bout en bout (28/09/2026, ~19h).** Les **deux moteurs en
  trop ont été arrêtés** (≈6,5 Go de RAM rendus ; il ne reste qu'**une** instance),
  et le service a été éprouvé **pour de vrai** avec
  `_essais/_verifier_service_qwentts.py` (lecture seule côté projet) : `/sante` →
  HTTP 200, `pret` vrai, moteur « qwentts.cpp 0.6B base Q8_0 », **appareil
  « processeur », 35 voix** ; `/voix` → les **35 identifiants** ; `/tts` →
  **HTTP 200 en 9,8 s**, **153 644 octets**, **en-tête WAV valide** (premier appel
  de cette voix : l'empreinte se prépare, une fois par voix). La chaîne complète
  est donc bonne **avant** l'oreille de Laurent. **Piège découvert en nettoyant** :
  plusieurs fenêtres de moteur peuvent écouter **sur le même port** — pendant
  l'essai, le port 8087 était tenu tantôt par l'instance de 15h54, tantôt par
  celle de 18h40 : les requêtes se répartissaient donc entre des moteurs
  **frais**, chacun devant **repréparer les empreintes** des voix. Une seule
  fenêtre = un seul moteur = des empreintes préparées une seule fois.

  **L'OREILLE A PARLÉ (28/09/2026, soir) — MOTEUR VALIDÉ.** Verdict de Laurent,
  mot pour mot : « **c'est vraiment bon. Un peu long à produire la première
  phrase, mais tout s'enchaine bien ensuite, et pas d'accrocs, prosodie impec,
  on a notre moteur !** » Le dossier Qwen, refermé le 26/09 sur un « non »
  (« trop de blanc, on retourne sur Kyutai »), est donc **rouvert et validé trois
  jours plus tard**, sur le **même livre** (22/11/63) et la **même voix de
  Sadie**. Ce qui a changé en trois jours, dans l'ordre des faits : le bon chemin
  technique (portage C++/GGML, ×0,94 au lieu de ×0,45), le **chronomètre de 20 s
  corrigé**, un **banc d'écoute 100 % Qwen** (Sadie : 15 personnages + le
  narrateur), et **une seule fenêtre de moteur**. Reste **un bémol, dit par
  Laurent lui-même** : la **première phrase d'une voix est plus longue**
  (préparation de l'empreinte, une fois par voix — 9,8 s mesurés sur la phrase
  d'essai). NIMM Voix a **proposé** de préchauffer les 35 empreintes au démarrage
  (« une ligne à ajouter ») : **à décider**, avec une variante plus fine —
  préchauffer seulement les voix du **livre en cours** d'écoute. **Suite décidée
  par Laurent** : on **rapatrie le moteur chez nous** (installation + notre
  service + démarrage automatique comme Kyutai), pour que le branchement sur le
  port 8087 et le lanceur d'essai deviennent inutiles.

  **Le moteur est RAPATRIÉ chez nous (28/09/2026, le soir).** Décision de Laurent,
  dans la foulée de la validation : le moteur vit désormais **chez nous**, comme
  les autres. Ce qui a été fait, dans l'ordre : `qwentts_service/` avec son
  environnement (**Python 3.14**, paquet `realtimetts-qwen-native-cpu` 0.4.2 —
  wheel de 1 Mo, **aucune compilation, pas de PyTorch**) ; les **deux GGUF copiés
  depuis NIMM Voix** (**1 224 Mo**, donc pas de téléchargement) ; **notre
  service** `servir_qwentts_cpp.py` (environ 550 lignes, écrit d'après notre
  `servir_qwen_tts.py`, avec les trois réglages mesurés par NIMM Voix — 4 fils de
  codec, tranches de 2 images, priorité d'entame — et la **consommation du flux**
  qui rend un WAV complet) ; puis `DEMARRER_QWENTTS_CPP.bat`, `LIRE_MOI.md` et
  `ATTRIBUTION.md` (MIT + Apache-2.0 + voix CC BY 4.0). **Éprouvé tout de suite**
  (`_essais/_verifier_service_qwentts.py`) : `/sante` prêt en **2,3 s**, 35 voix,
  appareil « processeur », `/tts` → **WAV valide en 10,0 s** (première
  empreinte). **Branchement** : `MOTEURS_VOIX["qwen"]` pointe sur le nouveau
  dossier et le nouveau lanceur, avec le drapeau **`cohabite: True`** — il ne
  prend pas la carte, donc il ne remplace plus personne : le veilleur le rallume
  comme Pocket, et « libérer la carte pour l'analyse locale » n'a plus à
  l'éteindre. C'est la **suite n° 1 des six laissées par l'essai du 26/09**,
  réglée par construction. `START.bat` l'allume en même temps que Pocket, et le
  branchement provisoire sur le port 8087 a été **retiré**. **Deux tests adaptés**
  (ils décrivaient l'ancien montage) : `test_start_moteur.py` (le lanceur attendu)
  et `test_reparer_moteurs.py` (Qwen est désormais attendu en permanence, comme
  Pocket) — et le **contrôle des faits a attrapé un oubli** : le plan du dossier
  ne citait pas `qwentts_service/` (1 écart, corrigé dans la foulée). L'ancien
  service PyTorch (`qwen_tts_service/`) reste dans son dossier, marqué
  **historique**, et n'est plus branché. Copies datées :
  `START.bat.bak_avant_branchement_8087_20260928`,
  `main.py.bak_avant_url_qwen_reglable_20260928`.

- [ ] **Retour d'écoute du 28/09/2026 (soir) — moteur qwentts.cpp : le clonage
  est validé, mais la respiration après un point est trop courte.** Verdict de
  Laurent, mot pour mot : « **Les voix Kokoro ressemblent à Kokoro, pas de souci
  avec ça.** » (le clonage des 94 Kokoro est donc **acquis**) — et, pour le
  moteur : « **Pour Qwen, il a une petite retouche à faire sur les points, il
  faudrait peut-être laisser respirer après un point.** »
  **Ce n'est PAS le moteur : c'est un chiffre chez nous**, et il est trouvé le
  soir même, en lisant le code (pas à l'oreille) : entre deux phrases, le lecteur
  ajoute **0 ms** — `pauseAvant()` dans `frontend/app.js` ne met un silence que
  **quand le paragraphe change** (`PARAGRAPH_PAUSE_MS = 800`), et sinon il
  renvoie zéro. La **seule** respiration après un point est donc la marge de
  queue du rognage : `QUEUE_GARDEE_S = 0,20 s` (`modules/audio_queue.py`). Un
  point = **0,20 s** de silence, tout le temps, quel que soit le moteur.
  **Le levier est déjà là** : `pauseAvantMs` existe (`_collerWav` s'en sert pour
  les paragraphes) → il suffit de faire respirer **après une phrase qui finit par
  un point**, avec un chiffre à choisir **à l'oreille** (banc d'écoute préparé :
  `_essais/_banc_respiration.py`, 0 / 200 / 300 / 450 ms, sur trois phrases
  réelles du chapitre d'essai). **À faire dans l'ordre** : écouter le banc,
  choisir le chiffre, puis l'appliquer (et le mesurer : 0,45 s sur 1 000 phrases
  allonge une écoute de plusieurs minutes). **Ne pas toucher à
  `QUEUE_GARDEE_S`** avant d'avoir choisi : il s'applique à **toutes** les
  phrases, y compris celles qui ne finissent pas par un point.
  **Banc GÉNÉRÉ le 29/09/2026 vers 00h05** : dossier
  `_essais/_banc_respiration_20260929/` — trois phrases réelles enchaînées
  (« Oui. Je sais. » / « Du moins ici. » / « Ce serait un laser. »), **quatre
  respirations** (0 / 200 / 300 / 450 ms), sur la voix du narrateur d'essai
  (Augustin). À écouter **A → B → C → D**, puis la lettre choisie devient le
  chiffre à appliquer. *Piège payé au passage* : le service attend l'identifiant
  de voix **sans** le préfixe (`1406_1028_000009-0003`, pas
  `qwen:1406_…`) — avec le préfixe il répond **400 « voix inconnue »**, et le
  banc **semblait bloqué** alors qu'il avait simplement été refusé.

  **APPLIQUÉ le 29/09/2026 (~00h40), sur son écoute** : Laurent a choisi **200 ms**
  pour la respiration (banc 0 / 200 / 300 / 450) et **100 ms** pour le fondu
  d'entrée (banc 0 / 25 / 50 / 100 — « H_200ms_fondu100 est top ! »). Ce qui a
  changé : (1) `frontend/app.js` — nouvelle constante `SENTENCE_PAUSE_MS = 200`,
  et `pauseAvant()` qui respire au **changement de phrase** (`sentIdx`), la pause
  de paragraphe restant prioritaire : les sous-segments d'une phrase longue
  s'enchaînent comme avant ; `?v=` monté à **20260929-1** (`index.html`, sinon le
  téléphone garde l'ancien script) ; (2) `modules/audio_gain.py` —
  `FONDU_ENTREE_MS = 100` et `fondu_entree_wav()` (rampe **linéaire** de 0 à 1),
  appliquée **en dernier** dans `synthesize_qwen`, après la normalisation ;
  (3) `VERSION_CACHE` **20 → 21** : sans cette montée, les phrases déjà en cache
  auraient été resservies **sans** le fondu — la leçon du 17/09, **huitième**
  application. **Éprouvé** : `_essais/_test_fondu.py` mesure la crête avant/après
  sur une vraie phrase — les 10 premières ms passent de 0,13 % à **0,01 %**, et
  la suite est **rigoureusement identique** (40,43 % → 40,43 %) : le fondu éteint
  le tic **sans toucher à la voix**. Copies datées :
  `app.js.bak_avant_respiration_fondu_20260929`,
  `index.html.bak_avant_respiration_20260929`,
  `tts.py.bak_avant_fondu_qwen_20260929`,
  `audio_gain.py.bak_avant_fondu_20260929`,
  `tts_cache.py.bak_avant_fondu_qwen_20260929`. **Suite possible, à décider** :
  le même transitoire existe sur les **autres moteurs** (Kyutai, Pocket,
  Kokoro) — le fondu est écrit pour être réutilisé, il suffira de l'appeler dans
  leurs fonctions de synthèse, **un moteur à la fois** et après écoute.

- [ ] **Retour d'écoute du 28/09/2026 (soir) — les voix clonées.** Deux constats
  de Laurent, sur le lot d'écoute des voix Kokoro et « Découpage OK » : le
  **clonage Kokoro est bon** (« les voix Kokoro ressemblent à Kokoro ») ; et une
  **anomalie mesurée** sur `Homme002` (voir l'item des 122 voix : 8,9 s pour
  « Oui. Je sais. », 28,9 s de calcul, et le lot d'écoute qui **se bloque**
  dessus). La parole est faible (3,1 % contre 7,8 %) mais présente : c'est le
  premier suspect du côté des **textes de référence Whisper** de cette famille,
  comme NIMM Voix l'avait annoncé.
  **Précision mesurée le 29/09/2026** : la **même phrase courte** (« Oui. Je
  sais. ») dure **1,04 s** avec la voix du narrateur (Augustin, famille Kyutai)
  → **la phrase courte n'est donc PAS en cause : c'est bien la voix `Homme002`
  qui dérive.** Deux voix de la même famille, deux comportements opposés : voilà
  un cas net à remonter à NIMM Voix.

- [ ] **Rapatrier les 122 voix clonées par NIMM Voix — 94 Kokoro + 28
  « Découpage OK »** (28/09/2026, fin de soirée). Leur service expose désormais
  **157 voix** en trois familles ; **les 35 Kyutai sont identiques aux nôtres**
  (rien à faire), mais les **94 Kokoro** et les **28 « Découpage OK »** (nos 28
  références Pocket) vivent **chez eux**. Vérifié le 28/09 au soir : leur dossier
  de voix contient **28 WAV** dans la famille « Découpage OK » et **94 WAV** dans
  la famille Kokoro. **Ce qu'il y a à faire, dans l'ordre** :
  (1) **copier leurs extraits chez nous** — notre service lit
  `qwen_tts_service\voix\` (dossier **partagé** avec l'ancien service) : soit on
  y ajoute les 122 fichiers, soit on donne à `qwentts_service` **son propre
  dossier** et on y déplace les 35 — **à trancher**, et **sans rien supprimer**
  avant d'avoir vérifié ; (2) **découpler `QWEN_VOICES`** : il est aujourd'hui
  **construit depuis `KYUTAI_VOICES`**, ce qui était juste tant que le catalogue
  Qwen était fait des 35 mêmes extraits ; il devra devenir une **liste à lui**
  ou être **généré depuis le dossier des voix** — le modèle existe déjà pour
  NeuTTS (`_generer_catalogue_neutts.py`) ; (3) **annoter** les nouvelles voix
  (**genre + étoiles**), sans quoi elles restent **hors du casting automatique**
  (comme toute voix sans note) — et pour les Kokoro, **nos notes d'écoute
  existent déjà** (`data/annotations_voix.json`, mêmes identifiants `ff_romane`,
  `af_heart`…) : c'est un **report** à faire, pas une écoute à refaire ; (4) à
  savoir pour l'oreille : les textes de la famille « Découpage OK » viennent de
  **Whisper** et portent des fautes (« trois males pharaon » au lieu de
  « trois-mâts le Pharaon ») — NIMM Voix dit que c'est **la première chose à
  regarder** si une voix de cette famille sonne moins bien (c'est le mode ICL qui
  lit ce texte). **Attention aux doublons** : la famille « Découpage OK » = les 28
  **références Pocket**, donc les **mêmes voix que `pocket:` sur un autre moteur**
  (mêmes noms : `Femme001`, `Homme004`…) — un doublon de catalogue assumé, pas un
  doublon de fichier. **Rien de tout cela n'est urgent** : le moteur tourne avec
  ses 35 voix, et c'est Laurent qui décide quand on élargit.

  **FAIT LE 28/09/2026 AU SOIR (23h30) — et plus simple que prévu.** Ce qui a été
  fait : (1) les **122 extraits copiés** dans `qwen_tts_service\voix\` (le dossier
  que le moteur scanne) — **157 WAV, 83 Mo** au total, rien de renommé ;
  (2) les **textes fusionnés** dans `references.csv` (**122 lignes ajoutées** :
  94 + 28, aucun doublon, aucune ligne écrasée ; copie datée
  `references.csv.bak_avant_157_voix_20260928_2323`) — leurs deux CSV ont
  **exactement** notre format (`fichier;texte;duree;hauteur;source`) ;
  (3) **notre service accepte désormais les DEUX conventions de nom** de fichier
  (`..._enhanced_reference.wav`, les nôtres, et `..._reference.wav`, ceux de NIMM
  Voix) : sans cela les identifiants auraient porté le suffixe, et le catalogue
  n'aurait reconnu aucune des 122 voix ;
  (4) **`QWEN_VOICES` découplé** : construit maintenant depuis les **trois**
  catalogues (Kyutai + Kokoro + Pocket) → **157 voix**, mêmes prénoms, mêmes
  genres, mêmes étoiles, région « (Qwen) ». **Conséquence heureuse : l'étape
  « reporter les annotations » devient INUTILE** — le catalogue reprend
  directement les fiches sources, donc « on ne nomme jamais une voix au hasard »
  est respecté **par construction** ;
  (5) **piège attrapé** : le catalogue ne peut pas vivre dans la section Qwen du
  fichier — il reprend `POCKET_VOICES`, défini **plus bas** → `NameError`
  immédiat. Il est construit **après** les trois catalogues, avec un renvoi à sa
  place « logique » pour que personne ne le redéplace ;
  (6) **protection git** : `qwen_tts_service/voix/` n'était **pas** ignoré
  (83 Mo auraient pu partir dans un commit) — règle ajoutée et vérifiée.
  **Vérifié** : moteur « prêt en 6,7 s, **157 voix** », catalogue à **157** avec
  **0 extrait absent** (`_essais/_test_catalogue_qwen.py`), suite complète
  **TOUT EST OK**, faits **0 écart**, audit **84**. Outils neufs (lecture seule) :
  `_essais/_etat_157_voix.py`, `_essais/_test_catalogue_qwen.py`,
  `_essais/_fusionner_textes_qwen.py`, `_essais/_ecoute_qwen_157.py`.

  **PREMIÈRE ANOMALIE D'OREILLE, trouvée par le lot d'écoute du soir** : la voix
  **`Homme002`** (famille « Découpage OK » = nos références Pocket) rend la phrase
  courte « Oui. Je sais. » en **8,9 s**, là où `Femme001` la rend en **1,5 s** et
  Kokoro en **2,1 s** — avec **28,9 s de calcul** (×0,31) au lieu de ×0,89. Le
  niveau de parole est faible (3,1 % contre 7,8 %) mais **ce n'est pas du
  silence** : le moteur **dérive** sur cette voix. C'est exactement
  l'avertissement de NIMM Voix (les textes de cette famille viennent de
  **Whisper** et portent des fautes) : **la première chose à regarder est le
  texte de référence** de `Homme002_reference.wav`. À confirmer à l'oreille, puis
  à remonter à NIMM Voix (ils ont proposé de relire ces textes).

  **CONFIRMÉ le 29/09/2026, cette fois AVEC LA PREUVE** (gargouillis entendu par
  Laurent en changeant la voix de **Lord_ivrogne**, livre 35, voix
  `homme_aigu_6877654` — prénom au catalogue **Aubin**, 3 étoiles) : le journal du
  moteur affiche **163,84 s d'audio pour une réplique de 8 jetons**. Or 163,84 s
  = **2048 frames ÷ 12,5 Hz**, soit **exactement le plafond de frames** du moteur :
  il ne s'est jamais arrêté (aucun EOS). **La preuve écrite est dans
  `qwen_tts_service/voix/references.csv`** : le texte de `homme_aigu_6877654`
  porte « …signala le **trois mâles pharaon**… » pour « le **trois-mâts** le
  Pharaon ». Deux voix touchées le même jour : **Arthur** (`Homme87976454321`,
  qu'**aucun personnage** n'utilise) et **Aubin** (8 phrases). **Le défaut est
  INTERMITTENT** — Aubin a rendu 1,68 s sur « Oui, je suis là. » au banc : c'est
  un tirage aléatoire du moteur, donc deux phrases ne prouvent pas qu'une voix est
  saine.
  **Deux remèdes, dans cet ordre** : (1) un **garde-fou de dérive** dans
  `qwentts_service/servir_qwentts_cpp.py`, sur le modèle de NeuTTS
  (`duree_max_derivee` : 3× la durée plausible + 1 s, plancher 3 s) — le service
  ne connaissait que le garde-fou « phrase VIDE », **pas la dérive**.
  **✅ FAIT le 29/09/2026** : le service **relance** une phrase dérivée (c'est un
  tirage aléatoire, la génération suivante est souvent juste) et ne la **rogne**
  qu'après les deux reprises. Copie datée
  `qwentts_service/servir_qwentts_cpp.py.bak_avant_garde_fou_derive_20260929` ;
  test **à froid** `test_voix/test_garde_fou_derive_qwentts.py` (faux moteur,
  aucun modèle chargé) ; documenté dans `ARCHITECTURE.md` et dans le mode
  d'emploi du moteur. **Il s'active au RÉDEMARRAGE du service** : le processus en
  mémoire garde l'ancien code ;
  **CE QUE LE BANC A TROUVÉ (même jour, 78 voix sur 157)** : **deux** voix
  dérapent franchement — **`Homme002`** (l'anomalie ci-dessus, texte
  **transcrit** : « Le château des seigneurs d'Albray… ») et **`af_nicole`**,
  dont le texte est pourtant celui de **l'atelier** (« Le soleil se couchait… »).
  C'est l'information la plus utile de la journée : **le texte fautif n'est pas
  la seule cause** — le moteur dérape aussi avec un texte juste — donc le
  garde-fou est **indispensable même pour les voix saines**. WAV à écouter :
  `test_voix/sortie_banc_voix_qwen/` (ignorés par Git, vérifié) ;
  (2) **corriger le texte de référence** (🅰️ gratuit, sans perte de timbre) ou, à
  défaut, **régénérer la référence sur un texte idéal écrit par nous** (🅱️ idée de
  Laurent : « comme pour les polices de caractères » — mais c'est une copie de
  copie, le timbre est à re-mesurer).
  *Outil du constat* : `test_voix/_banc_qualite_voix_qwen.py` +
  `LANCER_BANC_VOIX_QWEN.bat` (157 voix, 20-40 min, WAV fautifs dans
  `test_voix/sortie_banc_voix_qwen/`).

  **L'IDÉE DE LAURENT (29/09/2026) — une phrase de référence « pangramme de
  phonèmes »** : « comme pour les polices de caractères, où l'on a tous les
  caractères pour voir toutes les lettres » → une phrase d'extrait qui contient
  **tous les phonèmes du français**, pour enrichir ce que le clonage apprend de la
  voix. *Précision honnête* : le clonage ICL **n'entraîne pas** le modèle (il ne
  s'en souvient pas après la génération) — une phrase plus riche enrichit donc
  **l'exemple** donné à cette génération, pas le modèle. L'effet est
  **plausible mais NON mesuré** : à tester par **écoute comparative** (2-3 voix,
  deux extraits : phrase actuelle contre phrase riche), et seulement si le besoin
  se confirme — Laurent dit lui-même que **rien ne le choque** dans les clones
  Kokoro aujourd'hui.
  *Mesure du 29/09* (outil `_analyser_references_qwen.py`, racine, lecture seule) :
  - **94 voix** ont un texte **écrit par l'atelier** (84 « Kokoro niMM » + 10
    « accent allemand » — **une seule phrase pour toutes**) ; **63 voix** ont un
    texte **transcrit** (63 textes distincts) : c'est là que sont les fautes ;
  - la phrase de contrôle actuelle : « Le soleil se couchait derrière les collines
    et la vieille cloche de l'église sonnait doucement… » — aucun nom propre,
    aucun chiffre, donc aucun piège de phonémisation connu ;
  - **20 extraits sur 157 ont un bord sale** (> 0,2 s de silence) : `af_kore`
    **1,04 s en queue**, `am_puck` 0,98 s, puis `am_onyx`, `af_nova`, `af_alloy`,
    `jf_gongitsune`, `im_nicola`… Un bord se **rogne sans re-cloner**, donc **sans
    perdre le timbre** : c'est le geste le moins cher des trois.
  **✅ BORDS ROGNÉS le 29/09/2026 au soir** (choix de Laurent : « les 20 extraits aux bords
  sales »). Outil `test_voix/_rogner_bords_extraits.py` (rapport seul par défaut, `--ecrire`) ;
  règle : **silence de bord > 0,20 s → on n'en garde que 0,05 s** (marge pour ne pas mordre sur
  l'attaque du premier mot). **20 extraits rognés ET recontrôlés** (il ne reste **0 bord sale**
  sur 157), copies d'origine dans `qwen_tts_service/voix/_bords_avant_20260929_1511/`.
  *Ce que ça change, et c'est important* : **7 des 20 extraits sont très utilisés** — même
  extrait, même texte — donc le rendu change pour plusieurs milliers de phrases (Albert de
  Morcerf ≈ 2 500, Ada Veen ≈ 2 000, Villefort ≈ 750, Mercédès ≈ 500). `VERSION_CACHE`
  **21 → 22** (copie datée `modules/tts_cache.py.bak_avant_version_22_20260929`), puis **moteur
  et lecteur redémarrés** : sans cela le cache aurait resservi l'ancien rendu (neuvième
  application de la leçon du 17/09/2026).
  *Pourquoi ça devrait être mieux* : le clonage ICL **aligne l'audio de référence sur son
  texte** ; un extrait qui commence par 0,3 s de silence et finit par 1,04 s est **désaligné**
  par rapport à ce que son texte dit — exactement le genre d'incohérence qui fait baver un
  clonage. *Contrôle après coup* : la voix d'**Edmond** (Albert de Morcerf) rend une **médiane
  de 8,50 %** (la cible exacte) avec **0,49 dB** d'écart entre ses phrases — le plus régulier
  mesuré jusqu'ici. **Arbitrage final : l'oreille de Laurent** sur un chapitre du livre 15.
  *Sont concernés UNIQUEMENT les extraits de référence des voix Qwen* (`qwen_tts_service/voix/`) :
  les bords des autres moteurs, eux, sont rognés à la lecture (Edge, XTTS, NeuTTS, Kyutai).
  **✅ TEXTES CORRIGÉS le 29/09/2026 (soirée)** (choix de Laurent, juste après les bords). Sur
  les 157 textes de `references.csv`, **63** sont des transcriptions automatiques (35 extraits
  historiques + 28 « Découpage OK ») ; les 94 autres ont été **écrits par l'atelier**, donc
  justes. Outil `test_voix/_corriger_textes_references.py` : le **modèle LOCAL (Ollama,
  gratuit)** retrouve le texte exact des classiques. *La mesure qui a décidé de la méthode*
  (`_test_consignes.py`, trois variantes sur le texte d'Aubin) : une consigne **sans exemple**
  ne corrige **rien** (le modèle laisse passer « trois males pharaon » — il n'a changé que
  « le » en « les ») ; la même consigne **avec un exemple** trouve la bonne correction en
  **2 s**, et le raisonnement (`think`) corrige aussi mais coûte **19 s**. La consigne donne
  donc l'exemple, et la correction est immédiate.
  **Résultat** : **17 des 63** textes avaient besoin d'une correction (1,9 % à 12,5 % des mots),
  dont « le **trois mâles** pharaon » → « le **trois-mats le Pharaon** » (la voix d'**Aubin**,
  celle du gargouillis !), « Lautréamand » → « **Lautréamont** », « vertébreux » →
  « **vertébrés** », « cacter » → « **parler** », « Trois-Mas » → « Trois-Mats ».
  **Aucun garde-fou déclenché** (aucune réécriture), et **6 corrections douteuses ÉCARTÉES**
  (liste `EXCLUS` dans l'outil : « clôt » → « clôte », « champs » → « chars », « des » → « de »,
  et des corrections de guillemets sans effet sur l'audio) — **mieux vaut un texte imparfait
  qu'un texte faux**, puisque le modèle aligne l'audio sur ce qu'il lit.
  Copie : `qwen_tts_service/voix/references.bak_avant_textes_corriges_20260929_1553.csv` ;
  écriture **relue après coup** (57 sur 57 identiques). `VERSION_CACHE` **22 → 23**, moteur et
  lecteur redémarrés.
  *Un bug attrapé en le faisant* : la copie de sauvegarde échouait en **`PermissionError`**
  (« utilisé par un autre processus ») — ce n'était **pas** un verrou externe, c'était **le
  script lui-même** : `Path.with_suffix('.csv')` remplace tout ce qui suit le **premier point**
  du nom, donc la destination redevenait `references.csv` et la copie se faisait **sur
  elle-même**. Le fichier n'a jamais été touché (l'erreur tombait avant l'écriture), mais la
  leçon reste : quand un message d'erreur accuse « un autre processus », il faut aussi se
  demander si ce n'est pas **soi-même**.
  *Ordre retenu* : d'abord le **garde-fou de dérive** (il protège à chaque
  phrase), puis **rogner les bords** des 20 extraits, puis **corriger les 63
  textes transcrits** ; refaire des voix dans NIMM Voix **seulement** si un
  timbre est sale, ou si l'essai de phrase riche se révèle concluant à l'oreille.

- [ ] **Les six suites laissées par l'essai Qwen** (26/09/2026, toutes
  relevées en chemin — aucun n'est urgent, mais aucun ne doit être oublié).
  1. **« Libérer la carte pour l'analyse locale » ne connaît que Kyutai** :
     `_liberer_la_carte_pour_analyse_locale()` (`main.py`) éteint **Kyutai**
     nommément avant un re-cast IA en local, et le rallume après. Avec Qwen
     comme moteur retenu, elle ne trouve rien à éteindre et l'analyse locale
     se lance avec ses ~3,8 Go encore occupés (effet mesuré ailleurs : Ollama
     bascule sur le processeur, 11,8 min au lieu de secondes). À généraliser au
     **moteur lourd retenu** (`_moteur_lourd_retenu()`), en mettant à jour
     `test_voix/test_gestion_kyutai.py`, qui appelle ces deux fonctions.
     **Pas urgent depuis le 26/09** : Qwen est endormi et **Kyutai est le seul
     moteur lourd en service**, donc le comportement actuel est juste — c'est le
     jour où le dossier rouvrira qu'il faudra le faire ;
  2. **l'environnement Python du moteur est emprunté** à l'atelier NIMM Voix
     (`G:\NIMM Voix\outils\qwen3_tts\.venv`, décidé le 26/09 pour pouvoir
     essayer sans installer 2,5 Go) : le lanceur cherche **d'abord**
     `qwen_tts_service\.venv`, donc l'installation propre prendra la main sans
     rien changer au code — mais elle reste à faire, sinon le moteur tombe si
     NIMM Voix déplace son dossier ;
  3. **l'icône 👥 du moteur** (choisie seule le 26/09 : « les jumeaux ») et le
     bouton « Voix de personnages » sont à **voir de ses yeux** dans la page :
     `test_bascule_moteur.py` et le contrôle des faits sont au vert, mais
     Laurent n'a pas encore vu le bouton avec **huit** moteurs ;
  4. **l'essai « un chapitre entier dans le lecteur » : FAIT, PUIS DÉFAIT** (26/09
     au soir). Le livre **28 (22/11/63)** a été basculé (35 personnages sur 176 :
     les 86 Piper, 48 Kokoro, 5 Edge et 2 Pocket gardaient leur moteur, et le
     narrateur restait `kokoro:bf_alice`), écouté par Laurent, puis **rebasculé
     vers Kyutai** le soir même — verdict : trop de blancs (voir plus haut) ;
  5. **l'échange par lots de quatre phrases** n'est qu'une piste chiffrée
     (×2,2 chez NIMM Voix) : il demanderait une route qui rend **quatre**
     audios pour quatre phrases — à mesurer avant de s'engager, comme
     toujours. **Non poursuivi** après le verdict du 26/09 : le gain restait à
     prouver, pour un moteur dont la lecture en direct ne tient déjà pas ;
  6. **que faire des restes de Qwen ? — TRANCHÉ le 26/09/2026 au soir : on le
     laisse tel quel, endormi.** Décision de Laurent : « ça ne gêne rien, et la
     piste des lots de 4 phrases pourrait le réveiller un jour ». État exact, à
     savoir (vérifié dans le code et la page) : **aucun livre ne l'utilise**,
     `START.bat` ne l'allume que si `data\moteur_voix.txt` dit `qwen` (il dit
     `kyutai`), ses voix ne sont proposées que si son service tourne, et **la
     page n'offre aucun geste pour changer de moteur** (le bouton « Relancer les
     moteurs » ne rallume que les moteurs **attendus** : Pocket et le moteur
     retenu). Seule trace visible : la petite fenêtre « Réparer les moteurs »
     liste `Qwen3-TTS` comme éteint — c'est exact, et c'est tout. Ce qui reste en
     place, si le dossier rouvre un jour : le service (`qwen_tts_service/`), ses
     35 extraits (10,7 Mo), son entrée dans `MOTEURS_VOIX` et `FAMILLES_VOIX`
     (icône 👥), sa branche `qwen:` dans `tts.py` et `main.py`, et les deux outils
     de bascule de voix. Les documents disent donc **huit moteurs** ; sept sont en
     service.

- [ ] **Kyutai : les 228 voix CC0 et les accents par voix étrangère** (pistes
  ouvertes le 12/09/2026, **écoutées le même jour** par Laurent).
  (1) **228 voix CC0** (`voice-donations`, langue non déclarée) : les 2
  premières écoutées ne conviennent pas (« non », dont une « voix caverne »)
  → aucun signe de voix française cachée de ce côté pour l'instant ; d'autres
  échantillons pourront être écoutés un jour (licence **CC0** = la plus libre
  de la banque).
  **⏳ LOT D'ÉCOUTE PRÊT (14/09/2026) — en attente de Laurent.** Un outil
  dédié a été écrit pour répondre à la seule vraie inconnue (**quelle langue,
  quel accent ?**) : `kyutai_service\_ecouter_voix_cc0.py` télécharge un
  **échantillon aléatoire reproductible** (graine fixe) des enregistrements
  CC0 et les fait écouter **tels quels, sans aucun moteur** — c'est
  l'enregistrement d'origine, pas une synthèse. Lot du jour : **30 voix**
  (18,3 Mo, **5 minutes d'écoute**) dans
  `kyutai_service\sortie_ecoute_cc0\`, fichiers **numérotés `voix01_` à
  `voix30_`** pour l'ordre d'écoute, avec un `index_ecoute.txt` à annoter
  (langue / accent / à garder). Les 2 voix déjà jugées (0a67, 1410) sont
  écartées. *Premier indice à l'œil nu* : sur ces 30 tirées au hasard,
  **aucun nom n'évoque le français**, alors que deux annoncent explicitement
  leur accent (`english_with_german_accent`, `Vinith___English_India`) et que
  plusieurs sont manifestement d'origine indienne, arabe ou hispanique.
  *Rappel de licence* : la **source** est CC0 (la plus libre), mais si ces
  voix servent de modèle de **clonage à XTTS v2**, l'audio produit reste sous
  licence **non commerciale** (CPML) — pour une banque partageable, c'est
  **Kyutai** (CC BY 4.0) qu'il faudrait, comme en septembre 2026.
  **✅ VERDICT DE LAURENT (écouté le 14/09/2026) : RIEN D'EXPLOITABLE.** Sur
  les 30 voix du lot : **~90 % d'anglais**, **un peu d'espagnol**, et **une
  seule voix française** — dont l'enregistrement ressemble au captage d'une
  **conférence** (« texte louche », donc qualité d'origine douteuse). Aucun
  timbre à retenir. La piste `voice-donations` est donc **close** : ce n'est
  pas un vivier de voix françaises, et ses origines sont trop hétérogènes
  pour un usage de narration. Le script d'écoute reste disponible si un jour
  on veut interroger une autre famille de la banque.
  Autres tirages possibles : `--nombre 12`, `--graine 1` (tirage différent).
  (2) **Accents — verdict positif** : les 2 voix anglaises **VCTK** (CC BY)
  donnent un « accent anglais **léger** » jugé bon, et une voix **Ears**
  (CC BY-NC → usage privé) est retenue malgré un « accent hésitant
  indéfinissable ». Décision de Laurent : ces voix **ne rentrent pas dans le
  pool automatique** — elles s'assignent **à la main**.
  **Décision du 12/09/2026 : on n'ajoute RIEN au lecteur pour l'instant** —
  les essais restent dans `kyutai_service/voix_autres/` (hors Git, hors
  menus) et la piste sera réexaminée plus tard. Pour la reprendre : relancer
  `_tester_voix_etrangeres.py` (moteur allumé), écouter, puis — si le besoin
  se confirme — ajouter les voix retenues au catalogue du lecteur (genre +
  drapeau + nom, hors pool). Essais et `index_ecoute.txt` annoté conservés
  dans `kyutai_service/sortie_ecoute_etrangeres/`.

- [ ] **Écouter d'autres voix VCTK (anglaises) pour les accents** (idée de
  Laurent, 12/09/2026 — à faire une prochaine session). Les **2 premières**
  voix VCTK (accent anglais léger) ont été retenues, mais la famille en compte
  **106** : en écouter un lot permettrait de trouver d'autres registres
  (grave/aigu, homme/femme) et d'autres qualités d'accent, toujours pour les
  personnages étrangers — à assigner **à la main**, hors pool automatique.
  Outil prêt : `kyutai_service/_tester_voix_etrangeres.py --familles vctk
  --par-famille 10` (moteur allumé ; sortie dans `sortie_ecoute_etrangeres/`,
  avec index à annoter). Licence **CC BY 4.0** (partageable).

- [ ] **Réécouter et ajuster les notes « stars » Kokoro** au fil de l'usage
  (elles sont indicatives) — utile car le pool automatique du casting pioche
  par note décroissante.

- [ ] **XTTS : retours d'écoute de Laurent (une heure du Comte de
  Monte-Cristo, 15/09/2026)** — deux constats, chiffrés à l'atelier le même
  jour, *en attente de décision*.
  **(1) « Changements de rythme » sur les successions de petites phrases**
  (échanges courts entre deux interlocuteurs) ; Laurent soupçonnait le
  préchargement du lecteur. **La mesure dément : ce n'est pas le débit du
  moteur.** Nouvel outil `xtts_service/_mesurer_debit_xtts.py` (mesure sur le
  moteur allumé, RTX 4060) : répliques courtes **0,47 s de calcul pour 1,4 s
  d'audio** (facteur 0,32) et phrase longue **4,78 s pour 15,7 s** (facteur
  0,30) → le moteur produit **environ 3 fois plus vite que la lecture**, et le
  coût est **proportionnel à la durée** (rapport longue/courte = 1,0 : aucun
  coût fixe par phrase qui pénaliserait les dialogues). **Élargir la fenêtre de
  préchargement ne changerait donc rien** : la file n'est pas vide par manque
  de débit. Ce qu'il reste à regarder, ce sont les **intervalles** entre les
  phrases : un silence de queue **variable** (0,54 à 0,91 s) donne un
  espacement irrégulier d'une réplique à l'autre — auquel s'ajoute la **pause
  de 300 ms** appliquée à chaque changement de paragraphe
  (`PARAGRAPH_PAUSE_MS`, `frontend/app.js`), donc **à chaque réplique** dans un
  dialogue. Voir le constat (2).
  **(2) Les points marquent une pause plus longue qu'avec Kokoro ou Edge**, et
  il reste **quelques sons étranges** (respirations, artefacts) en fin de
  phrase ; Laurent propose de **couper net après le point**, ou du moins plus
  tôt qu'aujourd'hui. Mesure : nouvel outil
  `xtts_service/_mesurer_bords_xtts.py` (sans moteur, sur les 19 WAV du lot
  d'écoute) → **silence de queue moyen 0,59 s (0,54 à 0,91 s)**, silence de
  tête négligeable (0,00 à 0,02 s), et des **pauses internes de 0,30 à 0,35 s**
  un peu partout. Rappel : Edge est **déjà rogné** (`modules/audio_trim.py`,
  0,25 s de queue) mais **XTTS ne l'est pas** — c'est exactement l'item
  « XTTS : rogner les silences de bord » ci-dessus, **remis sur la table par
  cette écoute**.
  *Décisions possibles* — **✅ DÉCISION DE LAURENT le 15/09/2026 : les DEUX
  remèdes, faits le jour même.**
  **(1) Rognage** du silence de queue XTTS à **0,25 s** (même marge qu'Edge),
  dans `servir_xtts.py` : constante `SILENCE_QUEUE_S`, fonction `rogner_queue()`
  appelée à la fin de `generer_wav()`. En numpy (déjà utilisé là-bas), aucune
  dépendance ajoutée ; la **parole n'est jamais touchée** ; en cas de doute
  (audio vide, silence total, erreur) l'audio est renvoyé tel quel.
  **(2) Pause entre paragraphes supprimée** : `PARAGRAPH_PAUSE_MS`
  (`frontend/app.js`) passe de **300 ms à 0** — dans un dialogue, chaque
  réplique est un paragraphe, la pause s'ajoutait donc à chaque échange.
  Remettre 300 la rétablit.
  *Vérification faite* : `test_voix/test_rogner_queue_xtts.py` (14 contrôles,
  **sans moteur** : queue d'origine 0,54 / 0,60 / 0,91 / 2,00 s → 0,25 s ;
  parole intacte avant le dernier son ; rien de rallongé ; aucun plantage) et
  mesure sur les **19 vrais WAV du lot** via la nouvelle option
  `_mesurer_bords_xtts.py --rogner` : queue **0,54-0,91 s → 0,26 s partout**
  (0,25 s + arrondi du bloc d'analyse de 20 ms). `node --check` OK sur
  `app.js`.
  ⚠ Deux points pour l'écoute de Laurent : **fermer puis relancer la fenêtre du
  moteur XTTS** (le service allumé tourne encore avec l'ancien code en
  mémoire), et écouter un passage **pas encore lu** (les phrases déjà écoutées
  gardent l'ancien son, elles sont dans le cache du lecteur).
  *À savoir* : le rognage se ferait **dans le service** (`servir_xtts.py`, en
  numpy, comme prévu dans l'item ci-dessus), jamais dans `modules/tts.py` qui
  est partagé par tous les moteurs ; et il **change la clé du cache audio**
  côté lecteur — les phrases déjà lues gardent l'ancien rendu jusqu'à purge de
  `data/tts_cache/`.

- [ ] **XTTS : défauts résiduels entendus le 15/09/2026** (après le
  remède sur les guillemets, donc à reprendre séparément). Tous se situent aux
  **extrémités** des phrases : (1) **attaque du premier mot** — « sourezet »
  pour « Vous êtes sûr » (01), voix **aiguë en début de phrase** (03, 07, 08) ;
  (2) **respiration / inspiration en fin de phrase** (04, 05, 06) ;
  (3) **mot mangé** dans une incise courte : « Il arriva [en]fin » (09), où le
  remède remplace le tiret par une **virgule** — or le tiret d'incise **tel
  quel** n'a jamais été écouté : à tester (garder le tiret est peut-être mieux
  que la virgule, le défaut « êteêtes » ne concernait que le tiret EN TÊTE).
  ⚠ **Une partie de ces défauts est aléatoire** : 01 et 02 reçoivent
  **exactement le même texte** (le service retire les guillemets de 01) et
  pourtant 01 a un défaut d'attaque que 02 n'a pas — le moteur n'est pas
  parfaitement répétable. Conséquence : ne pas chercher à corriger un fichier
  précis, et ne pas confondre un défaut du code avec du bruit de génération.
  **Reprise du 16/09/2026 — banc d'écoute prêt.** Depuis ce constat, deux
  correctifs sont passés (bornage anti-babil + coupure du résidu après un
  silence) : l'état réel n'est donc plus celui du 15/09. Un **banc d'écoute**
  régénère les cas pièges **avec le code d'aujourd'hui**, sur **deux voix**
  contrastées (une aiguë vive, une grave posée) :
      python test_voix/_banc_ecoute_xtts.py      (moteur XTTS allumé)
  Il écrit `test_voix/ecoute_xtts_<date>/` avec les WAV numérotés, un
  `index.txt` (phrase + ce qu'on cherche à entendre) et un lanceur
  `ECOUTER_LE_LOT.cmd` en double-clic. Les cas : **A** attaque après retrait
  des guillemets, **B** incise avec tiret (remplacé par une virgule),
  **C** tiret cadratin en tête, **D** `Non.` (ultra-court), **E** fin de phrase.
  *Mesures du 16/09/2026* (à confronter à l'écoute) : **A** : 0,89 s propre avec
  Yvette, mais **2,23 s et 5 segments** avec Augustin ; **C** : **résidu de
  0,86 à 0,94 s** pour les deux voix (au-dessus du seuil de coupure de
  0,35 s, donc conservé) ; **D** : propre avec Yvette, **4 segments** avec
  Augustin ; **E** : 4,59 s avec Augustin (un peu long). **En attente** : le
  verdict de Laurent sur les 10 fichiers — c'est lui qui décide quels cas
  méritent un remède (le tiret d'incise conservé est la piste la plus simple).
  *Banc régénéré le même jour après redémarrage du service* (donc avec les deux
  correctifs actifs) : le gain est net — **A** avec Augustin passe de 2,23 s /
  5 segments à **0,93 s / 1 segment**, **D** de 0,79 s à **0,53 s**, **E** de
  4,59 s à **3,25 s**, et le résidu du **C** disparaît avec Augustin.
  Restent deux résidus de **~0,8 s** (C avec Yvette, B avec Augustin), au-dessus
  du seuil de coupure : à juger à l'oreille. *Rappel* : le moteur est
  stochastique, deux tirages de la même phrase ne donnent pas le même résultat.
  *Lanceur créé pour Laurent* : `test_voix/LANCER_BANC_ECOUTE_XTTS.bat`
  (double-clic ; il vérifie que le moteur XTTS est allumé).
  **Défaut supplémentaire trouvé le 16/09/2026 — le moteur PRONONCE le point
  final.** Écoute de Laurent sur `B_incise_dp_femme003.wav` : « la voix lit
  *point* à la fin de sa phrase : … au pied de la tour **[point]**, quasiment
  pas de pause entre "tour" et "point" ». C'est le même travers que pour les
  guillemets (XTTS ne sait pas *ignorer* la ponctuation, il essaie de la
  prononcer) — et c'est **intermittent** (moteur stochastique).
  *Comparaison A/B préparée* : `test_voix/_banc_point_final.py` envoie la même
  phrase **avec** puis **sans** son point final, 3 fois chacune, sur deux fins
  de phrase (12 fichiers dans `test_voix/point_final_<date>/`). **A** = avec le
  point (ce que le lecteur envoie aujourd'hui), **B** = sans. *Mesures du
  16/09/2026* : un tirage **A** (3ᵉ répétition de la phrase du constat) part en
  **2,20 s** de résidu — le cas à écouter — tandis que la plupart des autres
  tirages sont propres des deux côtés, ce qui confirme l'aspect aléatoire.
  *Décision attendue* : si les **B** disent la phrase sans « point » **et**
  gardent une vraie fin de phrase (pas d'intonation montée, pas de mot coupé),
  alors on retire le **point final** dans `nettoyer_pour_xtts()` (une ligne,
  avec un test) — les `?` et `!` sont conservés, ils portent l'intonation.
  *Premier verdict de Laurent (banc A/B)* : **aucun « point » prononcé** dans
  les 12 fichiers (donc Yvette ne le fait pas toujours : c'est bien
  intermittent). Mais il a repéré autre chose, plus fin : la **prosodie**.
  Sur `accuse_r1_A_avec_point` la voix « descend partout » (plate) alors que
  `accuse_r1_B_sans_point` **bouge** (montées sur « enfin », « marche »).
  *Test à l'aveugle pour trancher* (`test_voix/_banc_aveugle_point_final.py`,
  12 échantillons mélangés, 6 avec le point, 6 sans, correspondance cachée) :
  classement de Laurent — **vivants** = 01, 03, 05, 07, 08, 10 ;
  **plats** = 02, 04, 06, 09, 11, 12.
  *Croisement* : **sans le point → 4 vivants sur 6**, **avec le point →
  2 sur 6**. Tendance en faveur du retrait, mais **insuffisante pour conclure**
  (à 6 contre 6, un 4-2 peut venir du hasard). *Analyse plus parlante* : en
  regroupant par PHRASE, la phrase du constat est jugée vivante 2 fois sur 6 et
  la phrase témoin 4 fois sur 6 — **la variabilité entre phrases et entre
  tirages pèse plus que la ponctuation finale**. Laurent précise que même les
  tirages « plats » sont « d'une qualité remarquable » : l'écart ne porte que
  sur une prosodie moins « chantante ».
  *Ce qui reste acquis* : le point final peut être **prononcé** (« point ») de
  façon intermittente — défaut réel, entendu une fois ; le retirer supprime ce
  risque sans dégrader la prosodie (aucune perte constatée sur 12 échantillons).
  *Verdict du test LARGE (20 tirages, phrases groupées — demande de Laurent)* :
  même phrase 10 fois de suite, variantes toujours mélangées et cachées.
  Classement de Laurent — **vivants** : A03, A06, A08, A10, B01, B03, B04, B05,
  B07, B10 ; **plats** : A02, A04, A07, A09, B02, B06, B08, B09 ; deux cas
  particuliers (**A01 et A04**) finissent « comme une interrogation ».
  Croisement (outil `test_voix/_depouiller_point_final.py`) :
  **AVEC le point → 7 vivants / 2 plats** ; **SANS le point → 3 vivants /
  6 plats** — et la tendance tient **dans les deux séries séparément**.
  **Conclusion : l'hypothèse « le point final bride la prosodie » est
  DÉMENTIE.** Les deux tests se contredisent : aucun effet démontré, et si effet
  il y a, il irait plutôt dans l'autre sens (le point aiderait).
  *Décision : on NE retire PAS le point final.* Aucun bénéfice démontré, et le
  risque associé (« point » prononcé) est **rare** : entendu une seule fois sur
  une trentaine de tirages, et pas du tout dans le test large.
  *Remarques de Laurent, à garder* : (1) le côté « plat » **n'est pas un défaut**
  — « dans une narration, parfois le côté plat fait partie de la prosodie
  adaptée » ; (2) deux tirages finissent « comme une interrogation » alors que la
  phrase est déclarative (A01 avec le point, A04 sans) : défaut intermittent,
  **indépendant du point final**, à surveiller ; (3) **piste à explorer un jour**
  : « forcer un peu le côté chantant d'un personnage ». Les leviers réels sont
  l'**extrait de référence** (XTTS imite son style : une référence vive donne un
  clone vif — c'est déjà ce que font les critères `debit` et `timbre` du
  re-cast) et les **paramètres de génération** du moteur (`temperature`,
  `length_penalty`), aujourd'hui **non exposés**. À ouvrir comme un chantier à
  part entière, pas à improviser.

- [ ] **Voix françaises supplémentaires : creuser CML-TTS (la source de nos 35
  voix)** — découverte du 14/09/2026. Les 35 voix françaises actuelles viennent
  du dossier `cml-tts/fr` de la banque Kyutai, qui n'est lui-même qu'un
  **extrait** d'un jeu de données public : **CML-TTS**
  (`ylacombe/cml-tts`, Université fédérale de Goiás). Vérifié le 14/09/2026 :
  - la partie **française** compte **~115 000 extraits** (107 598 en train),
    soit **~286 heures** de lecture, à raison de 11 à 16 s par extrait ;
  - ce sont des **audiobooks du domaine public lus par des volontaires**
    (projet LibriVox) — exactement le registre de NIMM ePub ;
  - licence **CC BY 4.0** (la même que les 35 voix actuelles).
  **⚠️ CORRECTION du 14/09/2026 (soir)** — j'avais écrit un peu vite qu'il y
  avait « beaucoup plus de 35 voix françaises » : **c'est faux, et le test l'a
  montré.** En parcourant le jeu (90 pages), on n'a trouvé que **32 lecteurs
  supplémentaires** (identifiants 125 à 12981). Le jeu français compte donc
  **environ 67 lecteurs en tout** — ce qui explique enfin pourquoi la banque
  Kyutai s'était arrêtée à 35 : **elle n'avait pas fait de tri**, elle avait
  pris ce qui existait. Les zones parcourues (offset 0 à 47 200 sur 107 598
  lignes) donnaient déjà 32 lecteurs, puis plus rien pendant 40 pages.
  **→ Le gisement est donc ÉPUISÉ : 32 voix nouvelles au maximum.**
  *Ce que ça a permis* : un **lot d'écoute de 32 voix françaises** de plus,
  de vraies personnes lisant des livres classiques — de quoi étoffer
  le catalogue des rôles principaux, là où l'échec des 228 voix CC0 laissait
  un vide. *Attention* : cette piste ne vaut que pour **XTTS** (un extrait de
  6 à 10 s suffit à cloner) — pour **Kyutai** elle est inutilisable, faute
  d'outil pour fabriquer une empreinte (vérifié : le dépôt officiel
  `kyutai-labs/delayed-streams-modeling` n'expose que de quoi faire parler les
  voix de la banque, jamais d'en créer une).
  **✅ FAIT (14/09/2026, soir) — 25 voix versées dans la banque XTTS.**
  Laurent a écouté les 32 extraits et annoté l'index : **5 voix à 3 étoiles,
  11 à 2, 9 à 1, et 7 notées 0 (écartées)**. Les **25 retenues** ont été
  versées dans `xtts_service\voix_fr\` (outil
  `xtts_service\_verser_voix_cml.py`, qui vérifie l'absence de doublon de
  prénom avec les 126 déjà pris) et ajoutées à `XTTS_VOICES` —
  **le catalogue XTTS passe de 35 à 60 voix**, et les pools du casting à
  **76 voix féminines / 75 masculines**. Chacune a reçu un **prénom du
  XIXᵉ siècle** (Achille, Célestin, Hortense, Berthe…), et l'**accent entendu
  par Laurent figure dans le libellé** (« France (XTTS) - accent paysan »,
  « - accent anglais », « - accent allemand », « - accent espagnol/italien »,
  « - accent canadien ») : précieux pour les personnages étrangers, à
  assigner **à la main**.
  *Piège corrigé au passage* : le catalogue des voix utilise **F/M** alors que
  l'écoute note **H/F** — les 17 premières lignes versées en `"H"` étaient
  **invisibles du pool automatique masculin**. Détecté par comptage du pool
  (0 au lieu de 17), corrigé dans le catalogue et dans l'outil.
  *Vérifié de bout en bout, moteur allumé* : `/recharger` → 60 voix connues,
  `/api/voices` → 160 voix proposées dont les 25 nouvelles, et deux synthèses
  réelles testées (Achille, Lucie) → WAV 24 kHz valides.
  *Fichiers conservés pour écoute* : `test_voix\_test_nouvelle_voix.wav`
  (Achille) et `_test_nouvelle_voix2.wav` (Lucie) — le rendu XTTS de deux
  nouvelles voix.

- [ ] **PARTAGE : quelles voix peut-on laisser dans un dépôt public ?** —
  question de Laurent (14/09/2026). Contexte : il **ne vend pas** NIMM ePub, il
  le **partage** gratuitement. Texte de la licence XTTS relu à la source le
  14/09/2026 (`coqui/XTTS-v2`, CPML 1.0.0) :
  - un usage est **non commercial** « **tant que vous ne recevez aucun paiement
    direct ou indirect** » découlant du modèle **ou de sa sortie** → un partage
    **gratuit** entre donc dans le cadre ;
  - **mais** : « Vous devez vous assurer que quiconque reçoit une copie du
    modèle, d'une modification du modèle **ou de leur sortie** reçoit aussi une
    copie de ces termes ou leur URL ». Partager de l'audio XTTS **impose donc
    d'y joindre la licence CPML**, et **impose la restriction à tous ceux qui
    le téléchargent** (eux non plus ne pourront pas s'en servir
    commercialement).
  **Ce qui est propre, et ce qui ne l'est pas** :
  - ✅ **les extraits de voix** (CML-TTS, **CC BY 4.0**) sont **pleinement
    partageables** dans le dépôt, avec attribution (Kyutai + CML-TTS +
    LibriVox) — c'est l'**ingrédient** de référence ;
  - ⚠️ **l'audio produit par XTTS** (CPML) : à éviter dans le dépôt. Deux
    raisons — mélange de licences délicat avec la **GPL-3.0** du programme
    (exactement le raisonnement qui avait fait écarter **NeuTTS** de
    l'embarqué, cf. plus bas), et surtout la restriction qu'on imposerait à
    tous les utilisateurs. **La bonne méthode** : distribuer les extraits, et
    laisser chacun **régénérer** l'audio chez lui (c'est déjà le principe du
    cache audio local) — l'audio reste alors privé, chez chacun.
  - 🔎 **Conséquence pratique** : si l'objectif devient un jour de livrer une
    **banque de voix audio partageable**, c'est **Kyutai** qu'il faut utiliser
    (modèle en **CC BY 4.0** → ses sorties sont partageables avec attribution),
    pas XTTS.

- [ ] **Veille : garder un œil sur la banque de voix libres** (demande de
  Laurent, 14/09/2026). Elles bougent (de nouvelles voix apparaissent, d'autres
  jeux de données se publient). À refaire **de temps en temps, sans urgence** :
  relancer `kyutai_service\_lister_banque.py` (inventaire de
  `kyutai/tts-voices` : 522 voix dans 110 dossiers au 14/09/2026) et regarder
  s'il existe désormais un dossier **français** ailleurs que `cml-tts/fr`
  (35 voix). Point d'attention : `cml-tts` ne couvre pas que le français — il
  contient aussi néerlandais, allemand, italien, polonais, portugais, espagnol
  (utile un jour pour des **personnages étrangers**, à assigner à la main).
  *Complément du 25/09/2026 — veille « moteurs et outils audio », vérifiée en
  ligne dépôt par dépôt* (une liste de découvertes avait été apportée par
  Laurent ; on consigne les verdicts **pour ne pas refaire le tour**) :
  **écartés** — `readbeyond/aeneas` (alignement forcé texte/audio : **AGPL-3.0**,
  incompatible avec les ambitions d'un dépôt public, et **figé depuis 2017**,
  dernière version 1.7.3) ; `daisy/ace` (vérificateur d'accessibilité EPUB,
  MIT) et `edrlab/thorium-reader` (BSD-3, lecteur Readium) — utiles **seulement
  si un jour NIMM ePub produit un EPUB**, ce qu'il ne fait pas : il **lit** des
  EPUB et produit de l'audio (le DAISY, c'est le projet **NIMM** de Nando, voir
  ci-dessus) ; `Supertonic 3` (dépôt **archivé** depuis 09/2026).
  **Reportés, sans être fermés** — `0xShug0/audio.cpp` (Apache-2.0, 3 k étoiles,
  runtime C++/GGUF qui regroupe TTS, ASR, diarisation et alignement ; licence
  compatible avec la nôtre) et `k2-fsa/sherpa-onnx` (Apache-2.0, 15 k étoiles,
  hors ligne, Android/iOS/Raspberry) : les deux ne règlent **aucun défaut
  d'écoute mesuré** (l'accent des voix, la variabilité d'XTTS), et remplacer
  les services Python demanderait de **reporter à l'identique** tout ce qui a
  été réglé à l'oreille ; de plus la page des modèles de sherpa-onnx ne propose
  **aucune voix française** (donc rien pour la banque de voix). Le second reste
  la piste de référence le jour où l'on veut **écouter sans le PC**.
  **Retenus pour plus tard** — le **minuteur de sommeil** vu chez
  `advplyr/audiobookshelf` (GPL-3.0, 14,4 k étoiles, donc **même licence** que
  NIMM ePub : seule l'**idée** est reprise, on a déjà profils et reprise de
  lecture) ; et `guidepup/guidepup` (MIT, 564 étoiles, automatise **NVDA** sous
  Windows et s'intègre à **Playwright**, déjà utilisé par nos tests) — à garder
  pour le **chantier accessibilité**, **après** ses six correctifs, **Nando
  restant le juge** du résultat.

- [ ] **Ce que fait NIMM (le projet de Nando) sur l'audio — relevé du
  14/09/2026**, à la demande de Laurent (« voir comment il s'y est pris »).
  Lecture seule de `<projet NIMM>` (projet distinct, rien modifié). Deux
  fonctionnalités **différentes**, qu'il ne faut pas confondre :
  1. **Livre audio DAISY** (`nimm_make_daisy`, `daisy_audio`, `mp3` dans
     `hub.py`/`coanimm.py`) : un texte → des **MP3 par chapitre** + un **index
     DAISY**, donc un format de livre audio **accessible** (lisible par Victor
     Reader, AMIS, EasyReader) avec **synchronisation texte/audio**. Voix :
     **une seule** (edge-tts type `fr-FR-DeniseNeural`, ou Voxtral Mistral).
  2. **Résumé audio à 2 voix** (`/api/coanimm/audio_overview`, façon
     « NotebookLM ») : un LLM écrit un **dialogue de podcast** entre « Hôte »
     et « Invité » (12 à 18 répliques, format strict `Hôte: …` / `Invité: …`),
     puis **Gemini TTS multi-locuteurs** lit tout le dialogue en **UNE SEULE
     requête** (`multiSpeakerVoiceConfig`, 2 voix max — Charon + Aoede par
     défaut). C'est **ça** le « à 2 voix » : un dialogue de présentation, **pas**
     la narration d'un roman.
  *Trois enseignements pour NIMM ePub* :
  - **le format DAISY** est une piste sérieuse pour un futur **export**
    (accessibilité + synchronisation), indépendante du moteur de voix ;
  - **Gemini TTS** (API Google, payante à l'usage) donne des voix très
    naturelles, mais **2 locuteurs maximum** → inutilisable pour un roman à
    175 personnages ; à réserver à un usage de type dialogue ;
  - Nando utilise aussi le **clonage de voix chez Mistral** (`voxtral:` /
    `mistral-clone:` avec un extrait audio) : même idée que XTTS, mais **en
    ligne**, donc **sans carte graphique ni moteur à allumer** — piste à
    connaître si l'installation locale devient un frein.
  *À retenir* : l'approche de NIMM ePub (casting par personnage, phrase par
  phrase, moteurs interchangeables) est **beaucoup plus ambitieuse** sur le
  multi-voix ; celles de NIMM sont plus simples mais **tout-en-un par API**.

- [ ] **Chercher des voix de clonage supplémentaires « communautaires »**
  (piste de Laurent, 14/09/2026). Il existe sur GitHub et Hugging Face des
  jeux de voix réalisées par la communauté pour XTTS. Deux précautions à
  poser **avant** tout ajout : n'utiliser que des extraits dont la
  **licence autorise le clonage** (l'extrait doit être libre — CC BY/CC0 — et
  le consentement de la personne dont la voix est reproduite doit être
  explicite), et vérifier que le libellé du catalogue reste **sans doublon de
  prénom** avec les familles existantes. À relier à l'item Kyutai « 228 voix
  CC0 » (même sujet : élargir le choix pour les rôles très nombreux).

- [ ] **Ajouter le moteur Kyutai TTS 1.6B comme 4ᵉ moteur de voix** (piste
  ouverte le 12/09/2026, testée dans l'atelier NIMM Voix).
  Kyutai TTS 1.6B (`kyutai/tts-1.6b-en_fr`) est un moteur **français et
  anglais** publié par **Kyutai** (laboratoire parisien), **poids en
  CC BY 4.0** (donc partageable), 1,8 milliard de paramètres, ~3,8 Go de
  mémoire vidéo. Il s'accompagne d'une banque de **35 voix FRANÇAISES libres**
  (`kyutai/tts-voices`, dossier `cml-tts/fr`, CC BY 4.0) : des voix de
  personnes réelles, **sans accent**, et **une voix s'ajoute sans
  entraînement** (256 Ko d'empreinte par voix). Il sait aussi tenir un
  **dialogue à deux voix dans un seul flux audio**.
  **Ce que ça apporterait** : le catalogue actuel est de 12 voix Edge (en
  ligne) + 54 Kokoro (timbres étrangers, prononciation française forcée) +
  3 Piper ; Kyutai apporte d'un coup **35 timbres français natifs**, ce qui
  réduit fortement le besoin de partager une même voix entre personnages.
  **Point d'insertion déjà repéré** : `/api/tts` aiguille selon le **préfixe du
  nom de voix** (`kokoro:…`, `piper:…`, sinon Edge TTS) → ajouter une branche
  **`kyutai:`** dans `modules/tts.py` + `main.py`, et exposer ces voix dans
  `GET /api/voices`. Les menus (narrateur + fenêtre du casting) les
  afficheront sans autre modification, comme les voix NIMM.
  **Hauteur et vitesse : rien à inventer.** Kyutai n'a **aucun réglage natif**
  de pitch ni de vitesse (vérifié dans son code) ; la mécanique existante
  s'applique telle quelle (`_apply_pitch_shift` pour la hauteur,
  `length_scale`/`atempo` pour la vitesse). Un levier interne existe en plus :
  `padding_bonus` (débit plus lent — mesuré 7,7 s → 12,6 s sur la même phrase,
  hauteur inchangée).
  **Le vrai obstacle est le poids.** NIMM ePub tourne aujourd'hui sans PyTorch
  (modèles ONNX : Piper 60 Mo, Kokoro 310 + 42 Mo). Kyutai ajoute **3,4 Go de
  modèle + ≈ 4,5 Go d'environnement PyTorch** et occupe le GPU.
  **Deux façons de faire, à trancher :**
  (a) appeler `moshi` **dans le serveur** — peu de code, mais alourdit
  NIMM ePub et son démarrage ;
  (b) lancer Kyutai **à part** (son mode serveur) et l'appeler en HTTP —
  isolation propre, le lecteur reste léger, et c'est cohérent avec l'accès
  déjà réseau (Tailscale). **Recommandation de l'atelier : (b).**
  *Vigilance technique* : prévoir un **verrou d'inférence** (un seul appel à la
  fois) et un **préchargement en tâche de fond**, comme déjà fait pour Kokoro —
  chargement mesuré à **4 s**, 3,8 Go de GPU.
  *Réalité mesurée (atelier NIMM Voix, 12/09/2026)* : 115 s d'audio calculées
  en **50 s** (2,3× le temps réel), **1 s** avant le premier son, délai
  acoustique interne **1,28 s**. Fichiers d'écoute prêts :
  `<atelier NIMM Voix>\sorties\test_kyutai_20260912\`.
  *Licence* : attribution obligatoire (Kyutai + jeu de données CML-TTS) ; dans
  la même banque de voix, `expresso/` et `ears/` sont en **CC BY-NC** (usage
  privé seulement).
  **Décision du 12/09/2026 (validée par Laurent) : option (b) retenue** — le
  moteur tourne **à part**, dans un environnement **propre au projet**
  (`kyutai_service/`, Python 3.12) : le lecteur reste sur Python 3.14, les deux
  ne peuvent pas cohabiter (vérifié : les outils du moteur n'existent pas pour
  Python 3.14). **Séance 1 livrée** : dossier `kyutai_service/` avec le service
  local (charge le moteur une fois, une génération à la fois, `GET /sante`,
  `GET /voix`, `POST /tts` en WAV), les deux raccourcis à double-cliquer
  (`INSTALLER_KYUTAI.bat` une fois, `DEMARRER_KYUTAI.bat` avant d'écouter),
  l'écoute de contrôle `tester_service.py` et les attributions CC BY 4.0
  (`ATTRIBUTION.md`). **Rien n'a été modifié dans le lecteur.** Reste à faire :
  le branchement `kyutai:` (séance 2), puis les étiquettes Homme/Femme des
  35 voix pour le pool automatique du casting (séance 3).
  **Séance 2 livrée (12/09/2026)** : branchement complet dans le lecteur —
  branche `kyutai:` dans `/api/tts`, les 35 voix dans `GET /api/voices` (donc
  dans les menus du narrateur et de la fenêtre du casting), **vitesse** par
  `modules/audio_rate.py` (ffmpeg déjà embarqué) et **hauteur** par
  `_apply_pitch_shift` (le moteur n'a aucun réglage natif des deux), mise en
  cache disque comme Kokoro/Piper, délai client porté à 90 s pour ces voix, et
  **message clair (503 + alerte) si le moteur est éteint** au lieu d'une attente
  sans fin. Vérifié de bout en bout : syllabe par syllabe sur les quatre moteurs,
  vitesse (-20 % → +2,6 s), hauteur (+20 Hz → F0 208 → 237 Hz, durée inchangée),
  cache (2ᵉ appel en 5 ms), moteur éteint (message exact).
  **Séance 3 (étiquettes) — LIVRÉE le 12/09/2026** : lot d'écoute produit
  (`kyutai_service/sortie_ecoute_toutes/`, 35 WAV + `index_ecoute.txt`), annoté
  par Laurent, puis reporté dans `KYUTAI_VOICES` : **17 féminines / 18
  masculines**, 1 à 3 étoiles, et la voix n° 33 **écartée** (`stars: 0`, comme
  les voix Piper écartées : choisissable à la main, hors pool automatique). La
  mesure automatique de hauteur avait proposé un autre genre pour 19 d'entre
  elles : l'écoute a tranché.
  **Décision du 12/09/2026** : les voix Kyutai entrent dans le **pool
  automatique du casting, EN PRIORITÉ** — avant Edge et Kokoro ; les rôles
  principaux reçoivent donc d'abord un timbre français natif, tous différents.
  La voix écartée (`stars: 0`) reste exclue du pool ; les petits rôles
  (moins de 8 répliques) gardent la voix générique Edge. Les **accents
  étrangers** restent volontairement hors du pool : assignation à la main
  (Kokoro, ou voix d'essai dans `voix_autres/`).
  ⚠️ **Rectifié le 23/09/2026** : la n° 33 (**Quentin**) **n'est plus écartée** —
  elle porte `stars: 1` depuis le 20/09/2026, et **Laurent l'a confirmée
  RETENUE** le 23/09/2026 (1 étoile, **accent canadien** : région
  « Canada (Kyutai) » et drapeau 🇨🇦, dans les **trois** catalogues qui clonent
  cet extrait). Elle est donc **dans** le pool automatique ; le détail est dans
  « Déjà livré » à la date du 23/09/2026.
  **Étiquetage livré (12/09/2026, suite)** : chaque voix Kyutai porte
  désormais, comme les voix Edge / Kokoro / Piper, un **prénom français**
  (35 prénoms, **aucun en double** avec les 91 noms déjà utilisés — contrôle
  automatique dans `test_voix/test_pool_casting.py`), le **drapeau**
  `🇫🇷 France (Kyutai)` et son **genre (F/M)**. Le genre apparaît maintenant
  dans **tous** les menus déroulants pour **toutes** les familles, sous la
  forme « Prénom (F) — 🇫🇷 France (Kyutai) ».

- [ ] **Fiabiliser l'estimation de coût affichée avant lancement** ⚠ *MESURE RÉELLE DISPONIBLE*
  **Nouvelle mesure du 14/09/2026** (petit livre, « Le Retour de l'enfant
  prodigue », 557 phrases, 8 chapitres, fiche de 5 personnages, moteur
  Gemini) : 10 appels, 27 683 tokens d'entrée, 2 859 de sortie, **coût réel
  0,0179 $ (environ 1,6 centime d'euro)** — pour une estimation affichée de
  ~0,06 $.
  **L'app annonce donc maintenant 3 fois PLUS que le coût réel**, alors
  qu'elle annonçait 2,5 à 3 fois MOINS avant le format compact. L'estimation
  doit donc être recalibrée : les constantes `TOKENS_OUT_PER_SENTENCE` (22) et
  l'approximation des entrées datent d'avant le format compact, qui a fait
  chuter la sortie à ~5 tokens par phrase (~465 tokens par appel de 150
  phrases, mesuré le 13/09/2026).
  *À faire* : abaisser `TOKENS_OUT_PER_SENTENCE` vers 5-6, revoir
  `JSON_OVERHEAD_CHARS`, puis vérifier que la nouvelle estimation encadre
  toujours la mesure réelle sur les deux livres mesurés (grand et petit).
  *Rappel* : le coût réel est désormais journalisé automatiquement dans
  `data/journal_tokens.csv` et affiché en fin de traitement.
  **Mesure du 13/09/2026 sur un roman de 38 chapitres (24 966 phrases)** :
  facture Google passée de 14,96 € à 9,32 €, soit
  **5,64 € au total** (dont ~1,40 € pour la première tentative arrêtée au
  chapitre 17, et ~4,24 € pour la reprise des 22 chapitres restants).
  Or l'app annonçait **~2,47 $ pour le livre entier** et **~1,48 $ pour les
  22 chapitres restants** : l'écart réel est d'un **facteur 2,5 à 3**.
  Hypothèse principale : le modèle « réfléchit » avant de répondre, et ces
  tokens de réflexion sont facturés au tarif de SORTIE. Sur ~168 appels, un
  raisonnement de ~10 000 tokens par appel expliquerait à lui seul l'écart.
  Piste secondaire : la fiche de personnages (124 à 175 entrées) est renvoyée
  intégralement à CHAQUE appel (~6 000 à 9 000 caractères), mais cela ne pèse
  qu'une petite fraction du total.
  **À faire, dans cet ordre :**
  1. **Compter les tokens réels** (`usageMetadata` : entrée, sortie, et
     `thoughtsTokenCount`) et les cumuler par livre — sans mesure, toute
     correction d'estimation resterait une devinette. Afficher le coût réel
     en fin de traitement.
  2. **Recalibrer l'estimation** sur ces mesures, avec une marge qui ne soit
     JAMAIS inférieure au réel.
  3. Tester une **réduction de la réflexion** (`thinkingBudget`) : économie
     attendue de 2 à 4 fois, à valider sur un chapitre déjà casté pour
     vérifier que la qualité d'attribution tient.
  4. Rappeler à l'utilisateur que **d'autres moteurs sont proposés au
     lancement** (DeepSeek, Mistral), avec des tarifs très différents.
  *Rappels* : `PROVIDER_PRICES_USD` et l'estimation sont dans
  `modules/voice_casting.py` (`estimate_cast_cost`, `COST_SAFETY_MARGIN`).

- [ ] **Faire l'attribution des voix sans aucune IA distante (piste locale)**
  Question de Laurent (13/09/2026) : « un programme Python ne peut pas faire
  ce travail ? » — si, sur deux voies, à trancher un jour :
  1. **Règles locales, sans IA** : repérer les dialogues (guillemets « »,
     tirets, incises « dit-il / répondit X »). On distingue bien narration et
     dialogue, mais l'attribution fine (qui parle dans un long échange) reste
     fragile.
  2. **Modèle de langage installé sur le PC** (comme le moteur Kyutai déjà
     installé pour la voix) : aucun filtre de sécurité, aucun envoi du texte
     à l'extérieur, plus aucun abonnement ; en contrepartie, qualité de
     compréhension inférieure à Gemini et traitement plus lent.
  À évaluer : matériel nécessaire (mémoire/carte graphique) et qualité
  obtenue sur un chapitre déjà casté, qui sert de référence.

  ### Mesures du 13/09/2026 (matériel : RTX 4060 8 Go, i5-12400F, 32 Go de RAM)
  Ollama était **déjà installé** (Qwen2.5 7,6B, Qwen3-abliterated 8,2B,
  DeepSeek-R1 8,2B, Gemma4 8B). Référence de comparaison : le casting Gemini
  du livre, chapitre par chapitre, phrase par phrase.

  **Piège décisif trouvé et corrigé** : Ollama bride le contexte à **4 096
  mots** par défaut, alors que le prompt en fait ~7 800 — le modèle ne voyait
  donc qu'**une partie du texte** (« oubli » de la moitié des répliques,
  51 % d'accord). Avec `num_ctx` à 16 384 : **83 %** sur les premiers lots.
  Second piège : un modèle de 8B (5 Go) + un contexte de 16 384 **ne tient
  pas** dans 8 Go (7,6 Go chargés, 17 % du calcul renvoyé sur le processeur,
  20 à 50 fois plus lent) → 8 192 de contexte et `think: false` pour ces
  modèles (→ 100 % sur la carte, 11 s par lot).

  **Résultats mesurés** sur 3 chapitres d'un roman de 38 chapitres (2 356 phrases),
  comparés phrase par phrase au casting Gemini de référence.
  *Rappel* = part des vraies répliques trouvées ; *précision* = part de ses
  attributions qui sont de vraies répliques ; *accord* = phrases avec le même
  diagnostic que Gemini (l'indicateur global).
  | Modèle | Rappel | Précision | Accord | Durée |
  |---|---|---|---|---|
  | Qwen2.5 (7,6B) | **92 %** | 38 % | 42 % | 7,7 min |
  | Qwen3-abliterated (8,2B) | 58 % | 39 % | 52 % | 8,1 min |
  | **qwen3:8b (8,2B)** | **70 %** | 48 % | **61 %** | 11,8 min |
  | aya-expanse:8b (8,2B) | 18 % | 27 % | 52 % | 2,6 min |
  | **granite3.3:8b (8B)** | 41 % | **49 %** | **63 %** | 9,8 min |
  | DeepSeek-R1 (8,2B) | échec : aucune réponse JSON exploitable | | | — |

  **Verdict** : deux candidats se détachent nettement — **granite3.3** (meilleur
  accord, 63 %) et **qwen3:8b** (accord 61 % mais **meilleur rappel, 70 %** :
  il oublie beaucoup moins de répliques). Aya-expanse est écarté (il rate
  82 % des répliques) et DeepSeek-R1 est inutilisable. Tous restent en dessous
  de Gemini, mais on est passé de 42 % à 63 % d'accord : le local devient
  plausible pour dépanner ou pour les passages refusés par le cloud.
  Reste à trancher par l'écoute (comparaison ciblée sur les désaccords).
  *Durées* : ~2 h pour un livre de 25 000 phrases — à améliorer (voir
  l'optimisation ci-dessus : le débordement de la carte ralentit tout).

  **Vitesse** : ~2 minutes pour 700 phrases → **~1 heure pour un livre de
  25 000 phrases**. Coût : **zéro**, et **aucun filtre de contenu** (donc
  plus jamais de blocage sur une scène violente).

  **Défaut principal : la PRÉCISION** (34-46 %). Le modèle repère bien les
  répliques mais en **invente** beaucoup : il a par exemple attribué 15
  répliques à « Silent Mike McEachern », un personnage dont le nom dit qu'il
  est muet. Le local n'est donc **pas encore utilisable pour produire**.

  **Pistes suivantes** (dans l'ordre) : consigne plus directive pour le
  local (ce qui est une réplique et ce qui ne l'est pas) ; filtrage de sa
  réponse par croisement avec les marqueurs objectifs de dialogue ; tester
  un modèle plus gros ou une seconde passe de vérification. Le local peut
  aussi servir de **pré-analyse gratuite** avant un passage Gemini.

  ### Essai d'optimisation du 14/09/2026 : RATÉ, retour en arrière
  Objectif : sortir du débordement de la carte graphique (8 % du calcul
  renvoyé sur le processeur) en réduisant le contexte de 10 240 à 8 192. Pour
  cela, la fiche de personnages devait passer en format compact (« Nom,age »
  par ligne, ~4 600 caractères de moins par appel) et les paquets de 150 à
  130 phrases.
  **Résultat mesuré sur le chapitre 5 (qwen3:8b)** :
  | | Durée | Rappel | Précision | Accord |
  |---|---|---|---|---|
  | avant | 148 s | 82 % | 52 % | 67 % |
  | après | 151 s | 99 % | 35 % | **36 %** |
  **Deux enseignements** :
  1. le débordement vers le processeur **ne ralentissait pas** le traitement :
     le temps est dominé par la **génération** des réponses, pas par la
     lecture du prompt (151 s contre 148 s, malgré 100 % sur la carte) ;
  2. le format compact de la fiche **déroute le modèle local** : il s'est mis
     à attribuer presque toutes les phrases à un personnage (rappel 99 %,
     précision 35 %). Le format JSON explicite doit être conservé.
  Tout a été remis en l'état (fiche JSON, contexte 10 240, paquets de 150).
  *À retenir* : ne pas chercher à gagner du temps en touchant au prompt — la
  qualité trinque et le gain de vitesse est nul. Le seul levier de vitesse
  réel serait un modèle plus petit, au prix de la qualité.

  ### Analyse fine des erreurs du local (14/09/2026) : ce qui rate vraiment
  Sur le chapitre 5 (681 phrases), qwen3:8b, comparaison phrase par phrase
  avec la référence Gemini :
  | Cas | Phrases | Part |
  |---|---|---|
  | Narration correcte | 263 | 38,6 % |
  | Réplique correcte (même personnage) | **36** | **5,3 %** |
  | Réplique vue, MAUVAIS personnage | **160** | **23,5 %** |
  | FAUX POSITIF (dialogue inventé) | **180** | **26,4 %** |
  | Réplique RATÉE (dialogue oublié) | 42 | 6,2 % |
  Le local déclare **376 répliques au lieu de 238** (+58 %). Autrement dit :
  il ne rate presque rien (6 %), mais il **invente du dialogue** et **se
  trompe sur le nom** — souvent sur une simple variante : « Al » au lieu de
  « Al Templeton », « l'adolescent » au lieu de « Adolescent », « Frank
  Anicetti » au lieu de « Frank Anicetti_pere ».
  **Deux corrections simples et gratuites à tester, dans cet ordre** :
  1. **Rattacher les noms au canonique** : le nom renvoyé est comparé à la
     fiche (préfixe, casse, article) puis remplacé par le nom exact. Cela
     devrait corriger une grande partie des 160 « mauvais personnages ».
  2. **Filtrer la sortie par marqueurs objectifs** : parmi les 180 faux
     positifs, **152 n'ont AUCUN marqueur de dialogue** (ni guillemet, ni
     tiret, ni verbe de parole). Un filtre les éliminerait sans toucher au
     rappel, puisque ces phrases étaient comptées à tort.
  *À noter* : une règle purement regex en ENTRÉE reste inutilisable (20 % des
  vraies répliques de ce roman n'ont aucun marqueur formel, à cause des
  répliques longues découpées en plusieurs phrases). C'est en SORTIE, comme
  contrôle de vraisemblance, qu'elle devient utile.
  *Outil* : `test_voix/_analyse_erreurs_local.py` (gratuit).

  ### Les deux correctifs mis en œuvre et MESURÉS (14/09/2026)
  | Réglage | Rappel | Précision | Accord |
  |---|---|---|---|
  | État initial (aucun correctif) | 82 % | 52 % | 67 % |
  | + rattachement des noms au canonique | 82 % | 52 % | **68 %** |
  | + filtre de vraisemblance STRICT | 45 % | **79 %** | **77 %** |
  | + filtre avec garde-fou (suite de réplique) | 76 % | 54 % | 69 % |
  **Verdict** :
  - le **filtre de vraisemblance** est **désactivé** (constante
    `ACTIVER_FILTRE_VRAISEMBLANCE = False`, conservée et documentée). Strict, il
    fait chuter le rappel de 82 % à 45 % — les répliques au tiret courent sur
    plusieurs phrases qui, elles, n'ont aucun marqueur. Avec un garde-fou
    (« phrase suivant une réplique du même personnage »), il redevient presque
    neutre (69 %) : il ne vaut pas la règle supplémentaire ;
  - le **rattachement au canonique** est **conservé** (+1 point d'accord,
    dans la marge d'erreur) pour un autre bénéfice, structurel : sans lui,
    « Al » devient un personnage distinct de « Al Templeton » dans la fiche,
    avec une voix en double. Il évite donc de polluer la fiche du livre.
  **Le vrai défaut reste entier** : le local **invente 58 % de répliques en
  trop** (376 déclarées pour 238 réelles). Corriger la détection ne suffira
  pas — il faut rendre la **consigne plus stricte** sur ce qui compte comme
  réplique (« uniquement une citation entre guillemets ou un tiret de
  dialogue »), ou passer à deux passes (une détection binaire, puis
  l'attribution). À tester la prochaine fois.

  ### VERDICT D'ÉCOUTE du moteur local (14/09/2026) : INUTILISABLE EN L'ÉTAT
  Test réel par Laurent sur « Le Retour de l'enfant prodigue » (Gide), casté
  en local (qwen3:8b) puis écouté :
  - chapitre 1 : tout est lu avec la voix du fils ;
  - chapitre 2 : les personnages changent **en pleine phrase** (« L'homme a
    besoin d'un toit sous lequel reposer sa tête » lu par le fils alors que
    c'est de la narration, puis la réplique par le père, puis retour au fils) ;
  - le narrateur est régulièrement lu par la voix du fils.
  **Arrêt du test à l'écoute.** Les pourcentages mesurés (67 % d'accord avec
  Gemini) étaient donc **trompeurs** : ils ne disent rien de la gêne réelle,
  et l'oreille tranche sans appel.
  **Conséquence** : le moteur local reste cantonné à son rôle de **rattrapage
  des passages refusés par Google** (là, une voix approximative vaut mieux que
  le narrateur qui lit une réplique). Il ne doit PAS être présenté comme un
  moteur de production.
  *À retenir* : pour juger un moteur de casting, **l'écoute est le seul juge
  fiable** — la comparaison automatique avec Gemini ne suffit pas.

  ### Gemini contre DeepSeek, mesuré et écouté (14/09/2026)
  Même livre (« Le Retour de l'enfant prodigue », 557 phrases, 8 chapitres),
  casté deux fois, puis comparé **phrase par phrase** (outil
  `_comparer_attributions.py`) :
  | | |
  |---|---|
  | Même catégorie (dialogue / narration) | **542 / 557 → 97,3 %** |
  | Même personnage nommé | 404 / 557 → 72,5 % |
  | Divergences de catégorie | **15 → 2,7 %** |
  **Coûts réels mesurés** (10 appels chacun) :
  | Moteur | Entrée | Sortie | Coût réel |
  |---|---|---|---|
  | Gemini | 27 683 | 2 859 | **0,0155 $ (1,4 centime)** |
  | DeepSeek | 28 676 | 2 108 | **0,0101 $ (0,9 centime)** |
  **Les 15 divergences sont toutes dans le MÊME passage** (chapitre 4), un
  monologue intérieur : DeepSeek attribue à l'enfant prodigue des phrases que
  Gemini laisse au narrateur. C'est le **même défaut que le local
  (sur-attribution), mais à dose infinitésimale** (15 phrases sur 557, au lieu
  d'une sur deux).
  **Écoute de Laurent** : Gemini est plus cohérent (pas de changement de
  locuteur en pleine phrase, passages ambigus laissés au narrateur) ;
  DeepSeek reste très proche. Sur ce texte, la frontière narrateur / fils /
  pensées est **ambiguë par nature** (récit introspectif), donc aucun moteur ne
  tranchera parfaitement.
  **Décision** : **Gemini reste le moteur de référence**, **DeepSeek passe
  filet de sécurité à la place du local** (cascade Gemini → DeepSeek → local,
  à implémenter) : pour quelques centimes par chapitre refusé, la qualité reste
  quasi identique, là où le local ruinait le résultat.
  *Mesure des coûts* : `_enregistrer_tokens` a été étendu aux moteurs
  compatibles OpenAI (DeepSeek, Mistral), qui n'étaient pas comptés du tout.
  Piste suggérée par Claude.AI (biais de classification forcée : sans option
  neutre explicite, un LLM « trouve » toujours une réponse) et appuyée par
  deux projets équivalents (alexandria-audiobook, audiobard). Le prompt a donc
  été renforcé : « la plupart des phrases sont de la narration, ne retiens une
  réplique que si elle porte un guillemet, un tiret ou une incise ».
  **Résultat sur le chapitre 5 : rappel 81 %, précision 46 %, accord 60 %** —
  soit 7 points de MOINS que le prompt d'origine.
  **Bilan des cinq réglages mesurés sur le même chapitre** :
  | Réglage | Rappel | Précision | Accord |
  |---|---|---|---|
  | Prompt d'origine (état de référence) | 82 % | 52 % | **67 %** |
  | + rattachement des noms au canonique | 82 % | 52 % | 68 % |
  | + filtre de vraisemblance strict | 45 % | 79 % | 77 % |
  | + filtre avec garde-fou | 76 % | 54 % | 69 % |
  | + consigne « narration par défaut » | 81 % | 46 % | 60 % |
  **Conclusion** : sur ce livre, **le prompt d'origine reste le meilleur**, et
  trois tentatives d'amélioration ont échoué. Le prompt a été affiné sur des
  sessions précédentes (Monte-Cristo) et il est bien rodé : toute retouche
  dégrade. Seul le rattachement au canonique est conservé (neutre sur
  l'accord, mais il évite les personnages en double dans la fiche).
  **Piste restante, la seule qui n'a pas encore été essayée** : la **passe de
  révision par LLM** (idée alexandria-audiobook), qui ne modifie pas la tâche
  principale mais ajoute une vérification ciblée des phrases douteuses
  (attribuées à un personnage SANS aucun marqueur de dialogue). Un LLM sait
  distinguer une suite de réplique au tiret d'une narration mal attribuée ;
  une regex, non (mesuré deux fois).

  *Outils conservés* : `test_voix/_test_nuit_modeles.py` (comparaison de
  plusieurs modèles et chapitres, écrit `data/rapport_modeles_locaux.txt`),
  `test_voix/_test_local_variantes.py` (recherche du bon réglage),
  `test_voix/_test_local_ollama.py`, et le raccourci `TESTER_MODELES_LOCAUX.bat`.

- [ ] **Tester si une phrase de contexte littéraire réduit les refus de filtre**
  Question de Laurent (13/09/2026), après avoir identifié le passage refusé
  (« Sadie » agressée : lot n°2 du chapitre 21, contenant « Sadie » et
  « tuer ») : annoncer dans le prompt qu'il s'agit d'un roman déjà publié,
  analysé à usage privé, réduirait-il les refus ?
  **Réponse honnête : effet incertain.** Google ne documente aucun moyen
  d'assouplir ses filtres par le prompt, et une formulation qui ressemble à
  une tentative de contournement peut au contraire durcir la classification.
  Une mention factuelle et sobre peut toutefois déplacer un classifieur qui
  tient compte du contexte — d'où l'idée de le **mesurer** au lieu de le
  supposer.
  *Méthode* : sur le lot fautif identifié, 5 envois sans mention puis 5 avec
  (coût ~2-3 centimes). Le filtre étant intermittent, c'est la COMPARAISON
  des deux séries qui est parlante, pas un essai isolé.
  **À faire après la fin du traitement en cours** : ne pas envoyer d'appels
  concurrents pendant qu'un casting tourne (partage du quota, risque de 429).
  *Outil* : `test_voix/_diag_lot_refuse.py` retrouve un lot à partir de la
  taille de son prompt, affichée par NIMM ePub dans la fenêtre de la console.

- [ ] **Fabriquer de nouvelles voix : état des lieux Piper vs Kokoro**
  (exploration du 14/09/2026, à poursuivre avec Laurent). Constats mesurés :
  - **Piper** : côté français, les modèles disponibles sont déjà tous exploités —
    `siwis` (1 locuteur), `tom` (1), `upmc` (**2 seulement**, les deux en
    service), `mls_1840` (1, qualité « low »), `gilles` (1, « low ») ; le modèle
    `mls` (125 locuteurs) a été **écarté** après tests (voix LibriVox bruitées,
    souffle, hachures). Les modèles mono-locuteur n'ont **aucun vecteur à
    mélanger** : le timbre est dans les poids du réseau. Donc *fabriquer* une
    voix Piper = **entraîner un modèle complet** (corpus audio + transcriptions
    alignées + heures de calcul), pas une simple session.
  - **Kokoro** : une voix n'y est qu'un **vecteur de 256 nombres** → on peut la
    **doser** (méthode des 30 voix NIMM Voix) ou **l'entraîner seule**, le reste
    du modèle restant gelé (outil `voicepack_train`, déjà installé dans
    l'atelier NIMM Voix avec PyTorch + CUDA, corpus VoxPopuli **CC0**, premier
    essai lancé le 11/09/2026 sur la RTX 4060). Et Kokoro **tourne sans carte
    graphique** (c'est le moteur local du lecteur, 84 voix).
  → Autrement dit : Piper est le plus léger à **faire tourner**, Kokoro le plus
  accessible à **fabriquer**. À trancher : poursuivre le chantier Kokoro déjà
  ouvert, ou ouvrir un chantier d'entraînement Piper (nettement plus lourd).
  *Critère décisif pour un partage* : une voix entraînée sur un corpus **libre**
  (VoxPopuli CC0, domaine public) est partageable ; une voix clonée depuis un
  enregistrement sous droits ne l'est pas.

  **Verdict de Laurent (15/09/2026) — le chantier Piper est CLOS.** Après avoir
  écouté **plus de 100 voix Piper** : « lamentables, très très mauvais,
  inutilisable pour NIMM ePub ». Décision : **on n'investit plus dans Piper**
  (ni nouveaux modèles communautaires, ni entraînement) — le chantier
  « fabriquer des voix » reste ouvert **sur Kokoro seulement**, « un jour »,
  sans aucune urgence (« j'ai l'impression que le fine tuning est plus
  accessible », et c'est exact : une voix Kokoro est un vecteur de 256 nombres,
  le reste du modèle reste gelé).
  *À savoir* : les **4 voix Piper** encore proposées dans les menus ne servent
  plus à rien depuis le 15/09/2026 — les petits rôles sont désormais lus par le
  narrateur (voir « Distribution fine des petits rôles ») et Piper est hors du
  pool automatique. Les retirer des menus n'aurait donc **aucune conséquence**
  sur le casting ; elles resteraient dans le **catalogue complet**, qui sert à
  **nommer** les voix des livres déjà castés.
  **Décision de Laurent (15/09/2026) : on les LAISSE dans les menus** (« elles
  ne servent plus mais elles ne font pas de mal »). Le chantier Piper étant clos,
  les retirer ne rapporterait rien. À reprendre seulement si un jour la liste
  des voix devient pénible à parcourir sur mobile — cela relève alors de l'item
  « Regroupement `<optgroup>` des voix par pays dans les menus ».

  **Usage d'XTTS v2 : assumé, privé, et c'est le bon choix** (15/09/2026).
  Verdict de Laurent : « mes livres, mes voix, et mes oreilles ». Sa licence
  étant **non commerciale**, l'audio produit ne doit **jamais** être publié ni
  partagé — mais tant que NIMM ePub reste **privé**, il n'y a **aucune**
  conséquence, et c'est le moteur qui donne les meilleurs résultats à l'oreille.
  À ne pas oublier le jour où le projet s'ouvrira : voir l'item « PARTAGE :
  quelles voix peut-on laisser dans un dépôt public ? ».

- [ ] **État de l'art TTS français — recherche du 14/09/2026** (pour sortir de
  l'accent des voix Kokoro). Constat de départ : Kokoro est un modèle
  **anglais** dont on force la prononciation ; seuls les timbres du pack
  français sont natifs, les autres gardent leur accent, et **le mélange ne le
  corrige pas** (les 30 voix NIMM gardent la trace de leurs ingrédients).
  Pistes recensées :
  - **Kyutai TTS 1.6B** (déjà intégré) : **35 voix françaises natives**,
    CC BY 4.0 — mais carte NVIDIA obligatoire (≈ 3,8 Go de mémoire vidéo) ;
  - **NeuTTS-Nano-French** (Neuphonic) : clonage depuis **3 à 15 secondes**
    d'audio, modèle **194 Mo en GGUF**, tourne **sur processeur** — le nombre
    de voix ne dépend donc que du nombre d'extraits. *À vérifier* : licence
    atypique (accès « gated » à accepter sur Hugging Face) et tenue réelle sur
    un long texte (le clonage instantané dérive) ;
  - **Piper, modèles français communautaires** : quelques voix existent
    (miro, tjiho 1-3, siwis Trelis…) → gain modeste (+4 à 6 voix), gratuit et
    immédiat ; licences hétérogènes (AGPL, CC BY, NC) à trier ;
  - **Supertonic 3** (Supertone) : 10 voix ONNX/processeur en 44,1 kHz,
    31 langues, licence OpenRAIL-M — mais **dépôt archivé** et timbres
    probablement non natifs ;
  - **MeloTTS-French** (MIT) et **MMS-TTS** (Meta, CC BY-NC) : 1 à 2 voix
    seulement ; **XTTS v2** : clonage de qualité mais licence **non
    commerciale** → à écarter pour un partage ;
  - **Piste de fond** : entraîner une banque **multi-locuteurs française** sur
    un corpus libre (VoxPopuli **CC0**, déjà téléchargé dans NIMM Voix ;
    CML-TTS) → des dizaines de voix natives, légères et partageables, mais
    chantier long.
  *Idée directrice* : toutes les pistes « sans accent » partagent la même
  matière première — un **locuteur français réel** sur un extrait **libre de
  droits**. Le corpus déjà téléchargé pour l'entraînement peut donc servir deux
  fois : à entraîner un modèle **et** à fournir des voix.

- [ ] **Pistes de clonage de voix française à évaluer** (demande de Laurent,
  14/09/2026 ; travail en cours dans l'atelier **NIMM Voix** — **rien n'est
  ajouté à NIMM ePub à ce stade**). Trois moteurs à tester **en complément des
  moteurs actuels** (Edge, Kokoro, Piper, Kyutai) pour fabriquer des voix de
  personnages à partir de quelques secondes d'audio. Vérifié le 14/09/2026 :
  - **1. XTTS v2 — le premier testé (en cours).** Coqui, reprise par le
    laboratoire suisse **Idiap** (le projet Coqui d'origine est abandonné).
    Bibliothèque `coqui-tts` (0.27.5, 26/01/2026), modèle `coqui/XTTS-v2` de
    **2,09 Go**, **17 langues dont le français**, clonage **zero-shot en ~6 s**
    de référence, sortie 24 000 Hz, ≈ 4 Go de mémoire vidéo → tient sur la
    RTX 4060. C'est la référence établie du clonage. **Réserve de licence** :
    le modèle est sous **Coqui Public Model License (CPML), non commerciale**
    → test d'évaluation en **usage privé** ; l'audio produit n'est **pas
    partageable**, donc **impossible à mettre dans la banque diffusée**
    (traitement identique à NeuTTS : composant externe, jamais embarqué).
  - **2. Chatterbox Multilingue v3** (Resemble AI) — à évaluer **si XTTS v2 ne
    convient pas**. Licence **MIT** : la seule des trois qui laisserait la
    porte ouverte au partage. **23 langues dont le français**, ≈ 0,5 Md de
    paramètres (≈ 2 Go) → tient sur la RTX 4060. La version multilingue v3 est
    bien publiée (dépôts étiquetés `chatterbox-v3`, 2026). **Deux points à
    connaître** : chaque fichier généré porte un **watermark PerTh** (invisible
    mais intégré), et l'éditeur vend aussi un service en ligne.
  - **3. Qwen3-TTS** (Alibaba) — à évaluer **si XTTS v2 ne convient pas**.
    Dépôt `Qwen/Qwen3-TTS-12Hz-0.6B-Base` (21/01/2026), licence
    **Apache-2.0**, **10 langues dont le français**, clonage de voix en
    **3 secondes** de référence seulement, ≈ 0,9 Md de paramètres (≈ 1,8 Go) →
    tient sur la RTX 4060 ; variantes « CustomVoice » (voix prédéfinies) et
    « VoiceDesign » (voix décrite en mots) également en Apache-2.0.
  *Ce qui existe déjà dans NIMM Voix* : bac à sable dédié (`outils/xtts_tts`)
  et script `scripts/tester_xtts.py` (texte français long → **un seul WAV**,
  temps total et temps moyen par phrase), avec un texte de test de
  **7 860 caractères (~8 min)** extrait de l'ouverture de Monte-Cristo
  (domaine public). Le test se fait **dans NIMM Voix, sur la RTX 4060** :
  aucune dépendance ajoutée ici tant que la qualité n'est pas jugée à
  l'oreille.

- [ ] **🎭 Le casting automatique doit MIEUX CONNAÎTRE les personnages pour
  placer les voix** (idée de Laurent, 29/09/2026, à noter pour plus tard). Ses
  mots : « Continuer sur l'idée du casting auto avec détection des rôles par IA.
  Il faudrait qu'elle collecte les infos sur les protagonistes — je ne sais pas à
  quel moment — pour placer les voix au mieux. »
  **Ce qui existe déjà** : la **Passe 1** attribue un locuteur à chaque phrase
  (chapitre par chapitre, fiche en main), la **Passe 2** consolide les
  personnages **et attribue les voix** — elle **réécrit toute la table `voices`**
  du livre, les voix **verrouillées** étant préservées. La table **`cast_fiche`**
  ne porte aujourd'hui que **deux indices par personnage : `genre` (F/H) et
  `age`** — c'est tout ce dont la Passe 2 dispose pour choisir une voix.
  **Ce que l'idée ajoute** : aller chercher **d'autres informations dans le
  texte** — importance du rôle (protagoniste / secondaire / figurant), époque,
  milieu, tempérament, origine — et s'en servir pour choisir **le timbre, l'âge
  et l'accent** de la voix, au lieu du seul couple genre + âge.
  **Les questions à trancher** :
  1. **À quel moment ?** Le moins cher est de le demander **dans le même appel
     que la Passe 1** (le modèle a déjà le chapitre en main) ou dans la
     **Passe 2** (qui voit le livre entier et tient déjà la fiche) ; une
     **troisième passe** serait la plus propre mais coûte un appel de plus
     **par livre** — donc à mesurer avant, comme toujours ;
  2. **Où stocker ?** `cast_fiche` est le bon endroit (deux colonnes de plus, ou
     une colonne de notes en texte libre) — mais attention : le contrôle des
     faits **vérifie les colonnes de cette table**, et il est écrit que « aucun
     point d'entrée ne touche `cast_fiche` » aujourd'hui (constat du 22/09 : la
     fiche n'est **pas** modifiable à la main depuis l'application → à décider si
     on ouvre cette porte) ;
  3. **La brique qui manque avant tout le reste** : le **pool automatique ne
     connaît que Kyutai, Edge et Kokoro** (constat du 27/09/2026 : `POCKET_VOICES`
     n'apparaît pas dans `voice_casting.py`) — **ouvrir le pool aux 157 voix du
     moteur qwentts** est donc la **première** étape utile, avant d'affiner les
     critères. Deux chantiers distincts : **ouvrir le pool**, puis **enrichir la
     fiche** ;
  4. **Ne pas casser les verrous** : la Passe 2 **réécrit** la table `voices` ;
     enrichir la fiche ne doit pas devenir un prétexte à écraser des voix
     choisies à la main (les **6 verrouillés** de 22/11/63, par exemple).
  **Rien n'est décidé** : idée notée, et sa première brique (le pool ouvert à
  Qwen) est déjà une suite connue du 27/09.

- [ ] **🎙️ Choisir un extrait selon l'USAGE : un extrait de DIALOGUE donne un
  clone qui JOUE — pour lire un récit, il faut un extrait POSÉ** (constat
  d'écoute de Laurent, **16/10/2026 au soir**, sur les 3 voix de série clonées le
  jour même). Ses mots : « J'ai écouté quelques passages avec la voix de Thyrion
  et Saul. Ça n'est pas convaincant en lecture. Quelque chose cloche. Je pense que
  comme ça vient d'extraits de **dialogues**, les voix sont dans un **mood
  parlé**, non pas lu. […] Je dois trouver des extraits de voix plus posées. Une
  voix qui vient d'un extrait parlé est difficilement adaptable pour du récit
  type narrateur. »
  **Pourquoi c'est cohérent avec la technique** : le clonage `qwentts.cpp`
  travaille en mode **ICL** (audio **+** texte) — le clone **hérite de la façon de
  dire** de l'extrait, pas seulement de son timbre. Une référence jouée donne donc
  un lecteur qui *joue*.
  ⚠️ **Ce n'est PAS la même question qu'au 18/09/2026**, et il ne faut pas
  confondre les deux : ce jour-là, Laurent cherchait des extraits de **dialogues**
  pour *fabriquer des timbres* (les voix Kokoro par mélange), et la **mélodie**
  (demi-tons) lui donnait raison (**4,77** sur les dix classées « expressives »
  contre **2,87**). Ici, la question est le **comportement de lecture** d'un clone,
  pas le timbre : les deux réflexions ne se contredisent pas, elles parlent de deux
  usages.
  **CE QU'ON A FAIT, PUIS CE QU'ON FERAIT** :
  1. **LA MESURE A ÉTÉ TENTÉE LE MÊME SOIR, ET ELLE NE TRANCHE PAS** — c'est écrit
     ici pour que la piste ne soit **pas** relancée à l'aveugle. Outil de l'atelier
     NIMM Voix `scripts\mesurer_expressivite_voix.py` (mélodie en demi-tons,
     dynamique, part de parole) appliqué aux **3 extraits de série** ET à
     **trois témoins de NARRATION** : deux extraits CML-TTS qui lisent du domaine
     public et `Maya_normale`. Verdict : **les deux familles se recouvrent** —
     séries **3,68 / 2,57 / 4,80** de mélodie, contre **3,03** et **5,84** pour les
     CML-TTS et **4,67** pour Maya. Autrement dit : **Maya, qui LIT un roman, est
     plus « mélodique » que Thyrion et Sersei**. Le repère de l'outil (« < 1,5 =
     lecture posée ; > 2,5 = voix qui joue ») **ne classe donc pas** ces fichiers,
     et les trois familles ne sont pas comparables à la lettre (micro différent,
     humain contre synthèse, textes différents). **Conclusion honnête : ce n'est
     PAS la variation de hauteur qui fait « clocher » la lecture.**
  2. **Chercher le BON indicateur**, si on veut chiffrer un jour : le **débit**
     (mots ou syllabes par seconde), la **prosodie** (les phrases courtes et
     tombantes d'une réplique jouée) ou l'**articulation** — sans rien promettre
     avant de l'avoir mesuré. C'est la leçon du soir : *une mesure qui ne tranche
     pas est déjà une information*.
  3. **Juger un clone sur un passage de RÉCIT avant de l'entrer au catalogue** —
     c'est **la leçon principale** : le lot d'écoute actuel ne fait dire qu'**une
     phrase de contrôle** (221 caractères), ce qui ne dit rien de la tenue d'une
     voix sur un livre. À ajouter au protocole : le clone doit lire un extrait de
     récit (narration **et** dialogue), et c'est cette écoute-là qui décide.
  *État actuel* : les 3 voix restent **en place** (décision de Laurent), à
  **0 étoile** donc hors casting automatique, et **rien n'a été committé**.


### Question de Laurent (21/10/2026) : « le moteur lit *thym mais de romarin* — c'est un souci du moteur ? »

**Réponse courte : oui, c'est le moteur — une limite mesurée du modèle Qwen, ni
notre texte ni une voix.**

- **Notre texte n'y est pour rien** : `_clean_text` (`modules/tts.py`) rend la
  phrase **mot pour mot** (« écrit » et « envoyé » sont identiques — mesuré par
  `_essais/_verifier_texte_thym.py`), et la table de prononciation
  (`modules/prononciation.py`) ne s'applique **qu'à Kokoro et Piper** : Qwen
  reçoit le texte tel quel.
- **Le moteur ne connaît pas le mot « thym »** : il **prononce son m muet** et
  se trompe sur la nasale. Mesure du même jour : « Le thym pousse au soleil. »
  relu par Whisper donne **« Le temps pousse au soleil »** (et « le tampousse »
  sur une autre voix) ; sur **8 voix Qwen sur 8**, le mot sort en « temps /
  tins / tam / utam » — jamais « thym ».
- **Le « mais » est une collision de voisinage** : [tɛ̃m] + « et » [e] =
  **[tɛ̃mɛ]**, soit « thym-mé », qui s'entend « thym **mais** ». Laurent l'a
  entendu sur **quasiment toutes les voix** : c'est donc le **texte** (le mot
  rare) qui décide, pas la voix.
- **Ce qui varie d'un clic à l'autre** : le moteur est réglé à `TEMPERATURE` =
  **0,9** (`qwentts_service/servir_qwentts_cpp.py`, `NIMM_QWENTTS_TEMPERATURE`)
  — il **tire au sort** à chaque génération. Même voix + même texte peuvent
  donner « mais » une fois et « et » la fois suivante. *Conséquence de méthode,
  écrite pour le tri des voix* : **un défaut entendu une seule fois n'est pas un
  verdict** — recliquer ▶ avant de noter une voix.

**Décision de Laurent (21/10/2026) : on GARDE la phrase** dans le lot 2 (« Elle
a acheté un bouquet de thym et de romarin. ») — c'est un **révélateur de
robustesse** utile, le mot est rare dans les livres, et il ne faut **pas**
l'imputer à une voix. *Outils de mesure* : `_essais/_verifier_texte_thym.py`
(ce que reçoit le moteur), `_essais/_diagnostic_thym_20261021.py` (4 variantes,
2 voix, Whisper), `_essais/_balayage_thym_20261021.py` (8 voix) ; WAV et rapport
dans `_essais/thym_20261021/`.


### Question de Laurent (21/10/2026) : « Margot et Léonie, c'est la même voix ? »

**Réponse courte : NON — deux voix différentes. Mais l'impression est légitime,
et elle vient d'un défaut de la référence de Margot, pas d'un doublon.**

1. **Ce ne sont pas les mêmes fichiers** : les deux WAV de
   `qwen_tts_service\voix\` ont des empreintes MD5 et des textes différents, et
   viennent de **deux livres LibriVox différents** — `MLS_3204_F` = « Le Mystère
   de la chambre jaune », chapitre 6 (lu par **Naf Brusa**) ; `MLS_3698_F` =
   « Les Maîtres sonneurs », veillée 16 (lecture collective, dont **Ezwa**).
   Deux identifiants MLS distincts, donc deux lecteurs distincts au catalogue.

2. **Mesure à l'oreille de la machine** — empreinte de locuteur (états cachés de
   `facebook/w2v-bert-2.0`, **déjà dans le cache Hugging Face**, aucun
   téléchargement), moyennée par audio puis comparée en cosinus **après
   centrage sur le lot** (sans centrage, toutes les voix de femme sortent
   au-dessus de 0,98 et le test ne discrimine rien — première leçon du jour) :
   **3204 / 3698 = 0,012**, soit le **30ᵉ rang sur 66 paires** (médiane −0,101).
   Calibration sur des cas connus : **deux moitiés du même enregistrement**
   donnent **0,375 à 0,862** (médiane 0,622). L'écart est sans ambiguïté.

3. **Pourquoi elles se ressemblent quand même** : ce sont les **deux voix les
   plus graves du lot** (f0 médian ≈ 173 Hz pour Léonie, 171 Hz pour Margot, là
   où le lot va de 175 à 223 Hz) et toutes deux au débit posé. Deux timbres
   voisins, ce n'est pas un doublon — c'est un **choix de distribution** à faire
   (ne pas donner les deux à deux personnages du même livre).

4. **Le vrai défaut, lui, est mesuré sur Margot** — sa référence est la plus
   abîmée des douze :
   - **6,98 % de son énergie sous 60 Hz**, avec des pics à 47-53 Hz (un
     ronflement d'enregistrement), contre **0,01 à 0,21 %** pour neuf des onze
     autres (seule **Bernadette** approche, à 2,79 %) ;
   - **parole à −28,1 dBFS**, la plus faible du lot (−23 à −25 dBFS ailleurs) ;
   - **540 ms de silence en tête** (le lot est recadré à 100 ms).
   Un ronflement grave + une référence faible = un clone **mate et peu typé**,
   qui « gomme » la personnalité de la voix — c'est très probablement ce que
   l'oreille de Laurent a entendu.

**Outils** (tous dans `_essais/`, lecture seule, jetables) :
`_identifier_doublons_mls_20261021.py` (empreintes des 12 références +
calibration), `_empreinte_clones_20261021.py` (même test sur les clones du lot),
`_comparer_timbre_voix_20261021.py` (MFCC, première passe),
`_comparer_clones_20261021.py`, et le montage d'écoute
`_essais/COMPARAISON_LEONIE_MARGOT_20261021.wav` (Léonie, Margot, Léonie,
Margot, clone Léonie, clone Margot).

**À décider (niveau 3, rien n'a été touché)** : soit **refaire la référence de
Margot** côté NIMM Voix (coupe-bas vers 80 Hz + niveau de parole ramené au profil
du lot), soit **retirer Margot** du catalogue. Tant que la décision n'est pas
prise, la voix reste **en place, à 0 étoile** (donc hors casting automatique).

**Rappel de méthode** : deux timbres peuvent se ressembler **sans** être le même
lecteur, et deux extraits d'un **même** lecteur peuvent sonner différemment
(prise de son, époque, nettoyage). C'est l'**empreinte** qui tranche, pas
l'impression d'une écoute — ni l'inverse : l'empreinte ne dit rien de
l'**usure** d'une voix sur un livre entier.

**Suite, décidée par Laurent le 21/10/2026 après écoute du montage** : « J'entends
une légère différence ; on va pitcher une des deux voix, dans NIMM Voix, pour les
différencier plus clairement. » Décision d'atelier : **le pitch se fait sur la
RÉFÉRENCE, côté NIMM Voix, avant re-clonage** (le clone hérite alors de la
hauteur, avec une prosodie cohérente).

Ce que la mesure ajoute, et qui explique l'écoute de Laurent :

- **L'écart réel n'est que de 0,2 demi-ton** sur les références (173,4 Hz contre
  171,3 Hz, soit 2,1 Hz) — autant dire rien : l'oreille commence à séparer deux
  voix vers **1 demi-ton**, et 2 demi-tons donnent une différence nette.
- **Ce n'est pas un cas isolé** : les douze voix du lot forment **deux paquets**.
  Six voix entre **171 et 188 Hz** avec des écarts de **0,07 à 0,64 demi-ton**
  (Margot 171,3 / Léonie 173,4 / Germaine 177,9 / Denise 178,7 / Élise 180,9 /
  Rose 187,7), puis six entre **203 et 222 Hz**. Le paquet grave est donc à la
  même hauteur — c'est là que le pitch sera utile, voix après voix.
- **Le clone remonte déjà la voix** : Margot clone ≈ 181 Hz contre ≈ 165 Hz pour
  sa référence, Léonie clone ≈ 170 Hz. L'écart entendu dans l'application
  (≈ 1,1 demi-ton) est donc un peu plus grand que celui des références, sans être
  franc.
- **Cible proposée : +2 demi-tons sur Margot** (171 → 185 Hz en référence,
  ≈ 204 Hz en clone, contre 170 Hz pour Léonie : l'écart devient franc sans
  caricature). Repères de l'application : **+8 Hz = 1 demi-ton**, réglage borné à
  **±6 demi-tons** (`_hz_to_semitones`, `modules/tts.py`), et le pitch-shift
  existant passe par **Rubber Band** (`pedalboard`, durée préservée) — pas par le
  vocodeur de librosa, jugé caverneux à l'oreille.

**Fichiers d'écoute** (rien n'a été modifié dans le catalogue) —
`Extraits de voix\Controle_Margot_Leonie_20261021\` :
`MARGOT_PITCH_SUR_LE_CLONE.wav` et `MARGOT_PITCH_SUR_LA_REFERENCE.wav`
(Léonie témoin, puis Margot à 0 / +1 / +1,5 / +2 demi-tons, même traitement que
l'application). Outils : `_essais/_pitch_quelle_voix_20261021.py` (écarts en
demi-tons) et `_essais/_variantes_pitch_margot_20261021.py` (les variantes).

**Rappel utile pour le casting** : NIMM ePub sait **déjà** décaler la hauteur
**par personnage** (slider −20 à +20 Hz dans la fiche de casting), et l'interface
propose une hauteur libre quand deux personnages partagent la même voix
(`_pitchPartageLibre`, `frontend/app.js`). En revanche elle **ne prévient pas**
quand deux voix *différentes mais très proches* se retrouvent dans le même livre
— c'est exactement le cas Léonie / Margot, et une piste d'amélioration pour plus
tard.


## 🟡 Priorité 3 — Robustesse & architecture

- [ ] **Centraliser le découpage en phrases**
  **Quatre** implémentations coexistent : `_buildSentences` (app.js),
  `_split_sentences` (main.py), `_split_chapter_sentences` (voice_casting.py) et
  `modules/decoupage.py` — cette dernière porte la règle de **référence**,
  recopiée **mot pour mot** dans la page (le test compare les deux listes de
  verbes de parole). Risque de divergence silencieuse à chaque évolution de règle
  → une seule fonction partagée + tests.
  *(Relevé du 22/09/2026, audit de la documentation : les quatre existent
  toujours. La page porte en plus la règle du **mode dialogue**, pour la
  recherche et la carte des morceaux.)*

- [ ] **Suite de tests automatisés + CI**
  *Une partie est faite (21/09/2026)* : la suite existe et se lance en
  double-clic — `LANCER_TOUS_LES_TESTS.bat`, **39 tests** (22 JavaScript +
  17 Python) au vert le 22/09/2026 — avec sa leçon : un test absent de la liste
  du lanceur **ne tourne jamais** (`test_attribution_criteres.py` avait dérivé
  sans que rien ne le signale). *Ce qui manque encore* : la **CI** (GitHub
  Actions sur les fichiers Python/JS).
  *Relevé du 22/09/2026, audit de la documentation* : **35 tests Python** vivent
  encore **hors** du lanceur global — c'est exactement le piège du 21/09 (un test
  absent de la liste **ne tourne jamais**, et il dérive sans que rien ne le
  signale). Plusieurs n'ont besoin d'**aucun moteur** (`test_cache_audio.py`,
  `test_pwa_manifeste.py`, `test_requirements.py`, `test_estimation_cout.py`
  paraissent dans ce cas) : les trier et les ajouter au lanceur est un petit
  chantier à part entière. La liste complète s'obtient avec
  `python test_voix/_auditer_documentation.py` (section 5).

- [ ] **Découper les gros fichiers en modules**
  Tailles relevées le **22/09/2026** (audit de la documentation) :
  `frontend/app.js` **6 109 lignes**, `main.py` **2 572**,
  `modules/voice_casting.py` **1 908**, `modules/tts.py` **1 371** — les
  « ~1900 lignes » et « ~900 lignes » écrites ici dataient de la création de
  l'item. À découper quand la navigation dans le code devient pénible ; le
  chiffre fait maintenant jalon, donc l'item est **mesurable**.

- [ ] **Hygiène du dépôt : clés d'API en clair, dépendances non figées, doc
  en retard** (constat de l'atelier NIMM Voix, 12/09/2026).
  (1) **Clés d'API — AUDIT FAIT le 12/09/2026, rien ne fuit.** Vérifié :
  `data/config.json` (clés Gemini, Mistral, DeepSeek) et `test_voix/cles_api.txt`
  sont **ignorés** par Git **et n'ont jamais été committés** (contrôle sur tout
  l'historique) ; les **valeurs réelles** des 3 clés ont été cherchées dans tous
  les fichiers suivis → **aucune correspondance**. Le dépôt GitHub est **privé**,
  ce qui protège aussi le reste. **Trous colmatés le même jour** : les EPUB
  étaient **suivis par Git** (13 livres + couvertures, dont un roman contemporain,
  sous droits) → **retirés du suivi** (fichiers conservés sur le disque) et
  `data/library/` désormais **ignoré** ; idem pour les extraits de livres
  (`test_voix/resultat_*.json`), les .wav de test, les `*.bak_*` et
  `server_pid.txt`. **À savoir** : les anciens EPUB restent dans l'**historique**
  Git (normal) — sans conséquence tant que le dépôt reste **privé** ; si un jour
  il devient public, nettoyer l'historique **avant** (`git filter-repo`/BFG).
  *Reste optionnel* : lire les clés depuis des **variables d'environnement**
  dans `modules/config.py` (avec `data/config.json` en repli).
  *Garde-fou automatique ajouté le 17/09/2026* : `test_voix/test_pas_de_secrets.py`
  contrôle ce que Git emporterait (fichiers suivis **+** nouveaux non ignorés) :
  clés d'API écrites en clair (`sk-`, `hf_`, `gsk_`, `AIza`, jeton `Bearer`),
  fichiers sensibles suivis, audio / EPUB / base SQLite versionnés, environnements
  Python des moteurs, extraits de référence NeuTTS. **Honnêteté** : sa première
  version ne détectait rien — le motif cherchait `sk_` alors que les clés
  s'écrivent `sk-` ; le trou a été trouvé en collant une **fausse clé** dans un
  fichier d'essai (non détectée → motif corrigé → détectée, fichier supprimé).
  Leçon : un garde-fou qui dit « OK » doit être **éprouvé par un cas faux**.
  (2) **Dépendances non figées — FAIT le 12/09/2026.** Deux fichiers créés :
  `requirements.txt` (racine : les 14 paquets du **lecteur**, Python 3.14) et
  `kyutai_service/requirements.txt` (les 11 paquets du **moteur**, Python 3.12 +
  PyTorch build CUDA 12.8, avec la commande d'installation). Les versions sont
  exactes et **vérifiées automatiquement** contre l'environnement en service par
  `test_voix/test_requirements.py`. Réinstallation sur une autre machine :
  `python -m pip install -r requirements.txt`.
  (3) **Doc en retard sur le code** — *traité en grande partie le 12/09/2026*
  à l'occasion du 4ᵉ moteur : la section « modules/tts.py » décrit désormais
  les quatre moteurs (Edge, Kokoro, Piper, Kyutai) et la section
  « Dépendances Python » liste kokoro-onnx (+ onnxruntime), piper-tts,
  soundfile, pedalboard, imageio-ffmpeg, httpx et pydantic, plus
  l'environnement séparé du moteur Kyutai. Reste à vérifier au fil de l'eau.

- [ ] **ARCHITECTURE.md — découper le chapitre « Logique TTS — app.js », devenu
  trop gros pour l'audit** (constaté le 24/09/2026 : **524 lignes**, contre un
  seuil de **500** ; l'audit documentaire écrit « un sujet de trop, ou des titres
  manquants »). C'est une alerte de **structure**, pas une erreur : le contenu est
  juste, il est simplement trop long pour un seul `###` — la mise à jour du soir
  (pause des sauts de ligne) l'a fait passer de 485 à 524. Remède probable :
  promouvoir une de ses sous-parties en `###`, en mettant le **sommaire** à jour
  en même temps (`_verifier_faits_architecture.py` compte les sujets,
  `_auditer_documentation.py` contrôle le plan du dossier). **Aucun effet à
  l'usage** : chantier de documentation, à faire un jour de calme.

- [ ] **`test_voix/test_voix_ecoutables.py` a dérivé : il n'a pas suivi les
  décisions de fin septembre** (relevé le **16/10/2026**, en passant la
  garde-robe de 201 à 204 voix — **aucun code n'est en cause**). Trois de ses
  contrôles échouent : (1) il exige que **Kyutai, XTTS et NeuTTS** soient *les
  seuls* moteurs suivis, alors que le lecteur suit aussi **Pocket** et **Qwen**
  depuis la fin septembre ; (2) il exige que **toutes** les voix
  `FRENCH_VOICES + KOKORO_VOICES + PIPER_VOICES` — soit **110** aujourd'hui —
  soient proposées par `/api/voices`, alors que **Kokoro a été retranché des
  menus le 29/09/2026** (décision écrite : 94 doublons avec Qwen) et que seules
  **16** (12 Edge + 4 Piper) sortent ; (3) son contrôle de la « mémoire de 5 s »
  (il compare deux objets de l'état des moteurs) échoue aussi — **la cause reste
  à établir**, elle n'est pas dans les catalogues de voix. **Ce n'est pas une
  régression de l'application** : le test a été écrit le **14/09/2026**, avant
  ces décisions. *À faire un jour de calme* : réécrire ses contrôles **1, 2 et
  3** pour qu'ils expriment les règles **d'aujourd'hui** (cinq moteurs suivis ;
  Kokoro **volontairement** absent des menus ; la mémoire de 5 s vérifiée
  autrement), puis vérifier qu'il ne fait plus échouer la suite pour de mauvaises
  raisons.

## ♿ Accessibilité — chantier ouvert le 15/09/2026 (avec Nando)

**Pourquoi maintenant** : Nando rejoint le projet comme relecteur (invitation
envoyée le 15/09/2026). Il est **aveugle** et travaille au **lecteur d'écran**.
Il peut déjà lire le code et juger l'architecture, mais il ne pourra pas
**utiliser** NIMM ePub tant que ce chantier n'est pas fait — et c'est lui qui
saura le mieux dire ce qui manque. À mener **par petites étapes, avec lui**.

**État des lieux, mesuré le 15/09/2026** (il y a déjà un début, ce n'est pas un
désert) :
- `frontend/index.html` : `<html lang="fr">` ✓, **34 `aria-label`**,
  **5 `aria-modal`**, **13 `role`** (dont les fenêtres en `role="dialog"`) ;
- **36 boutons**, dont la plupart portent un **texte visible** (donc lus) — le
  seul à surveiller est la croix de la recherche (`#search-clear-btn`) ;
- **manques identifiés** : aucune **alternative textuelle** sur les couvertures
  de livres (elles sont créées par `app.js`, aucun `alt=`) ; **aucun `aria-live`**
  (le changement de chapitre, l'état de lecture, la coupure réseau, les erreurs
  ne sont **jamais annoncés**) ; **structure de titres très pauvre** (2 titres
  seulement) alors que la navigation par titres est le premier outil d'un
  lecteur d'écran ; **aucun piège de focus** dans les 5 fenêtres modales ;
  **focus visible** peu travaillé (3 règles `:focus`) ; pas de
  `prefers-reduced-motion` (l'animation « glitch » du curseur) ;
  **0 `tabindex`**.
- Ce que Laurent dit bien : **rien de tout cela n'est nécessaire pour lire et
  comprendre le code** — c'est un chantier d'interface, à faire à part.

**Pistes, par ordre d'utilité** (à discuter avec Nando avant de commencer) :
1. **Annonces (`aria-live`)** : dire à voix haute le chapitre en cours, l'état
   de la lecture (chargement / lecture / pause), la reprise après coupure
   réseau, et les erreurs ;
2. **Alternatives textuelles** des couvertures (« Couverture de <titre>, de
   <auteur> ») ;
3. **Structure de titres** (`h1` de page, `h2` par section, `h3` par fenêtre)
   pour permettre la navigation rapide ;
4. **Fenêtres modales** : piège de focus, retour du focus au bouton d'origine,
   fermeture au clavier (`Échap`) ;
5. **Labels** des rares boutons-icônes, **focus visible** net partout,
   `prefers-reduced-motion` pour l'animation du curseur ;
6. Le **test de référence** : NVDA (gratuit, Windows) — et, si possible, un
   parcours complet « ouvrir un livre, lancer la lecture, changer de chapitre,
   changer une voix ».


## 🟢 Priorité 4 — Produit

- [ ] **Un tableau de bord des moteurs de voix** (idée du 21/09/2026) — qui
  tourne, **depuis quand**, quelle mémoire, quel moteur est « attendu » et lequel
  dort. L'information existe déjà (le voyant **🛠️ Réparer**, `/api/moteurs`, les
  journaux de chaque service) mais elle est **dispersée** : sur le PC il faut
  ouvrir les fenêtres des moteurs, et sur le téléphone seul le voyant parle. Ce
  serait le premier endroit où regarder quand « quelque chose cloche sans qu'on
  sache quoi ». À faire **après** ce qui sert tous les jours : niveau 4.

- [ ] **Exporter un livre en MP3 (livre audio figé, avec le casting validé)** —
  idée de Laurent, 15/09/2026, pour plus tard : « si j'arrive à un résultat
  satisfaisant, je voudrais pouvoir exporter le livre complet avec les voix
  castées en MP3, pour le réécouter sans repasser par NIMM ePub — l'avoir
  comme un vrai livre audio ».
  **Avis : idée très pertinente, et presque rien à inventer** — tout est déjà
  là : les voix castées sont en base (table `voices`), l'audio de chaque phrase
  est déjà synthétisé et **mis en cache** (`data/tts_cache/`), et **ffmpeg est
  déjà embarqué** (`imageio-ffmpeg`) pour assembler et encoder.
  *Découpage proposé* : (1) un bouton « Exporter en MP3 » (fenêtre du casting
  ou fiche du livre) ; (2) génération **en tâche de fond** avec avancement ;
  (3) sortie dans `data/exports/<livre>/` — **un MP3 par chapitre**, un
  `playlist.m3u`, et les métadonnées (titre, auteur, numéro de piste) dans
  l'ID3, pour que le livre apparaisse proprement dans un lecteur audio.
  *Ce qui décide de la durée* : les phrases **déjà écoutées** sortent du cache →
  aucun calcul de synthèse, il ne reste que l'assemblage et l'encodage MP3
  (ffmpeg, très rapide) : **quelques minutes** pour un livre entier. Pour un
  livre **jamais écouté**, il faut synthétiser — et là, **mesure du 15/09/2026**
  (voix Bertrand, RTX 4060) : XTTS produit l'audio **×3,3 plus vite que le temps
  réel** (8,3 s de calcul pour 27,4 s d'audio ; ×2,4 sur les phrases courtes,
  ×3,4 au-delà de 100 caractères). Autrement dit **1 h de livre ≈ 18 min de
  calcul** et **10 h ≈ 3 h**, ce qui se lance très bien le soir. *(Estimation
  précédente de « 30 h pour 10 h » : fausse, corrigée le 15/09/2026 — le « ×3 »
  du mémo XTTS voulait dire « 3 fois plus rapide », pas « 3 fois plus lent ».)*
  *Points d'attention* : (1) **licence** — l'audio produit par **XTTS v2** est
  sous **CPML** (usage privé, **pas de partage public**) ; celui de **Kyutai**
  est en **CC BY** (partageable avec attribution) → l'export est destiné à
  l'**usage personnel** ; (2) les fichiers exportés **ne doivent pas entrer dans
  Git** (comme les livres) ; (3) après un export, un changement de voix **ne
  s'y applique pas** : il faut réexporter ; (4) ajouter `data/exports/` au
  `.gitignore` avant toute mise en public.
  *Bonus* : c'est aussi la réponse au cache audio — un livre exporté ne dépend
  plus ni du cache ni du serveur, et s'écoute partout (voiture, baladeur).
  ⏸ **Décision de Laurent, 20/09/2026 : ON ATTEND.** « Pour l'export MP3, on
  attend que j'aie des voix très bonnes, il y a encore quelques-unes à régler
  avant la touche finale d'export en MP3. » L'item reste **ouvert, sans date** :
  c'est la qualité des voix qui décidera du moment. Rien d'autre à faire ici
  d'ici là — le découpage proposé ci-dessus reste valable.
  *Format retenu par Laurent, 25/09/2026 : le **m4b**, pas « un MP3 par
  chapitre + `playlist.m3u` ».* Un **m4b** est **un seul fichier** portant ses
  **chapitres**, sa pochette et ses métadonnées : on le copie sur le téléphone
  ou le baladeur et le chapitrage comme la reprise sont gérés par le lecteur,
  au lieu d'une playlist à comprendre. `ffmpeg` (déjà embarqué) sait le
  produire — seul le **conteneur de sortie** change, le découpage proposé
  ci-dessus reste valable. *Source de l'idée* : `DrewThomasson/ebook2audiobook`
  (Apache-2.0, 20,2 k étoiles), dépôt de référence « EPUB → livre audio avec
  chapitres et métadonnées » — il sert de **modèle à regarder**, rien à
  installer, aucun code repris. *La décision « ON ATTEND » ci-dessus ne change
  pas* : c'est la qualité des voix qui fixera la date, le format est simplement
  tranché d'avance.



- [ ] **Réglages par profil** (voix/vitesse par défaut, taille de police,
  thème) — la progression est déjà par utilisateur, pas les préférences.

- [ ] **Surveiller la qualité des voix Edge « trop robotiques »** (signalée
  par Laurent) — Kokoro répond en partie ; à confirmer sur plusieurs
  personnages.

- [ ] **Gard « citation ouverte »** : surveiller les tirets de dialogue
  coupés par un `!`/`?` interne (pas encore rencontré en pratique).

## 🌍 Diffusion / partage — idée de Laurent (14/09/2026, à ouvrir dans quelques jours)

*« On verra ce qu'on peut mettre en place pour diffuser tout ce travail… je
pense qu'on n'a pas à rougir par rapport à la concurrence, et j'aimerais bien
partager tout ça plutôt que de le garder juste pour ma famille et moi. »*

**La distinction à poser d'emblée — ce sont deux choses très différentes :**

1. **Le logiciel** (NIMM ePub) : c'est le code de Laurent, il peut le partager
   comme il l'entend (dépôt public, licence libre, documentation d'installation
   pour d'autres). Rien ne l'en empêche.
2. **Les livres audio produits** : eux dépendent du **texte source**.
   - Œuvre du **domaine public** (Monte-Cristo, Notre-Dame de Paris, Gide,
     Verne, Hugo…) → diffusion libre, sans problème.
   - Œuvre **sous droits** (des romans contemporains sous droits…) → **diffusion
     impossible**, même en possédant l'ouvrage : posséder un exemplaire autorise
     un usage privé, pas une mise à disposition du public.
   → Le partage public ne portera donc que sur des œuvres libres de droits — ce
   qui laisse déjà un très vaste répertoire, et la bibliothèque de Laurent en
   contient beaucoup.

**Points à trancher au retour (rien n'est décidé) :**
- Partager en priorité **le logiciel** (pour que d'autres fabriquent leurs
  propres livres audio), des **livres audio du domaine public**, ou les deux ?
- Si le dépôt devient public : **quelle licence** (MIT ? GPL ?) et quelle
  documentation pour quelqu'un qui ne connaît pas Python ?
- Plateformes envisageables : GitHub (code), Internet Archive / LibriVox /
  YouTube (audio libre de droits), ou un site dédié.
- ⚠️ **AVANT toute mise en public du dépôt** : nettoyer l'**historique Git**
  (voir l'item « hygiène du dépôt » ci-dessus — des EPUB sous droits y sont
  présents). À faire **avant** le premier `git push` public, avec
  `git filter-repo` ou BFG.
- Ce qui donne au projet sa valeur propre, à mettre en avant : le **casting
  automatique par IA** (une voix par personnage, cohérence préservée dans les
  sagas), les **quatre moteurs de voix** (Edge, Kokoro, Piper, Kyutai), la
  **cascade de secours** (aucun passage perdu) et le **coût maîtrisé**
  (~3 centimes pour 1 000 phrases).

- [ ] **Installeur complet, à la façon de NIMM** (idée du 14/09/2026, à faire
  plus tard) : un seul `INSTALLER_NIMM_EPUB.bat` qui enchaîne tout sur une
  machine neuve — détecter Python (et le proposer en installation automatique
  via `winget`, comme le fait `INSTALLER_NIMM.bat`), créer l'environnement,
  installer les dépendances, télécharger les voix locales, puis annoncer
  « c'est prêt, lance START.bat ». `INSTALLER_VOIX_LOCALES.bat` (livré le
  14/09/2026) resterait le recours pour le cas « il ne manque que les voix ».
  Pour Linux, NIMM dispose d'un `INSTALLER_NIMM.sh` : à prévoir seulement si un
  partage Linux devient d'actualité — aujourd'hui, seuls des `.bat` existent
  ici.
  **Consigne de Laurent (14/09/2026)** : le moteur Kyutai (≈ 3,8 Go de mémoire
  vidéo, carte NVIDIA obligatoire) est **inutilisable sur un simple portable** →
  l'installeur ne doit le **proposer que si le matériel détecté le permet**
  (carte NVIDIA **et** mémoire vidéo suffisante), avec un message clair dans le
  cas contraire : les trois autres moteurs de voix fonctionnent sans. Piste de
  détection : `nvidia-smi`, présent avec tout pilote NVIDIA, donne le nom de la
  carte et la mémoire vidéo.

- [ ] **Retirer les livres de l'historique Git** — AVANT toute mise en public.
  **Décision de Laurent (14/09/2026) : repartir d'un dépôt neuf** — « les
  commits antérieurs n'apporteront rien de spécial au dépôt » : ils seront donc
  abandonnés à ce moment-là, ce qui efface les 22 livres **et** l'historique de
  développement d'un seul coup.
  Les deux méthodes, pour mémoire :
  **(A)** réécrire l'historique (`git filter-repo` ou BFG) puis **forcer** la
  mise à jour sur GitHub : les 32 identifiants de commits changent et GitHub
  peut conserver un temps des objets devenus inaccessibles ;
  **(B)** **repartir d'un dépôt neuf** : un seul commit initial à partir de
  l'état actuel, poussé dans un dépôt neuf — radical, sans résidu, mais
  l'historique de développement est perdu (l'essentiel est déjà raconté dans
  BACKLOG.md et ARCHITECTURE.md).
  Recommandation : **(B)**, seule méthode garantie de ne rien laisser derrière.

## ⚪ Actions utilisateur (pas du code)

- [ ] **Tester le casting enrichi (Kokoro + seuil 8)** sur un nouveau livre
  dès que les crédits sont rechargés.
  *Barème vérifié le 22/09/2026* : un livre neuf coûte **0,06 € à 1,41 €** selon
  sa taille (estimation de l'application, calibrée sur une facture Google réelle
  — Shantaram, 30 293 phrases, facturé **0,98 €**). Le livre le plus petit à
  caster ici est « Marathoniens » (3 583 phrases ≈ **0,17 €**) ; le plus gros
  jamais casté est le **Tome 1 du Comte** (4 791 phrases ≈ **0,26 €**).
  ⚠️ Et **activer le mode dialogue AVANT**, pour un livre neuf : le prix est le
  même (±1 %), et l'attribution est juste du premier coup.

- [ ] **📡 Tailscale : deux gestes qui évitent une panne** (relevé le
  20/09/2026, après deux jours de connexion difficile depuis le téléphone).
  1. **Désactiver l'expiration de la clé de ce PC** dans la console Tailscale
     (Machines → `desktop-j60c3lb` → *Disable key expiry*) : elle **expire le
     24/10/2026** et, ce jour-là, l'ordinateur **sort du tailnet** — plus aucune
     appli ne serait joignable, sans qu'on comprenne pourquoi.
  2. **Vérifier la résolution de nom sur le téléphone** : le **DNS sécurisé**
     de Firefox (Paramètres → Vie privée → DNS sécurisé → **Désactivé**) et, sur
     Android, « **DNS privé** » qui ne doit pas viser un fournisseur
     (Cloudflare/NextDNS). C'est **déjà la cause identifiée** d'un problème
     identique (voir ARCHITECTURE, « DNS sécurisé ») : le nom `*.ts.net` ne se
     résout plus **même VPN actif**, alors que tout ce qui passe **par l'IP**
     continue de marcher (le launcher, par exemple).
  *Le diagnostic complet (ce qui marche en IP, ce qui échoue en nom, et les
  commandes de contrôle) est écrit dans ARCHITECTURE.md — mémo « l'appli ne
  s'affiche pas depuis le téléphone ».*

---

## ✅ Déjà livré (pour mémoire)

- **🧹 LA « COPIE POUR CLAUDE » EST RETIRÉE — ✅ FAIT le 16/12/2026** (décision de Laurent : « si je l'utilise c'est avec Claude version Windows, donc je peux lui donner le dossier directement, plus besoin de ça »). **Ce qui a disparu** : le script `_synchroniser_copie_claude.py`, son lanceur `SYNCHRO_COPIE_CLAUDE.cmd`, la liste `copie_pour_Claude_liste.txt`, le dossier `copie_pour_Claude/` (76 fichiers, ~3 Mo, hors Git), les deux tests `test_copie_claude.py` et `test_secrets_copie_claude.py`, ses **trois lignes dans `test_voix/LIRE_MOI.md`**, son entrée dans le plan du dossier d'`ARCHITECTURE.md`, la ligne de `.gitignore` qui l'ignorait, le point 9 des pièges de `CARTE_DU_CODE.md`, et la consigne de fin de session de `.clinerules` (Partie A, passée en **version du 16/12/2026** — **le même retrait est à répercuter dans l'atelier NIMM Voix**). **Gardé** : `copie_pour_Claude_notes.md` (des **notes techniques** historiques — Q8_0, les nombres en lettres… —, ce n'est pas l'outil), `_extraire_backlog_ouvert.py` et `BACKLOG_ouvert.md`, et les traces dans le BACKLOG et le JOURNAL. Sur demande de Laurent, périmètre confirmé avant de supprimer. **Leçon du soir** : le dossier `copie_pour_Claude/` a résisté à la suppression (vidé de ses fichiers, mais Windows refusait le dossier) — c'était un **dossier synchronisé** (la synchro le tenait ouvert) ; **Laurent l'a supprimé à la main**. `_verifier_faits_architecture.py` est repassé à **0 écart**.

- **🗺️ LA « CARTE DU CODE » — ✅ FAIT le 16/12/2026, à la demande de Laurent** : « est-ce qu'un fichier qui décrit les fonctions principales t'aiderait ? » — **oui** : ce dépôt est trop gros pour une recherche plein texte (l'outil de recherche global a expiré à 30 s le 16/12/2026 ; BACKLOG 780 Ko, ARCHITECTURE 426 Ko), et `ARCHITECTURE.md` dit **pourquoi** chaque chose existe, pas **où** aller vite. **Ce qui a été créé** : `CARTE_DU_CODE.md`, **une page** — le trajet d'une phrase de bout en bout, les grandes zones de `frontend/app.js` (dont ses bandeaux de section), le tableau des **réglages par livre** (colonne + route + bouton), les tables de la base, les modules, les tests et leurs pièges, neuf pièges qui coûtent du temps, où lire la suite. **Chaque repère est un nom EXACT** (`fichier` → `fonction/route/colonne/id`), et c'est ce qui la rend sûre : `test_voix/test_carte_du_code.py` relit la carte et **échoue si un fichier ou un nom cité n'existe plus** (aujourd'hui **93 repères** sur **19 fichiers**) — une carte périmée coûterait plus cher qu'aucune carte. Déclarée dans `lancer_tous_les_tests.py`, `test_voix/LIRE_MOI.md`, `CONTRIBUER.md` (tableau des documents) et le haut d'`ARCHITECTURE.md` ; **une ligne ajoutée dans `.clinerules`** (Partie B, section Architecture) pour que la carte soit lue **avant** de chercher.

- **🎧 « LECTEUR UNIQUE » SUR UN LIVRE DÉJÀ CASTÉ — ✅ FAIT le 16/12/2026** (idée de Laurent : « ça me permettra de tester les qualités des voix sur du long terme »). Un livre casté se lit maintenant de **deux** façons, sans rien refaire ni repayer. **Le drapeau** : `books.multi_voice_enabled` devient le **mode de lecture** (`1` = voix multiples, `0` = lecteur unique) ; `cast_status` reste le marqueur « casté ou non ». **La route** : `PUT /api/books/{id}/multi_voice` (`main.py`, même forme que `narrateur_par_chapitre`), qui n'écrit **que** ce drapeau et **refuse (400)** de passer en voix multiples un livre non casté. **La règle, une seule** (`frontend/app.js`) : `_estLecteurUnique()` → `_voiceForSentence` rend la voix du **narrateur** pour toute phrase ; en lecteur unique, « **narrateur par chapitre** » est **neutralisé à la lecture** (`_voixDuNarrateur`, `_povDuChapitre`) **sans toucher au réglage en base** (`narrateur_par_chapitre` reste tel quel, on le retrouve en revenant au multi-voix) et son bouton est affiché « 📖 Narrateur : unique » + **grisé** ; `_cibleDeLaPhrase` / `_voixDePhrase` / `_openVoicePanel` / `_majLecteurIntegre` suivent la même règle (« ce que tu changes, c'est ce que tu entends »). **Le bouton** (barre du lecteur, `#multivoice-bascule`) : `🎭 Voix multiples` — **flèche** `#multivoice-btn` — `📖 Lecteur unique`, la flèche pointant vers le côté **actif** (`→` en lecteur unique, `←` en voix multiples) et le **clic qui bascule** (`_basculerModeLecture`, le `PUT`, avec relance de la lecture en cours) et **n'ouvre jamais le casting** ; « Voix multiples » est **grisé** tant que le livre n'est pas casté (la flèche lance alors le casting, comme avant) ; en cours (`🎭 3/34`) ou en erreur, les deux libellés s'effacent. **Le chemin vers le casting** est gardé : bouton dédié `🎭 Casting…` (`#cast-open-btn`, visible seulement pour un livre casté) + la porte « Ouvrir dans le casting » du panneau d'une phrase. **Ce qui n'a PAS bougé** : `speaker_attribution`, `voices`, `cast_fiche`, `pov_narrateurs` (vérifié : identiques avant/après une bascule) ; les audios multi-voix restent en cache. **Tests** : `test_voix/test_lecteur_unique.js` (**46 contrôles**) et `test_voix/test_lecteur_unique.py` (base **jetable**, la vraie base n'est jamais touchée) ; deux décors existants (`test_voix_narrateur_chapitre.js`, `test_vitesse_personnage.js`) déclarent maintenant `multi_voice_enabled: 1` et extraient `_estLecteurUnique`. **Version de cache** `?v=20261216-1`. Sauvegardes `.bak_avant_lecteur_unique_20261216` : `main.py`, `frontend/app.js`, `frontend/index.html`, `frontend/styles.css`, `BACKLOG.md`. **CE QUI RESTE : l'OREILLE de Laurent** (relancer `START.bat`, Ctrl+F5, ouvrir un livre casté, basculer la flèche vers « 📖 Lecteur unique » et écouter — puis vérifier que `🎭 Casting…` ouvre bien la fenêtre du casting).

- **🧪 `test_start_moteur.py` n'écrit plus dans le vrai `data\moteur_voix.txt`, et Kyutai n'est plus tiré par un `qwen` — ✅ FAIT le 24/10/2026** (panne constatée par Laurent : « depuis hier, quand je lance NIMM ePub, le moteur Kyutai se lance aussi »). **Cause prouvée** : le pense-bête `data\moteur_voix.txt` portait `kyutai`, et `START.bat` allumait Kyutai pour **toute** valeur autre que `aucun` ; aggravant, `DEMARRER_KYUTAI.bat` **réécrit** `kyutai` dans ce fichier, donc **un seul allumage verrouillait le choix pour toujours**. **Deuxième porte refermée** : la valeur `qwen` allumait **aussi** Kyutai (« il COHABITE avec Kyutai », règle du 26/09/2026) alors que Qwen est désormais allumé d'office. **Ce qui a changé** : (1) `data\moteur_voix.txt` remis à `aucun` (copie datée `moteur_voix.txt.bak_avant_rebloquer_kyutai_20261024`) ; (2) `START.bat` n'allume Kyutai **que** si le fichier dit `kyutai` — le défaut, quand le fichier manque, passe de `kyutai` à `aucun` — et lit son chemin dans `NIMM_MOTEUR_VOIX_FICHIER` ; (3) `test_voix\test_start_moteur.py` écrit dans `data\_test_moteur_voix_jetable.txt`, donc le **vrai** fichier n'est plus jamais touché, et un contrôle final vérifie qu'il est **intact** et le **restaure** s'il a bougé (c'était le vœu du 01/10, resté en attente deux mois). **Vérifié** : `python test_voix\test_start_moteur.py` → **TOUT EST OK** (9 cas du fichier de réglage, dont `qwen` → STANDBY, et « `data\moteur_voix.txt` est intact après le test »). Copies datées : `START.bat.bak_avant_kyutai_standby_20261024`, `test_start_moteur.py.bak_avant_jetable_20261024`, `ARCHITECTURE.md.bak_avant_kyutai_standby_20261024`.

- **🎭 TROIS DOUBLURES VF DE PLUS dans la garde-robe : Freeman, Martial et Mike — ✅ FAIT le 23/10/2026** (committé le 24/10/2026, la modification étant restée en attente dans `modules/tts.py`). Déposées par Laurent dans « Voix a faires », nettoyées, **égalisées sur la cible MÉDIANE de la garde-robe** puis clonées : **41/41 mots** du texte de contrôle pour chacune. **La couleur a été tranchée par son oreille** : deux versions avaient été fabriquées (cible médiane / cible « Ariane Edge »), verdict « la variante médiane est mieux, je n'ai pas le son qui diminue sur les fins de phrases » — mesure à l'appui, la cible Ariane creusait **−6 dB entre 905 Hz et 2 281 Hz**. **Textes dans le fichier PRIVÉ** `references_privees.csv`, **ignoré par Git** (copie datée `references_privees.csv.bak_avant_freeman_martial_mike_20261024`) : ce sont des répliques de doublages d'œuvres du commerce, donc **jamais** dans `references.csv`, le public. Catalogue `modules/tts.py`, bloc `_VOIX_23_10_2026` : **identifiant = nom du fichier**, **genre M**, **drapeau français et rien d'autre**, **0 étoile** → hors casting automatique, choisissables à la main. **Vérifié** : `py_compile`, `_verifier_noms_voix.py` → **catalogue Qwen 223 voix**, les trois dernières sont bien Freeman | Martial | Mike ; les trois WAV `Freeman/Martial/Mike_reference.wav` sont en place (23/10/2026). **DROITS : voix d'ACTEURS de doublage → usage PRIVÉ dans l'atelier.** *Correction du 24/10/2026 — mon erreur, relevée par Laurent* : j'avais annoncé que `Naulleau` et `Soral` étaient « dans le dossier des voix sans être au catalogue ». **C'est faux** : elles y sont **depuis le 22/10/2026** (bloc `_VOIX_22_10_2026`, même recette — identifiant = nom du fichier, **genre M**, **0 étoile**, textes dans le privé), et elles étaient **déjà committées** dans `550bd0b` ; Laurent les avait écoutées la veille dans « Dialogues désaccordés ». **La leçon** : une date de fichier ne dit pas ce que dit le catalogue — c'est `modules/tts.py` qu'il faut lire, pas le disque (les deux WAV portent la date du 23/10 parce qu'ils ont été réécrits, pas parce qu'ils sont nouveaux). *Et les compteurs se referment* : **218** (21/10) + **2** (22/10 : Soral, Naulleau) + **3** (23/10 : Freeman, Martial, Mike) = **223 voix Qwen**, exactement ce que `_verifier_noms_voix.py` annonce.

- **🎲 Le texte d'écoute de « 🎧 Écouter les voix » change à chaque écoute — ✅ FAIT le 21/10/2026** (demande de Laurent : « 3 séries d'une dizaine de phrases […] on les permute aléatoirement […] ça donnera l'impression d'un texte à chaque fois différent »). **Trois lots de dix phrases** dans `frontend/app.js` (`LOTS_PHRASES_ECOUTE`) — **1. la voix nue** (phrases courtes : timbre, clarté, souffle), **2. les pièges** (nombres, noms propres, homographes, liaisons ; la phrase de référence « Pharaon » l'ouvre), **3. la prosodie** (phrases longues, virgules, question, accumulation) — et à chaque clic sur ▶, **une phrase par lot** tirée au hasard puis **mélangée** aux deux autres : **6000 textes possibles** (1000 combinaisons × 6 ordres), **jamais deux fois le même de suite**. Le texte part en **un seul appel** à `/api/tts`, comme un petit paragraphe. *Ce qu'on y perd* : deux voix ne disent plus la même chose — pour un A/B à l'identique (avant/après réparation d'une voix), ce sont les **bancs d'écoute** qui imposent la phrase. *Deux règles pour écrire une phrase dans ces lots* : pas de didascalie (« , dit-il, »), le serveur la retire du texte parlé ; pas de point d'exclamation, il fait monter la voix. **Garde-fou** : `test_voix/test_phrases_ecoute.js` (**20 contrôles** : la matière des 30 phrases, le tirage, le branchement), déclaré dans `test_voix/LIRE_MOI.md`. Copie datée : `frontend/app.js.bak_avant_texte_ecoute_3_phrases_20261021`.

- **🔒 Le texte privé de Maya est sorti du CSV d'oreille versionné — ✅ FAIT le 19/10/2026.** En faisant lire à l'outil d'écoute le fichier **privé** (pour que Maya apparaisse enfin), le CSV `test_voix/_corrections_oreille.csv` — qui est **versionné** — a reçu le texte d'un roman du commerce. C'est exactement ce que la règle du projet interdit. **Correction** : les corrections sont désormais **séparées** — `_corrections_oreille.csv` (voix publiques, **67** corrections, versionné) et `_corrections_oreille_privees.csv` (**Maya**, **1** correction, **ignoré par Git**) ; la copie téléchargée à la racine est ignorée elle aussi, et le bouton « Télécharger mes corrections » **fusionne** les deux au moment de l'envoi. Copie datée avant nettoyage : `_corrections_oreille.csv.bak_avant_separation_privee_20261019_1851`. **Vérifié** : test `test_corrections_voix_appliquees.py` (Maya absente du public, présente dans le privé), `test_lire_moi.py`, et l'outil relancé sur un port de test (9 voix signalées, Maya toujours corrigée, téléchargement fusionné).

- **🎧 La fenêtre « corriger le texte des voix » parle enfin en PRÉNOMS — ✅ FAIT le 19/10/2026** (retour de Laurent : « je ne sais pas les trouver, elles portent des noms particuliers, pas les prénoms que je peux identifier »). `test_voix/_corriger_references_a_l_oreille.py` lit maintenant le catalogue Qwen (`modules/tts.py`) et affiche **« Théodore (Homme002) »**, **« Achille (cml1840) »**… ; la **recherche** accepte le prénom, le nom de fichier, la région ou le livre, et un bouton **« Les 9 voix signalées »** isole le lot du 19/10/2026 (Théodore, Édouard, Aubin, Maya, Achille, Berthe, Cécile, Joséphine, Maurice), placé en tête de liste avec un badge « à reprendre ». **Maya manquait** : l'outil ne lisait que `references.csv`, il lit maintenant **aussi** `references_privees.csv` (le privé gagne, comme le service) → **206 voix**, **9/9 signalées**. Vérifié par `/donnees.json` (les 9 prénoms) et `python -m py_compile`.

- **🏷️ Accents « asiatique » et « hindou », et drapeau des voix « étrangères » — ✅ FAIT le 19/10/2026** (demande de Laurent : « on ajoute le drapeau quand ils ont un tag étranger ou accent […] ajouter dans accent ce qu'on a déjà en voix, asiatique et hindou »). Les deux valeurs entrent dans `CRITERES_VOIX` (`main.py`), donc dans le menu **Accent** de « 🎧 Écouter les voix » sans autre liste à tenir. Le 2ᵉ drapeau du libellé (`frontend/app.js`, `_secondDrapeauDeVoix`) suit désormais **cinq** règles, dans cet ordre : drapeau déjà écrit dans la région, accent nommé dans la région, pays en clair, **accent annoté** (`asiatique` → globe Asie 🌏, `hindou` → 🇮🇳 ; `autre` = accent non identifié → **aucun drapeau**), puis **rôle « étranger »** sans pays → globe 🌐. `paysan` reste **sans drapeau** : c'est un registre, pas un pays. **Vérifié** : `node --check frontend/app.js`, `test_voix/test_libelle_voix.js` (**7 nouveaux contrôles**, TOUT EST OK), `test_criteres_voix.js` et `test_annotations_voix.py` TOUT EST OK. Le **menu Accent** écrit aussi le **drapeau devant chaque valeur** (🇩🇪 allemand, 🇮🇳 hindou, 🌏 asiatique…), et **48 voix** qui étaient notées « autre » ont été **alignées** : **26 hindou** (18 `qwen:hindi_*` + 4 Kokoro + 4 jumelles Qwen) et **22 asiatique** (Japon/Chine, Kokoro + jumelles Qwen), copie datée `annotations_voix.json.bak_avant_accents_asie_inde_20261019_1715` ; les **29 autres « autre »** sont laissés intacts. Outil : `test_voix/_retaguer_accents_asie_inde.py` (rapport seul par défaut). **Vérifié** : `test_criteres_voix.js` **27 contrôles** (drapeaux hindou/asiatique) et relecture du JSON (**48 appliqués, 0 restant**).

- **👧 La voix de la famille : `Maya_normale` — ✅ BRANCHÉE le 29/09/2026** (déposée
  par l'atelier NIMM Voix, rangée dans `_VOIX_RECUE_MAYA_NORMALE_20260929/` à la
  racine). Maya est la fille de Laurent : deux extraits enregistrés avec elle,
  clonés avec qwentts.cpp — **100 % du texte de contrôle dit** (41 mots sur 41,
  revérifié par Whisper) — et Laurent l'a **gardée** (le murmure du même lot a été
  écarté). *Ce que NIMM Voix avait fait chez nous*, et que j'ai **vérifié ligne à
  ligne** : la référence copiée dans `qwen_tts_service/voix/`, sa ligne ajoutée en
  fin de `references.csv` (les **158 lignes précédentes identiques au caractère
  près**), sauvegarde `references.csv.bak_avant_maya_20260929_1827`, format
  respecté (UTF-8 sans BOM, fins de ligne LF). *Le piège qu'on a évité* : ce texte
  est le **début d'un roman du commerce**, et `references.csv` **est versionné** —
  or une règle écrite ici dit « aucun extrait d'œuvre sous droits dans les fichiers
  versionnés ». **Rien n'était encore committé** : la ligne a été **retirée** du
  fichier versionné (revenu **octet pour octet** à son état d'avant) et déplacée
  dans **`qwen_tts_service/voix/references_privees.csv`**, un fichier **hors Git**
  que le service lit **EN PLUS** (`_lire_un_fichier_de_textes`, le privé gagne sur
  le public) — décision de Laurent, option A : « plus aucun texte privé ne partira
  jamais ». *Le branchement dans l'app* : entrée écrite **à la main** dans
  `QWEN_VOICES` (`modules/tts.py`) — `qwen:Maya_normale`, prénom **Maya**, région
  **🏠 Famille (Qwen)**, genre **F**, **0 étoile — volontairement** : Laurent veut
  la tenir **hors du casting automatique** (« elle peut rester, mais je ne
  l'utiliserai pas très souvent, sauf cas particulier »), et c'est aussi parce
  qu'une voix neuve n'entre par **aucune** boucle (elle n'est la jumelle de
  personne). *Une erreur de ma part, écrite ici pour ne pas la refaire* : j'avais
  d'abord mis **3 étoiles** en annonçant que le genre F la rendait « proposable
  par le casting automatique ». **C'est faux** — le pool (`DEDICATED_VOICES_F/M`,
  `modules/voice_casting.py`) ne puise que dans **Kyutai, Edge et Kokoro**, et
  **aucune voix Qwen n'y figure** : Maya n'a jamais pu être distribuée toute
  seule. Le **0 étoile** (convention écrite du projet : disponible à la main,
  écarté du pool) est donc une **double sécurité**, pas un correctif. *Vérifié* : le
  service annonce **158 voix exploitables**, **Maya présente avec son texte**,
  **0 voix sans texte** ; le catalogue compte **158 entrées** ; et le contrôle
  `_essais/_test_catalogue_qwen.py` a suivi (157 → 158). **VOIX D'UNE PERSONNE
  RÉELLE : usage PRIVÉ** (accord de Maya pour l'atelier) — la partager demanderait
  son accord **et** un texte libre de droits (réenregistrer 20 à 30 s suffirait :
  la chaîne est automatique chez NIMM Voix). Copies datées :
  `servir_qwentts_cpp.py.bak_avant_textes_prives_20260929`,
  `modules/tts.py.bak_avant_voix_maya_20260929`,
  `.gitignore.bak_avant_textes_prives_20260929`,
  `LIRE_MOI.md.bak_avant_textes_prives_20260929`,
  `ARCHITECTURE.md.bak_avant_voix_maya_20260929`. *Décision de Laurent, même
  soirée* : **pas de préchargement de sa voix pour le moment** (« on ne précharge
  pas sa voix pour le moment ») — le sujet reste ouvert si l'attente de sa première
  phrase (~9 s d'empreinte, ~23 s mesurés au tout premier appel d'un moteur frais)
  devient gênante à l'usage.

- **⚙️ Le débit du moteur Qwen selon le processeur — piste FERMÉE, et le « 800× » n'existe
  pas** (29/09/2026, question de Laurent : « Qwen fait tourner la quasi-totalité des voix
  […] sur GitHub ils parlaient de 800 fois la vitesse : c'est optimisable ? »). *Mesuré,
  pas discuté* : un banc d'atelier neuf (`test_voix/_mesurer_debit_qwentts.py`, lanceur
  `test_voix/LANCER_MESURE_DEBIT_QWENTTS.bat`) fait dire **les mêmes phrases réelles de
  livre** au moteur en **consommant le flux**, sur quatre réglages de cœurs, **2 phrases ×
  3 prises**, avec la **première phrase en chauffe non comptée** (elle paye le démarrage à
  froid : **5,0 à 5,6 s** avant le premier son, contre **0,4 à 0,6 s** ensuite — le `TTFA`
  du moteur). *Résultat* : **6 cœurs (le réglage du service) = ×1,04** (1,02-1,06),
  **4 cœurs = ×1,04** (fourchettes qui se recoupent : **non acquis**), **8 cœurs = ×0,92**,
  **12 cœurs = ×0,25** — l'hyperthreading fait passer le Talker de **19 à 203 ms par
  image** ; et côté « leviers du service » : **8 fils de codec = ×0,42** (contention : 6 + 8
  threads sur 12) et **tranches de 4 images = +1 %** (non acquis). **Le réglage du service
  est donc le bon** — on ne touche à rien. *Le chiffre qui intriguait Laurent* : **rien,
  dans les sources officielles, ne dit « 800× »** (le dépôt du portage n'a **aucun tableau
  de débit**, vérifié) ; les seuls repères réels sont la **latence de 97 ms** annoncée par
  Qwen pour sa version *streaming* (sur leur infrastructure) et le **RTF 0,108 (≈ ×9)**
  cité par NIMM Voix, mesuré sur une **RTX 4090**. *Le vrai enseignement, écrit ici pour ne
  pas se reposer la question* : le moteur est **déjà à ×1,0 le temps réel** sur le
  processeur, sans carte graphique, avec 1,2 Go de fichiers — **c'est son intérêt propre**,
  et le seul gain de vitesse qui reste demanderait de **compiler** le portage pour la carte
  (chantier, pas réglage). *Ce qui reste ouvert* : l'écoute du modèle allégé Q4_K_M (item en
  tête du BACKLOG). Outils neufs : `_mesurer_debit_qwentts.py`,
  `_banc_ecoute_qwentts_q4.py`, leurs deux lanceurs, référencés dans `test_voix/LIRE_MOI.md`
  ; copies datées `ARCHITECTURE.md.bak_avant_debit_qwentts_20260929`,
  `BACKLOG.md.bak_avant_debit_qwentts_20260929`.

- **Les INCISES INVERSÉES : « m'a-t-il dit », « ai-je répondu », « demanda-t-elle. »**
  (24/09/2026, retour d'écoute de Laurent sur *22/11/63*). Le module ne voyait pas
  la forme la plus courante du français — mesure : **157 sur 164** incises de la
  famille lui échappaient dans le livre 28, **56 sur 72** dans le tome 5, et
  Laurent les ENTENDAIT dites par le personnage. Corrigé dans `modules/incises.py`
  (trois motifs neufs : objet + verbe + inversion, objet + auxiliaire + inversion +
  participe, incise en tête à pronom, plus les verbes de parole manquants en formes
  conjuguées et le sujet « je »), avec **ZÉRO effet de bord** mesuré sur les
  **30 343 phrases** des deux livres. Après : **77 et 22** incises laissées au
  personnage, **203 et 51** phrases dont la version parlée change (elles passent au
  narrateur, ou se taisent, selon le réglage du livre — aucun re-cast, aucun index
  touché). Test neuf `test_voix/test_incises_inversees.py` (**37 contrôles**,
  enregistré au lanceur), copie datée
  `modules/incises.py.bak_avant_inversions_20260924`. Reste ouvert : l'objet +
  verbe + nom (« , me dit Annette Founijello. »).

- **Dans le casting on filtre les PERSONNAGES, dans la modale des voix on cherche
  la VOIX** (24/09/2026, demande de Laurent). Deux changements d'un même geste,
  parce qu'ils se répondent :
  1. **Retrait des cinq boutons d'âge** (Tous les âges / 👦 Enfant / 👨‍🦱 Jeune /
     🧑‍🦲 Adulte / 👴 Vieux) de la fenêtre du casting. Laurent : « Elle ne sert à
     rien ici. Elle devrait servir à sélectionner les personnages, pas les
     voix. » Ce qui lui a été dit **franchement** : ces boutons ne *triaient*
     pas, ils *filtraient* les lignes de personnages sur l'**âge de la VOIX
     portée** — une vérification réelle (« qui parle avec une voix de vieux ? »),
     mais qui n'a pas sa place sous une liste de personnages. La barre ne garde
     donc que le **genre du personnage**, sous l'étiquette « **Personnages :** ».
  2. **Ajout de deux rangs de pastilles dans la modale « Voix de *<personnage>* »**
     (livrée le même jour) : `#cast-voix-genre-actions` (Toutes / ♀️ Femmes / ♂️
     Hommes) et `#cast-voix-age-actions` (Tous / 👦 Enfant / 👨‍🦱 Jeune / 🧑‍🦲
     Adulte / 👴 Vieux). Elles filtrent la **liste des voix** sur le **tag** de
     chacune (genre du catalogue, âge des notes d'écoute) et **sans fermer** la
     fenêtre : on essaie « Vieux », on regarde, on essaie « Enfant », on choisit.
     Un **compte** (`#cast-voix-recap`) dit ce que la liste montre, la **voix
     portée** reste toujours visible (groupe « ⚠️ Voix actuelle »), et les
     filtres sont **remis à zéro à la fermeture**.
  **Deux refus de Laurent, notés ici pour ne pas les reproposer** : le **champ de
  recherche par prénom** (« je ne me souviendrais jamais de tous ces prénoms »)
  et le **timbre** (« c'est anecdotique »).
  *Vérifications* : `test_voix/test_filtre_age_casting.js` **réécrit** — il
  surveillait le filtre d'âge des personnages, il surveille maintenant celui des
  voix — **44 contrôles** ; `test_voix/test_entete_casting.js` adapté (le filtre
  de liste actif ne dépend plus que du genre) ; `test_ids_ecran.py` (nouveaux
  éléments, et disparition de l'ancien groupe) ; `test_libelle_deux_lignes_rendu.py`
  (la liste garde **499 px** sous les filtres, et les pastilles tiennent sur un
  rang qui défile) ; **toute la batterie** au vert. *Détail* : ARCHITECTURE.md,
  sujet « Distribution de voix par personnage (IA) » et ses deux tableaux de
  barres de filtre.

- **La liste des voix d'un personnage s'ouvre dans une MODALE** (24/09/2026,
  demande de Laurent : « une genre de modale classique, qui prend plus de place
  sur l'écran (mobile et pc), pour une meilleure visibilité »). La liste était
  dépliée **dans la ligne du personnage** (`.voix-liste-encart`) depuis le
  22/09/2026 : sa largeur était celle de la colonne du casting et sa hauteur de
  **240 px** au plus, soit quatre ou cinq voix visibles sur un téléphone. Elle
  s'affiche maintenant dans `#cast-voix-modal` : **560 px** de large sur un
  ordinateur (contre 440 pour la fenêtre du casting), **toute la largeur de
  l'écran** sur un téléphone, des lignes de **52 px** (texte 0,9 rem, ▶ de
  40 px), un titre qui porte le **nom du personnage**, et quatre façons de
  fermer (croix, « Fermer », clic à côté, Échap) plus la fermeture **avec la
  fenêtre du casting**. Le contenu ne change pas d'un iota (même fonction pure
  `_lignesVoixPersonnage`, mêmes groupes, mêmes deux lignes par voix, même ▶
  **qui ne ferme rien** : on écoute, on compare, on choisit). La fonction
  devient `_ouvrirVoixPersonnage()` — `_basculerListeVoixPersonnage()` et
  `.voix-liste-encart` disparaissent — et `_boutonVoixPersonnage()` reçoit le nom
  du personnage pour porter `aria-haspopup="dialog"`. *Vérification* :
  `test_voix/test_libelle_deux_lignes_rendu.py` section 3 (**20 contrôles**,
  téléphone 360 px **et** écran 1200 px, Chromium) + `test_ids_ecran.py`.
  *Piège du jour, gardé avec l'item* : `node --check` a attrapé une **collision
  de nom** — le paramètre `nom` ajouté à `_boutonVoixPersonnage()` écrasait la
  variable locale `nom` qui écrit le libellé ; vérifier la syntaxe n'est pas une
  formalité. *Détail* : ARCHITECTURE.md, sujet « Distribution de voix par
  personnage (IA) ».

- **Les sauts de ligne de Kyutai gagnent 200 ms, et la pause n'est plus perdue**
  (24/09/2026 au soir, retour d'oreille de Laurent : les sauts de ligne sont
  « encore trop rapides », et une précision qui a mis sur la piste — « **parfois
  ça mange la phrase qui commence** »). Le réglage passe de **600 à 800 ms**
  (`PARAGRAPH_PAUSE_MS`, `frontend/app.js`) ; rien à redémarrer ni à purger, cette
  pause vit dans la page et non dans le cache audio — un simple rechargement de la
  page suffit. La vérification qui accompagnait ce réglage a trouvé **mieux qu'un
  réglage** : un **défaut mécanique** dans `_collerWav()` — la pause n'était posée
  que si la phrase du paragraphe n'était **pas la première du morceau** collé
  (`if (i > 0 && …)`). Comme un morceau commence là où le préchargement s'est
  arrêté, et que cet endroit tombe souvent **sur un saut de ligne** (changement de
  moteur en pleine conversation : narrateur Kyutai puis réplique Piper, deux
  formats qui ne se collent pas, une réplique étant un paragraphe), ces sauts de
  ligne n'avaient **aucun silence** — alors que la surbrillance, elle, le comptait
  déjà dans ses bornes (le curseur partait ~0,6 s **en avance sur la voix**).
  *Preuve avant/après* : le contrôle a été écrit **avant** la réparation, et il
  **criait** — `test_voix/test_collage_wav.js` section 6 annonçait **48 044
  octets** (en-tête + son, soit 1,0 s) au lieu de **76 844** (soit 1,6 s), c'est-à-
  dire **0,8 s de silence absentes** ; après la réparation, il **se tait**.
  *Vérification* : section 6 du même test (dont « une phrase ordinaire en tête de
  morceau reste intacte ») + la suite complète. *Leçon* : un retour d'oreille qui
  dit « parfois » vaut une mesure — c'est la **deuxième fois en une journée** que
  ce mot cachait un cas mécanique précis (le matin : les moteurs mélangés dans un
  chapitre ; le soir : la pause perdue en tête de morceau). *Détail* :
  ARCHITECTURE.md, « Pause entre paragraphes ».

- **Les pauses de Kyutai : queue rognée à 0,20 s, sauts de ligne à 600 ms**
  (23/09/2026 ; **800 ms** depuis le 24/09 au soir, voir l'item ci-dessus ;
  demande de Laurent : « les pauses après les points un peu
  longues, les sauts de ligne trop rapides »). Les deux réglages se **cumulent**
  — le silence après un saut de ligne, c'est la queue du moteur **plus** la pause
  du lecteur — donc ils ont été changés **ensemble**, sinon les sauts de ligne
  auraient perdu de l'air au lieu d'en gagner. Mesure avant de toucher
  (`_essais/_mesurer_bords_cache.py`, lecture seule, sur les **300 WAV du cache**,
  aucun moteur allumé) : queue **médiane 0,37 s**, maximum **1,15 s**, **219
  fichiers sur 300** au-delà de 0,18 s — c'est la respiration du modèle (0,30 à
  0,43 s), que **rien ne rognait** (le service de Kyutai ne règle que sa
  respiration, à 0 par défaut). `modules/audio_queue.py`
  (`QUEUE_GARDEE_S = 0,20`) est appelé par `synthesize_kyutai` **avant** la
  vitesse, la hauteur et le niveau, donc **avant la mise en cache** ;
  `VERSION_CACHE` passe à **18** (sans quoi les phrases déjà écoutées gardaient
  l'ancien silence) et `PARAGRAPH_PAUSE_MS` de 300 à **600 ms**. Effet à
  l'oreille : environ **0,20 s après un point** (au lieu de 0,37 s) et **0,80 s
  après un saut de ligne** (au lieu de 0,67 s). *Vérification* :
  `test_voix/test_rogner_queue_kyutai.py` (**18 contrôles**, rien à allumer) +
  la suite complète des tests. *Détail* : ARCHITECTURE.md, sujet « ✂️ Rognage
  des silences de bord ».

- **La voix « Quentin » (Kyutai n° 33) : constatée, retenue, et passée au
  drapeau canadien** (23/09/2026) : en écrivant l'état actuel de
  `modules/tts.py`, on a trouvé que cette voix était écrite « **écartée**,
  `stars: 0` » **partout** — `ARCHITECTURE.md`, BACKLOG, **et le commentaire de
  sa propre ligne de code** — alors que le code portait **`stars: 1`** depuis le
  commit **`6da7d2d` du 20/09/2026** : elle était donc **déjà dans le pool
  automatique** (la règle est `stars > 0`, `voice_casting.py`).
  **Décision de Laurent, 23/09/2026** : elle est **retenue** à 1 étoile, et son
  timbre a un **accent canadien** → région « **Canada (Kyutai)** » et drapeau
  🇨🇦, appliqué aux **trois** catalogues qui clonent ce même extrait (`kyutai:`,
  `xtts:`, `neutts:`). Copie datée du module avant écriture :
  `modules/tts.py.bak_avant_quentin_20260923`. Les 34 autres voix Kyutai sont
  intactes. *Leçon* : une valeur qui change dans un commit **sans que le
  commentaire de sa ligne suive** est une dérive invisible — celle-ci a vécu
  trois jours en contradiction avec trois documents.

- **`test_niveau_audio.py` : l'attente réparée, pas le module** (23/09/2026) :
  la suite était revenue avec **un test rouge**, `test_niveau_audio.py` — et
  c'est un **lancement de `test_kyutai_branchement.py`** qui l'avait provoqué,
  sans le vouloir : ce test **écrit** le témoin
  `test_voix/kyutai_branchement_normal.wav` (la phrase lui est servie par le
  **cache disque** quand le moteur est éteint), et le témoin est passé de
  **7,1 %** (le chiffre noté dans le commentaire) à **8,6 %**. Or depuis la
  révision du 21/09/2026 la correction du niveau est **bornée des deux côtés** :
  une phrase **déjà à la cible** (8,5 %) n'est plus remontée — le test attendait
  donc une remontée qui n'avait plus lieu d'être. **Le module avait raison.**
  Le contrôle a été réécrit (deux contrôles qui tiennent **quel que soit** le
  niveau du témoin : jamais éloigné de la cible, et corrigé dans le bon sens
  s'il est hors fourchette de ±3 dB), et le niveau du témoin est **affiché** —
  le jour où il changera encore, on saura pourquoi sans chercher. Copie datée
  avant écriture : `test_voix/test_niveau_audio.py.bak_avant_temoin_20260923`.
  Suite complète : **« TOUT EST OK », 40 tests**.

- **Rattrapage de la dérive du compteur de citation ouverte** (23/09/2026) :
  `_citation_ouverte()` comptait les guillemets depuis le **début du chapitre**
  au lieu du **paragraphe** — après un passage lu à voix haute, tout le reste du
  chapitre était refusé. Signalé par un relecteur externe, **mesuré puis
  corrigé** : **155 morceaux** de narration remis au narrateur sur les livres
  déjà migrés (8, 14, 15, 16, 17, 28, 33, 34, 35 — 22/11/63 compris, migré le
  22/09 avec le même défaut), via le nouvel outil
  `test_voix/_rattraper_beats_derive.py` (copie datée de la base avant,
  contrôle après : index dans les bornes, locuteurs au casting, **reste à
  corriger : 0**). Le correctif du compteur est dans `_migrer_index_dialogue.py`
  (il profitera à la migration du livre 18). *Laissés exprès* : **74 morceaux
  « impurs »** (règle R3) et **12 morceaux à 2ᵉ personne** — dont le cas du
  docteur d'Avrigny (« Si elle avait commis un second crime, **je vous**
  dirais : »), qui est du **discours de personnage** : c'est la règle R6, « dans
  le doute, ne pas dégrader ». *Leçon* : le premier filtre (1ʳᵉ **et** 2ᵉ
  personne) écartait 46 morceaux, dont « Il **m'**a adressé un sourire en
  ajoutant : » — de la narration dans un récit à la première personne. La
  **2ᵉ personne seule** garde 12 cas, tous justes.

- **Migration des 9 livres déjà castés en narration séparée** (23/09/2026) :
  `test_voix/_migrer_index_dialogue.py` a remappé les index **et** activé le mode
  dialogue pour **9 des 10** livres déjà castés (Monte-Cristo T2→T6, Souvenirs
  d'une gamine, Shantaram, Notre-Dame de Paris, le Chevalier Errant) — **327
  morceaux** de narration remis au narrateur. **Le livre 18 « Dialogues
  désaccordés » est laissé de côté** : la lecture a montré que ses 68 beats sont
  du **discours de personnage** (item à part, avec la problématique écrite dans
  `PROBLEMATIQUE_decoupage_voix.md`). *Le casting de Laurent n'a pas bougé d'un
  iota* : voix, hauteur, vitesse, verrous, fiches et alias **prouvés identiques**
  (`_essais/_preuve_casting_intact.py`, comparaison avec la copie du 22/09) ;
  0 index hors bornes, 0 locuteur créé, 0 morceau orphelin, reprise de lecture
  remappée sur la même phrase. Copies datées de la base avant écriture
  (`nimm_epub.db.bak_avant_dialogue_20260923_*`). *Deux outils neufs* :
  `test_voix/_etat_migration_dialogue.py` (qui doit migrer, en une page) et
  `test_voix/_simuler_migration_dialogue.py` (mesure des dix livres d'un coup,
  en tâche de fond) ; lanceur double-clic `test_voix/MIGRER_DIALOGUE.bat`.
  *Leçon de méthode vérifiée une fois de plus* : la mesure reproduisait le devis
  **à l'unité près** (395 beats / 691 refusés), mais c'est la **lecture** des
  beats qui a évité une erreur de 68 morceaux — un chiffre juste ne dit pas que
  le texte a raison.

- **Bouton de bascule des moteurs de voix** (15/09/2026) : le voyant du bas de
  la fenêtre de lecture est devenu un bouton (XTTS v2 / Kyutai / aucun), avec
  la règle « un seul moteur à la fois » appliquée côté serveur **et** dans
  `START.bat`. Récap complet dans l'item du BACKLOG et dans ARCHITECTURE.md.

- **Fenêtres des moteurs : journal allégé** (15/09/2026). Deux bruits voisins
  retirés des consoles de `servir_xtts.py` et `servir_kyutai.py` : l'alerte de
  dépréciation de **torchaudio** (interne à coqui-tts, sans effet sur le son,
  constatée par Laurent dans la fenêtre du moteur) est **tue** par un filtre
  ciblé — les vrais avertissements passent toujours — et les interrogations
  `GET /sante` (le voyant du lecteur, toutes les 5 secondes) ne s'affichent
  plus. Le reste (générations, `/recharger`, arrêt du gardien de console)
  reste visible. *Vérifié* : filtre reproduit hors service sur le message
  exact de torchaudio (bien tû, alors qu'un autre avertissement s'affiche) ;
  `py_compile` des deux services et `test_voix/test_start_moteur.py` au vert.

- **Lancement groupé lecteur + moteur Kyutai** (12/09/2026) : `START.bat`
  allume désormais le moteur de voix **en même temps que le lecteur** — un
  seul lancement, y compris depuis l'application du téléphone (via
  `<dossier du lanceur>\launcher.py`, qui appelle `START.bat`). Trois protections
  contre les lancements en double, et un bug corrigé au passage : sous
  Windows, Python laissait deux moteurs ouvrir le **même port**
  (`SO_REUSEADDR`) → deux modèles chargés, **7,7 Go de carte graphique sur 8**.
  Le moteur refuse maintenant de démarrer deux fois, et son port s'ouvre
  **avant** le chargement (détection fiable dès la première seconde).
- **Fermer la fenêtre du moteur éteint vraiment le moteur** (12/09/2026) :
  constat que ce n'était PAS le cas (sous Windows Terminal, le moteur
  continuait de tourner, port occupé et 3,8 Go de carte graphique, alors que
  la fenêtre avait disparu). Un gardien intégré au service
  (`_surveiller_la_console`) détecte la disparition de la fenêtre et arrête
  le moteur proprement — geste naturel, sans script d'arrêt. Test :
  `test_voix/test_gardien_console.py`.

- **4ᵉ moteur de voix : Kyutai TTS 1.6B** (12/09/2026) — moteur lancé à part
  (`kyutai_service/`, Python 3.12 + PyTorch, `DEMARRER_KYUTAI.bat`), **35 voix
  françaises libres** (CC BY 4.0) disponibles dans les menus du narrateur et du
  casting via la branche `kyutai:`, vitesse et hauteur post-traitées (le moteur
  n'en a aucune en natif), cache disque comme Kokoro/Piper, et message clair si
  le moteur est éteint. Le lecteur reste sur Python 3.14, sans PyTorch.
  **Voix étiquetées à l'écoute** (12/09/2026) : 17 féminines / 18 masculines,
  1 à 3 étoiles, 1 écartée, chacune avec un **prénom français** (aucun en
  double avec Edge/Kokoro/Piper), le drapeau et le genre affichés dans les
  menus — et elles passent **en tête du pool automatique du casting**.

- **Lecture phrase par phrase** : surbrillance posée au démarrage réel de
  l'audio, fin de l'estimation `timeupdate` (session 08/09/2026).
- **Prefetcher de fond** en continu (fenêtre glissante ~5000 caractères,
  parallélisme 2) + reprise réseau automatique (`waitUnitNetworkRetry`).
- **Cache audio serveur** 20 Go (`modules/tts_cache.py`, purge LRU, quota
  réglable via `NIMM_TTS_CACHE_GB`).
- **Rognage des silences de bord Edge** (`modules/audio_trim.py`, via le
  ffmpeg embarqué d'`imageio-ffmpeg`, appliqué avant mise en cache).
- **Verrous d'inférence Kokoro/Piper** (thread-safe) côté serveur.
- **Casting** : pool automatique ouvert aux 54 voix Kokoro (triées par note),
  seuil des petits rôles passé de 3 à 8 répliques, Piper retiré du pool auto.
- **Re-cast gratuit d'un livre déjà casté** (12/09/2026) : verrou 🔒 par
  personnage dans la fenêtre du casting + bouton « Re-caster (gratuit) » ;
  redistribue les voix non verrouillées dans le catalogue courant sans
  aucun appel IA (le « qui parle » et le pitch/vitesse sont conservés).
- **Regroupement des doublons d'écriture** (12/09/2026) : bouton « Regrouper
  doublons » dans la fenêtre du casting → les variantes d'un même nom
  (accents, tirets, article en trop) sont rattachées à une seule fiche, avec
  la même voix de base, sans rien supprimer (réversible via ✂). Chaque alias
  garde sa propre voix, modifiable indépendamment.
- **Outil piper-tagger** (tagging H/F des voix Piper) + `piper_gender_tags.json`.

---

### Les items livrés, en une ligne (réduction A1 du 22/09/2026)

Réduction demandée par Laurent : le **titre** et la **date** suffisent pour retrouver
un item ; le récit technique vit dans `ARCHITECTURE.md`. Les phrases de
**leçon** (un démenti, une mesure, un piège) sont gardées sous l'item quand
elles se lisent seules ; celles qui ne se lisent pas seules (restes de listes) sont
recopiées **telles quelles** à la fin de ce fichier, parce que rien ne doit
disparaître. *Réduction du 22/09/2026 : le fichier passe de **~490 Ko à ~270 Ko**
(taille sur le disque ; 6 789 → 3 898 lignes).*

#### 🔴 Priorité 1 — Lecture audio (confort immédiat)

- [x] **🪗 Le menu du bas devient un TIROIR : les sept commandes de lecture, et
  rien d'autre** (22/09/2026).
- [x] **Le bouton du bas ne change plus de moteur : il RÉPARE — et Pocket TTS
  redémarre avec le lecteur** (21/09/2026).
  ⚠️ Leçon : `main.py` tolère désormais un BOM en tête de ce fichier (piège
    PowerShell).

  ⚠️ Leçon : `neutts` dans le pense-bête). Leçon : **un `.bat` s'écrit
    TOUJOURS en CRLF**. `START.bat` lui-même est sain (178 lignes en CRLF,
    vérifié) : la faute était dans mon script de diagnostic, jetable.

- [x] **🎒 Pocket TTS : volume qui s'affaisse dans un long paragraphe, et
  débuts de mots mangés** (21/09/2026).
- [x] **⚡ Kyutai : les derniers mots de la phrase d'avant s'entendent parfois
  au début de la suivante** (21/09/2026).
- [x] **Volume des voix Kyutai : niveau ramené à celui des autres moteurs**
  (18/09/2026).
- [x] **Un chapitre pouvait être sauté après une « erreur de chargement » —
  corrigé** (18/09/2026).
- [x] **Bouton « vider le cache audio » dans les réglages** (20/09/2026).
  ⚠️ Leçon : `frontend/styles.css` (leçon du 20/09/2026 : « Onglets » avait
    gardé l'apparence native du navigateur, plus grand et plus clair que ses
    voisins). C'est le **prochain chantier prévu**.

- [x] **Les incises de parole sont RETIRÉES du texte parlé** (18/09/2026).
  ⚠️ Leçon : À retenir : on retire soit **toute** l'incise, soit **rien** —
    jamais un morceau.

- [x] **Banc d'écoute : quelle ponctuation remplacer le « ! » ?**
  (18/09/2026).
- [x] **Les points d'exclamation sont retirés du texte envoyé au moteur**
  (18/09/2026) — **puis REMIS en place** (04/10/2026, ci-dessous).
- [x] **Les points d'exclamation sont REMIS dans le texte envoyé au moteur**
  (04/10/2026). Demande de Laurent : « remettre les points d'exclamation comme
  des points d'exclamation au lieu des virgules ou des points ». Le réglage
  retiré le 18/09/2026 (virgule courte / point long) datait de **Kokoro + Edge** ;
  le moteur en service est **Qwen3-TTS en C++, sur la carte, en Q8_0**. Les
  constantes `PONCTUATION_EXCLAMATION`, `PONCTUATION_EXCLAMATION_COURTE` et
  `SEUIL_INTERJECTION` sont retirées. Le `?!` reste traité à part (`?` seul).
  Banc de contrôle à l'oreille : `test_voix/_banc_qwen_exclamations.py`
  (double-clic `ECOUTER_LES_EXCLAMATIONS_QWEN.bat`).
- [x] **Le silence après « M. » (lu monsieur) / « Mme » : cause trouvée,
  garde-fou posé** (18/09/2026).
- [x] **Ne plus couper les phrases après une abréviation — le vrai correctif**
  (18/09/2026).
- [x] **Babil du moteur XTTS sur les phrases courtes — corrigé** (16/09/2026).
- [x] **Rogner les silences de bord des fichiers TTS** (08/09/2026).
- [x] **Préchargement « burst » au passage en arrière-plan** (20/09/2026).
- [x] **Lecteur intégré « façon Deezer » + lecteur système complet**
  (20/09/2026).
- [x] **Les phrases sont collées en UN SEUL morceau (la modale reste
  affichée)** (20/09/2026).
- [x] **Pause par le casque, et bouton de lecture qui dit la VÉRITÉ**
  (20/09/2026).
- [x] **Résidus de balises dans le texte lu (« M class="textsuperscript">lle
  »)** (20/09/2026).
- [x] **Bouton « Installer l'application » : seulement sur téléphone**
  (20/09/2026).
- [x] **Installation de l'application : l'option manquait dans Chrome**
  (20/09/2026).
- [x] **UX pendant une coupure réseau** (15/09/2026).
- [x] **Un changement de voix ne s'applique pas pendant la lecture (surtout
  sur mobile)** (15/09/2026).
- [x] **Voir et changer la voix d'une phrase (tap mobile + bouton PC)**
  (15/09/2026).
- [x] **Panneau « Voir la voix » → une PORTE vers le casting** (20/09/2026).
- [x] **Icônes des moteurs + « 🔖 Onglets » à la même échelle** (20/09/2026).
- [x] **Barre de navigation : quatre flèches symétriques, RSVP déplacé**
  (20/09/2026).
- [x] **Bibliothèque mobile : le titre du livre en entier sous la couverture**
  (15/09/2026).
- [x] **Couvertures écrasées sur mobile dès que la bibliothèque est remplie**
  (16/09/2026).
- [x] **Barre de lecture : suppression du bouton ⏩ (phrase suivante)**
  (15/09/2026).
- [x] **Barre de réglages du lecteur : boutons compacts et thème sombre
  cohérent** (15/09/2026).
- [x] **Le point-virgule ferme l'incise** (19/09/2026).
  ⚠️ Leçon : — donc le contrôle visait un **mot orphelin**, pas le retrait. Il
    vérifie maintenant cela précisément : jamais d'orphelin après le verbe, et
    la réplique garde ses deux morceaux.

- [x] **Le cas « Danglars » : rien à changer** (19/09/2026).
- [x] **Les mots TOUT EN MAJUSCULES sont lus normalement** (19/09/2026).
  ⚠️ Leçon : ⚠️ Piège évité : il faut compter « Jim » (majuscule initiale)
    comme casse normale, **pas** seulement les mots tout en minuscules — sinon
    « JIM » était classé sigle à tort.

- [x] **Des ONGLETS : marquer un passage et le retrouver** (19/09/2026).
  ⚠️ Leçon : ⚠️ **Piège noté pour la suite** : `TestClient` n'exécute **pas**
    le « lifespan » de l'application, donc pas de `init_db()` — un test qui
    touche une table doit appeler `main.init_db()` lui-même.

  ⚠️ Leçon : 🔎 **Leçon du premier essai de Laurent (19/09/2026 au soir)** : le
    panneau s'ouvrait mais la pose échouait (« Impossible de poser l'onglet
    »). **Cause trouvée en direct** : le serveur qui répondait était
    **l'ANCIEN**, lancé avant la livraison → `GET /api/bookmarks/16` renvoyait
    **404**.

- [x] **« MR. CURRIE » lu « MR[féè]. CURRIE » — corrigé** (21/09/2026).
- [x] **Les syllabes inventées autour des prénoms : CORRIGÉ (étape 1)**
  (21/09/2026).

#### 🟠 Priorité 2 — Voix & casting

- [x] **⚙️ Filtres ne s'ouvrait pas : le tiroir des réglages était ÉCRASÉ à
  5 px** (22/09/2026). *(Signalé par Laurent : « quelque chose empêche
  l'ouverture de ⚙️ Filtres, sur PC et mobile ».)*
  ⚠️ Leçon : **un panneau peut s'ouvrir ET rester invisible**. L'état était bon
  (`aria-expanded="true"`, la classe `hidden` retirée) : c'est la **hauteur** qui
  manquait — 5 px sur ordinateur, 12 px sur téléphone, pour un contenu de
  427 px, parce que le tiroir était le seul élément autorisé à se réduire face à
  une longue liste de personnages. D'où la règle qui manquait : **un garde-fou
  qui ne mesure que l'état ne voit pas ce genre de panne** — il faut mesurer le
  RENDU (`test_filtres_rendu.py`, avec une liste de 120 personnages).
- [x] **🧹 La fenêtre du casting respire : en-tête compact, tiroir des
  réglages, et la fenêtre ne sort plus de l'écran** (21/09/2026).
- [x] **🎭 Les petits rôles sont joués par DEUX voix : Jessica (femmes) et
  Pierre (hommes)** (21/09/2026).
- [x] **🔒 Le cadenas du casting est un DESSIN, plus un emoji : verrouillé et
  déverrouillé ne se ressemblent plus sur le téléphone** (21/09/2026).
- [x] **La vitesse réglée sur un personnage n'était JAMAIS appliquée —
  corrigé** (20/09/2026).
- [x] **La voix du NARRATEUR passe d'un livre à l'autre — chaque livre doit
  garder la sienne** (20/09/2026).
- [x] **Voir les voix par THÈME, et non par moteur** (20/09/2026).
- [x] **Menus de voix : des DRAPEAUX et tes notes d'écoute** (19/09/2026).
- [x] **Timbre : « très grave » et « très aigu » ajoutés** (19/09/2026).
  ⚠️ Leçon : *Hypothèse, pas acquis* : Laurent dit « je pense que ça
    améliorera » — la mesure ci-dessus dit seulement ce que contiennent les
    extraits actuels, elle ne prouve pas encore l'effet sur la prosodie. À
    confirmer à l'oreille.

- [x] **Critères FIXES d'annotation des voix (listes déroulantes)**
  (16/09/2026).
- [x] **Re-cast par critères (gratuit) — étape 1 de l'attribution assistée**
  (16/09/2026).
- [x] **Étape 2 — bouton « Re-caster avec l'IA »** (16/09/2026).
- [x] **Re-cast : la cohérence de SAGA est désormais préservée** (16/09/2026).
- [x] **Nouvel ordre du pool automatique de casting, avec XTTS v2**
  (14/09/2026).
- [x] **Filtre / regroupement par genre (H/F) dans la fenêtre du casting**
  (12/09/2026).
- [x] **Ne proposer dans les menus que les voix « écoutables » selon le moteur
  allumé** (14/09/2026).
- [x] **Barre de recherche dans la fenêtre du casting** (20/09/2026).
- [x] **START.bat : rallumer le DERNIER moteur utilisé** (14/09/2026).
  ⚠️ Leçon : *Deux pièges `cmd` trouvés au test et documentés dans
    `ARCHITECTURE.md`* : une **parenthèse dans un texte** à l'intérieur d'un
    bloc `if (...)` ferme le bloc et **arrête tout le script** ; et un bloc
    `if exist ( for ... )` sur plusieurs lignes déraille aussi.

- [x] **Bouton de bascule entre les moteurs de voix (Kyutai ↔ XTTS v2)**
  (15/09/2026).
  ⚠️ Leçon : `_pids_moteur_kyutai()`) ; **ne jamais interrompre une génération
    en cours** (les demandes sont mises en file une par une) ; prévenir que la
    lecture s'arrêtera si la voix en cours appartenait à l'autre moteur.

- [x] **Regrouper les appellations d'un même personnage — étape 1 (doublons
  d'écriture)** (12/09/2026).
- [x] **Regrouper les appellations d'un même personnage — étape 2
  (rattachement manuel des pseudonymes)** (12/09/2026).
- [x] **Regroupement par alias sur mobile** (12/09/2026).
- [x] **Distribution fine des petits rôles** (12/09/2026).
- [x] **XTTS v2 : la voix « bute » sur les guillemets `« »`** (15/09/2026).
- [x] **XTTS : rogner les silences de bord des fichiers générés**
  (15/09/2026).
- [x] **Notes « stars » définitives pour les 35 voix XTTS v2** (16/09/2026).
  ⚠️ Leçon : *Piège évité au passage* : `piper:tom:0` sert de constante
    `GENERIC_VOICE_M` dans `modules/voice_casting.py` — mais elle **n'est plus
    utilisée** depuis le 15/09/2026 (les petits rôles sont lus par le
    narrateur). Si un jour on redonne une voix aux petits rôles, il faudra
    choisir une autre voix que Tom.

- [x] **Peut-on cloner les voix Kokoro avec XTTS, comme on l'a fait pour
  Kyutai ? — question de Laurent (14/09/2026), analysée et tranchée : NON.**
  (14/09/2026).
- [x] **🎧 Fenêtre « Écouter les voix » (le listener)** (14/09/2026).
- [x] **Règle des paliers d'étoiles pour le pool automatique** (15/09/2026).
- [x] **Report des notes d'écoute dans les catalogues (étape 3 du listener)**
  (15/09/2026).
- [x] **Badges d'état dans la fenêtre du casting** (15/09/2026).
- [x] **Noms des voix dans la fenêtre du casting (identifiants au lieu des
  prénoms)** (15/09/2026).
- [x] **Voir les voix LIBRES et PAR QUI une voix est partagée** (19/09/2026).
- [x] **Prendre une voix déjà attribuée : « Partager » ou « Déplacer »**
  (19/09/2026).
- [x] **Attribuer une voix libre depuis la fiche du personnage** (19/09/2026).
- [x] **Symboles ♀️ / ♂️ pour repérer le genre d'un coup d'œil** (20/09/2026).
  ⚠️ Leçon : *Pièges à ne pas oublier* : écrire les symboles avec leur
    **sélecteur emoji** (`\u2640\uFE0F` = ♀️ et `\u2642\uFE0F` = ♂️), sinon
    ils s'affichent en petit noir et blanc ; et **le genre vide** (« ni F ni M
    ») ne doit pas tomber sur « Homme »

- [x] **Reprise d'une analyse voix multiples interrompue** (13/09/2026).
- [x] **Savoir pourquoi l'IA a refusé de répondre** (13/09/2026).
- [x] **Parade aux filtres de l'IA (refus de traiter un passage)**
  (13/09/2026).
- [x] **Optimisation du coût : format de réponse compact** (13/09/2026).
  ⚠️ Leçon : *Surprise* : **0 token de réflexion** mesuré — l'hypothèse « la
    réflexion explique la facture » n'est PAS confirmée ; le coût venait
    surtout du volume de réponse demandé, que ce chantier attaque directement.

- [x] **Incises lues par le narrateur** (13/09/2026).
- [x] **Moteur local intégré + repli automatique des passages refusés par
  Google** (13/09/2026).
- [x] **Libération automatique de la carte graphique pendant une analyse
  locale** (13/09/2026).
- [x] **Cascade de secours Gemini → DeepSeek → local** (14/09/2026).
- [x] **Estimation de coût recalibrée** (14/09/2026).
  ⚠️ Leçon : *À retenir* : le **comptage des tokens était juste**, ce sont les
    **prix unitaires** qui étaient approximatifs — ils venaient d'ordres de
    grandeur, jamais d'une facture. DeepSeek et Mistral restent dans ce cas :
    à calibrer de la même façon le jour où Laurent donnera le montant réel.

- [x] **La saga transmet désormais aussi la FICHE des personnages**
  (14/09/2026).
  ⚠️ Leçon : *À retenir* : la saga doit transmettre **les deux** — les voix
    (pour l'attribution) et la fiche (pour que le modèle réutilise les mêmes
    noms).

- [x] **Journal des erreurs de casting** (14/09/2026).
- [x] **Parade aux réponses illisibles (JSON malformé)** (14/09/2026).
  ⚠️ Leçon : *Leçon* : sans le journal `data/journal_erreurs_casting.log`, ce
    bug aurait été indétectable après coup (le message n'existait que dans la
    console) ; il a révélé à la fois la cause ET la ligne de code en cause.

- [x] **Installer le moteur XTTS v2 dans NIMM ePub** (14/09/2026).
  ⚠️ Leçon : **Deux pièges mesurés, documentés dans `requirements.txt`** :
    PyTorch **2.8** obligatoire (2.9+ réclame `torchcodec`, qui réclame les
    DLL FFmpeg « partagées » absentes ici) et `transformers` **borné à la
    branche 4.x** (transformers 5.x fait échouer l'import de TTS).

- [x] **Licence NeuTTS lue et tranchée — 14/09/2026** (14/09/2026).
- [x] **« Les retraits se font-ils mécaniquement, ou avec un LLM ? »**
  (18/09/2026).

- [x] **🎒 Pocket TTS : le second lot (10 voix) entre au catalogue — 18 → 28**
  (23/09/2026). Les dix voix du lot NIMM Voix du 23/09
  (`pocket_tts_retenues_20260923`) sont copiées dans `pocket_tts_service\voix\`
  (**28 WAV**) et ajoutées à `POCKET_VOICES` (`modules/tts.py`) sous des
  **prénoms neufs** — Aubin, Cyprien, Lazare, Prosper, Firmin, Gaspard,
  Timoléon, Sylvain, Anselme, Barnabé (vérifiés uniques dans les 339 entrées du
  catalogue) — et **directement à 3 étoiles** (choix de Laurent) : elles peuvent
  donc entrer dans le **casting automatique**. Nouvel outil
  `test_voix/_importer_voix_pocket.py` (rapport seul, `--ecrire` avec copie
  datée) pour écrire leurs critères d'écoute : ces voix n'ont **aucune jumelle**,
  l'héritage NeuTTS ne pouvait rien pour elles, et `pocket:JEAN_EDGAR` reste
  **volontairement** laissé à l'oreille de Laurent. Vérifié : moteur relancé →
  **« MOTEUR PRET : 28 voix disponibles »**, deux voix synthétisées par le
  service (Lazare 3,8 s / Cyprien 3,3 s), `data/annotations_voix.json` de 350 à
  **360** (copie datée), copies datées de `modules/tts.py` et du fichier
  d'annotations, et **tous les tests** (`LANCER_TOUS_LES_TESTS`) : TOUT EST OK.
  ⚠️ Leçon : **une note venue d'un autre atelier peut décrire un état périmé.**
  Le mémo de NIMM Voix (écrit dans la nuit du 20 au 21/09) affirme que « NIMM
  ePub n'a encore aucun service Pocket TTS » : c'était vrai à l'heure où il a
  été écrit, mais le service **existait déjà ici** (installé le 20/09, branché
  le 21/09, 18 voix au catalogue). Quand un atelier parle de l'état de l'autre,
  **c'est le disque qui tranche** — le mémo le dit lui-même : « si quelque chose
  ne colle pas avec ce que tu vois sur le disque, c'est le disque qui a raison ».
  ⚠️ Leçon : **même moteur, licences différentes.** Les 18 voix du 20/09 venaient
  du **domaine public** ; les 10 du 23/09 viennent de **livres audio du commerce**
  (Lizzie, Audible, lus par des comédiens professionnels) : écoute **privée**
  d'accord, **partage interdit** sans l'accord de la personne. Un lot n'hérite
  jamais des droits du lot précédent : la provenance se note **lot par lot**
  (`pocket_tts_service/ATTRIBUTION.md`, section 2 bis).

#### 🟡 Priorité 3 — Robustesse & architecture

- [x] **🔌 Pocket TTS s'éteint en fermant sa fenêtre (comme Kyutai), et le
  veilleur respecte l'arrêt volontaire** (21/09/2026).
- [x] **Serveurs fantômes sur le port 8081 — le piège, et son garde-fou**
  (18/09/2026).
  ⚠️ Leçon : *Le piège* : fermer la fenêtre de commande ne tue pas toujours le
    processus Python. Le port 8081 reste pris par l'**ancien serveur** ; le
    nouveau ne peut pas démarrer (erreur d'une seconde, la fenêtre se ferme)
    et c'est l'ancien qui répond, **avec l'ancien code en mémoire**.

- [x] **Ménage : environnements de moteurs dupliqués retirés de l'atelier**
  (16/09/2026).
- [x] **Le mauvais moteur de voix peut se lancer tout seul** (15/09/2026).
- [x] **Cache audio : statistiques et purge** (20/09/2026).
- [x] **Sécuriser et documenter `test_voix/`** (16/09/2026).

#### 🌍 Diffusion / partage — idée de Laurent (14/09/2026, à ouvrir dans quelques jours)

- [x] **README d'installation** (14/09/2026).
- [x] **Installateur des voix locales** (14/09/2026).
- [x] **Vérification « aucun livre dans le dépôt »** (14/09/2026).
- [x] **Licence du programme : GPL-3.0** (14/09/2026).

- [x] **🔐 Le dépôt passe PUBLIC — contrôle de sécurité complet** (23/09/2026).
  Demande de Laurent (« J'ai passé le dépôt en public, tu crois que j'ai bien
  fait ? ») : vérifié **par la mesure**, pas à l'œil — `git ls-files`,
  `git log -S` (chaque clé connue), `git rev-list origin/main --objects`, et les
  **466 fichiers** jamais ajoutés depuis le premier commit, passés au crible.
  **Verdict : ce qui est publié est propre.** Aucune clé d'API (`cles_api.txt`
  n'est entré dans **aucun** objet Git, pas même dans les points de restauration
  de l'IDE), aucun `data/config.json`, aucune base `nimm_epub.db`, aucun livre,
  aucun audio, aucun extrait d'œuvre sous droits dans les fichiers versionnés
  (`passage_monte_cristo.txt` = 609 caractères de **Dumas, domaine public**).
  `HEAD` local et `origin/main` étaient le même commit au moment du contrôle.
  ⚠️ Leçon : l'adresse e-mail de l'auteur est dans les **63 commits** — donc
  visible publiquement, et non effaçable sans réécrire l'historique (à ne pas
  tenter). Ce qui reste possible : mettre l'adresse *noreply* de GitHub pour les
  commits **suivants**.
  ⚠️ Leçon : les points de restauration locaux de l'IDE
  (`refs/cline/checkpoints/*`) contiennent, **eux**, un EPUB sous droits et 7
  extraits de voix MP3 — **pas atteignables depuis `origin/main`**, donc non
  publiés, mais **ne jamais lancer `git push --mirror`** (ni un refspec large) :
  ça les enverrait. Et partir du principe qu'un dépôt public est **lu** : ce qui
  y entre doit être publiable.
  ⚠️ Leçon : le `README.md` annonçait « **dépôt privé** pour l'instant » — faux
  depuis le passage en public ; corrigé le même jour (**« en développement »**).
  **Décision de Laurent, le même soir** : **le dépôt RESTE public** — « je fais
  pas de pub, il n'y a personne qui va tomber dessus par hasard ». Assumé, le
  contrôle ci-dessus étant passé. *Rappel honnête* : un dépôt public est indexé
  par les moteurs et les robots d'aspiration du code **même sans publicité** —
  sans conséquence ici, puisque rien de sensible n'y est ; mais la règle qui en
  découle vaut pour la suite : **n'entre dans ce dépôt que ce qui est
  publiable**.
  Contrôle à refaire dans l'autre sens le jour où le dépôt redevient privé.


#### ⚪ Actions utilisateur (pas du code)

- [x] **Tester l'écran verrouillé sous Brave** (20/09/2026).
  ⚠️ Leçon : ⚠️ **Leçon** : ce réglage est **la première chose à vérifier**
    avant de chercher dans le code — il a coûté deux jours de doute. Détails
    dans ARCHITECTURE.md (« Lire écran verrouillé »).


---

### Leçons recopiées TELLES QUELLES (elles ne se lisent pas seules)

Ces phrases viennent de l'ancien fichier, où elles étaient prises dans
des listes à puces. Elles ne se lisent pas seules (début ou fin
tronqués) : elles sont recopiées **telles quelles** plutôt que
raccommodées à la va-vite, parce que **rien ne doit disparaître** — et
l'audit du 22/09/2026 a montré que plusieurs ne sont **pas** dans
`ARCHITECTURE.md`. Le titre de leur item est dans la liste, ci-dessus.

- Le bouton du bas ne change plus de moteur : il RÉPARE — et Pocket TTS  —
  *Deux pièges d'atelier trouvés le même jour, et corrigés* (ils dormaient
  depuis le 16/09/2026) : - **`test_start_moteur.py` tuait le lecteur de
  Laurent** : sa « copie neutre » de `START.bat` ne neutralisait pas le
  garde-fou du 18/09/2026

- Le bouton du bas ne change plus de moteur : il RÉPARE — et Pocket TTS  —
  complet** fonctionne. Leçon écrite dans le test.

- Le bouton du bas ne change plus de moteur : il RÉPARE — et Pocket TTS  —
  *Deux pièges de plus, trouvés en testant le geste FORT (et corrigés)* : -
  **un nom court ne se résout plus dans un `cmd` lancé par le lecteur** : le
  bouton « Redémarrer » ouvrait bien une fenêtre, mais elle disait «
  `START.bat` n'est pas reconnu » — et le lecteur **n'était jamais

- 🎒 Pocket TTS : volume qui s'affaisse dans un long paragraphe, et début —
  résultat dément l'attribution** : - **Pocket TTS est STABLE** : niveaux des
  dix phrases `42 39 38 40 30 37 40 34 29 38` → de la première à la dernière
  **−1,1 dB seulement** (une oscillation normale de ±1,5 dB). **Il n'y a pas
  d'affaissement.**

- 🎒 Pocket TTS : volume qui s'affaisse dans un long paragraphe, et début —
  l'ancien niveau (leçon du 17/09/2026).

- ⚡ Kyutai : les derniers mots de la phrase d'avant s'entendent parfois  — -
  et **le piège que Laurent redoutait est réel** : avec **une virgule dans le
  contexte** (« pas, alors »), la virgule fait une pause de **~0,5 s** qui
  arrive **avant** celle du séparateur — les points de suspension tombent
  alors à 0,28 / 0,43 / 0,70 s.

- Les incises de parole sont RETIRÉES du texte parlé — phrases déjà générées
  ne repassent pas par la règle — c'est le piège habituel après un changement
  de texte ; 2. la règle **ratait trois formes très fréquentes** chez Dumas :
  - le **« t » euphonique** (« ajouta-**t**-il », « demanda-**t**-elle ») ;

- Les phrases sont collées en UN SEUL morceau (la modale reste affichée) —
  suit grâce à des durées **calculées** (donc pas de dérive, le piège du
  15/09/2026), et la **barre du lecteur système avance en douceur** au lieu de
  sauter d'une phrase à l'autre.

- Le point-virgule ferme l'incise — *Deux tests ont démenti une formulation
  trop étroite, et ont été REFORMULÉS (avec la raison écrite dedans, pour que
  la question ne revienne pas)* : - `test_nettoyage_tts.py` : le contrôle « le
  sujet de la phrase n'est jamais supprimé » exigeait que « jeune homme »
  RESTE dans « j'écoute, répondit le

- Le point-virgule ferme l'incise — le point-virgule orphelin est nettoyé, et
  un mot piège (« maudit-il ») n'est pas pris pour une incise (ce dernier
  garde-fou n'était testé nulle part). - `test_ponctuation_incises.py` : même
  cas. Son commentaire expliquait le vrai

- Des ONGLETS : marquer un passage et le retrouver — **Règle à retenir** : une
  modification dans `modules/` ou `main.py` demande un

- Les syllabes inventées autour des prénoms : CORRIGÉ (étape 1) — écoutées
  doivent être refaites (leçon du 17/09).

- Critères FIXES d'annotation des voix (listes déroulantes) — étoiles et la
  remarque libre restent à part ; un critère renseigné se voit (bordure
  accentuée).

- Re-cast par critères (gratuit) — étape 1 de l'attribution assistée — accent
  « paysan »** sont volontairement ignorés : trop peu renseignés (constat sur
  les 148 voix annotées).

- Bouton de bascule entre les moteurs de voix (Kyutai ↔ XTTS v2) — modèle
  (n'annoncer « prêt » qu'avec `pret: true`) ; **ne jamais tuer un processus
  au hasard** (cibler par ligne de commande, comme

- Report des notes d'écoute dans les catalogues (étape 3 du listener) —
  **Monique** — un prénom masculin sur une voix féminine est un piège dans le
  casting ; - les **5 voix laissées en « – »** par Laurent avec une remarque
  de défaut (« probleme timbre », « probleme de souffle », « souffle »)
  devaient en fait

- Symboles ♀️ / ♂️ pour repérer le genre d'un coup d'œil — *Les deux pièges
  annoncés sont traités* : les symboles portent leur
- [x] **🇮🇳 Les 18 voix INDIENNES pour *Shantaram* — ✅ FAIT le 10/10/2026.**
  Paquet de NIMM Voix (`MEMO_FAMILLE_HINDI_10-10-2026`, dossier
  `passerelle_NIMM_ePub`) importé : 18 WAV `hindi_*` copiés dans
  `qwen_tts_service/voix/`, 18 lignes ajoutées à `references.csv` (**UTF-8 sans
  BOM, CRLF** — vérifié), `/voix` passe de **183 à 201**. Dans le catalogue
  (`modules/tts.py`, `QWEN_VOICES`), chaque voix porte un **prénom indien**
  (demande de Laurent : « si tu peux les nommer avec des prénoms Hindou ») et
  le **drapeau 🇮🇳** ; dans `data/annotations_voix.json` elles sont **classées
  « étranger », 0 étoile** → **hors casting automatique**, choisissables à la
  main (convention des voix à accent du 20/09/2026). Copie avant import de la
  base de textes : `references.bak_avant_hindi_20261010.csv` (idem pour
  `modules/tts.py` et `annotations_voix.json`). **Vérifié** : 18/18 fiches
  `role=etranger`, 18/18 `stars=0`, drapeau reconnu par le motif d'`app.js`,
  `py_compile` OK. Les 18 clones disent tout le texte (18/18 à 41/41 mots,
  contrôle de NIMM Voix).

- [x] **🎬 Les 3 voix de SÉRIE : Thyrion, Sersei et Saul — ✅ FAIT le 16/10/2026.**
  Demande de Laurent : « On va cloner des nouvelles voix […] Il y a Thyrion,
  Sersei et Saul. Elles ressemblent bien aux originales […] donc on va les
  appeler comme ça. » Clonage dans l'atelier NIMM Voix (pipeline
  `_cloner_et_ecouter.py`, moteur `qwentts.cpp`, lot
  `trois_voix_thyrion_sersei_saul_20261016` : 3 extraits de 17,1 à 17,4 s,
  clones fabriqués en 28 à 29 s chacun). **Contrôle machine** : les **3 clones
  disent 100 % du texte de contrôle** (41/41 mots, relus par Whisper) ; Laurent
  a gardé les trois à l'oreille. Entrée dans le service : 3 WAV copiés dans
  `qwen_tts_service/voix/` et 3 lignes de texte, la garde-robe passe de **201 à
  204**. **Où vivent ces lignes, et pourquoi** : posées d'abord dans
  `references.csv` (le fichier **versionné**), elles ont été **basculées le même
  soir dans `references_privees.csv`** (le fichier **hors dépôt**), **avant tout
  commit** — ce sont des répliques de dialogues d'œuvres sous droits, et la règle
  écrite du projet est qu'aucun texte de ce genre ne part sur le dépôt (c'est
  déjà le cas pour le texte de Maya). Le service lit les deux fichiers : **les
  204 voix ont toutes leur texte**. Outil de bascule :
  `_essais/_basculer_textes_series_prive_20261016.py` (rapport seul par défaut,
  `--ecrire` pour agir), avec **copies datées des deux CSV** ; les formats
  mesurés sont respectés (public **CRLF**, privé **LF**, UTF-8 sans BOM chez les
  deux).
  Catalogue `modules/tts.py` (`QWEN_VOICES`) : **identifiant = nom du fichier**
  (`Thyrion`, `Sersei`, `Saul`), **prénom = nom du personnage** (orthographe de
  Laurent), **drapeau français 🇫🇷** — **correction de Laurent le 16/10/2026** :
  « le drapeau doit être français, ce sont des voix 100 % françaises. Pas voix
  étrangères, ni de drapeau autre que FR » (la première idée, le drapeau
  britannique, venait de ce que les séries sont anglaises) — et **0 étoile** →
  **hors casting automatique**, choisissables à la main (même convention que les
  18 voix indiennes et Maya).
  **Aucune fiche d'écoute** dans `data/annotations_voix.json` : comme Maya et
  JEAN_EDGAR, on n'invente pas des critères (âge, timbre, accent) qu'on n'a pas
  mesurés — Laurent les notera à l'oreille le jour venu. Copies datées **avant** :
  `references.bak_avant_thyrion_sersei_saul_20261016.csv` et
  `modules/tts.py.bak_avant_thyrion_sersei_saul_20261016`. Outil neuf :
  `_essais/_entrer_voix_series_20261016.py` (**rapport seul** par défaut,
  `--ecrire` pour agir, idempotent). **DROITS : voix d'ACTEURS d'œuvres du
  commerce (Game of Thrones, Better Call Saul) → usage PRIVÉ dans l'atelier**,
  comme les extraits venus de livres audio du commerce ; le portage et le modèle
  restent libres (MIT / Apache-2.0). **Vérifié** : `_essais/_test_catalogue_qwen.py`
  (**204 voix**, tous les champs, aucun extrait absent), `test_voix/test_libelles_voix.py`
  (TOUT EST OK), `_verifier_faits_architecture.py` (0 écart) et `py_compile`.
  *Leçon notée au passage* : la documentation disait le `references.csv` en
  **fins de ligne LF** — il est en **CRLF** depuis début octobre (relevé du
  16/10 : 204 CRLF, aucun LF seul) : la note est corrigée dans
  `qwentts_service/LIRE_MOI.md`. *Écarté, et dit* : `JEAN EDGAR.mp3` (déposé le
  18/09, il a déjà son clone depuis le 28/09) et l'épisode `Game of Thrones`,
  que le pipeline ignore de lui-même (extension `.mp4` hors de sa liste audio).
  **⚠️ ET L'OREILLE A TRANCHÉ EN LECTURE, LE MÊME SOIR — c'est le fait le plus
  important de cette livraison, à lire absolument.** Laurent a écouté Thyrion et
  Saul **en lisant un vrai récit** : « ça n'est pas convaincant en lecture,
  quelque chose cloche ». Son diagnostic, écrit ici tel quel : « comme ça vient
  d'extraits de **dialogues**, les voix sont dans un **mood parlé**, non pas lu.
  […] Une voix qui vient d'un extrait parlé est difficilement adaptable pour du
  récit type narrateur. » **Ce que ça apprend** : le lot d'écoute d'un clonage ne
  fait dire qu'**une phrase de contrôle** (221 caractères) — il ne dit donc
  **rien** de la tenue d'un clone sur un récit entier. Les 3 voix **restent en
  place** (« on les laisse en place pour le moment »), à **0 étoile** donc hors
  casting automatique, et **aucun commit** n'a été fait ce soir-là pour cette
  raison. La piste de travail est un item ouvert (« Priorité 2 » : choisir un
  extrait selon l'USAGE — dialogue *vs* narration).

- [x] **🎭 CINQ VOIX DE PLUS dans la garde-robe : Aldo, Gus, Jesse, Vergès et Sandor — ✅ FAIT le 19/10/2026.**
  Mémo de NIMM Voix (`passerelle_NIMM_ePub`, `MEMO_5_VOIX_19-10-2026`) et lot
  `sorties\les_5_voix_retenues_20261019` : cinq voix françaises clonées par
  `qwentts.cpp` (ICL), gardées à l'oreille par Laurent (« 5/5 » pour les quatre
  premières, « le 04, D, est top » pour Sandor), **41/41 mots** du texte de
  contrôle pour quatre d'entre eux (**Jesse** : 40/41). **Garde-robe : 201 → 206** (5 WAV copiés dans
  `qwen_tts_service/voix/`, 24 kHz mono 16 bits, contrôlé). **Textes dans le
  fichier PRIVÉ** `references_privees.csv` (il passe de 1 à 6 lignes, **UTF-8
  sans BOM et LF**, son format d'origine) : ce sont des répliques de doublages
  d'œuvres du commerce, donc **jamais** dans `references.csv` (le public,
  versionné) — un texte commité resterait dans l'historique Git. Catalogue
  `modules/tts.py`, bloc `_VOIX_19_10_2026` : **identifiant = nom du fichier**
  (`Verges` sans accent), **prénom affiché = « Vergès »**, **genre M** (le « H »
  rend les voix invisibles), **drapeau français et rien d'autre** (précision de
  Laurent du 16/10), **0 étoile** → hors casting automatique, choisissables à la
  main. Outil neuf `_essais/_entrer_5_voix_20261019.py` (**rapport seul** par
  défaut, `--ecrire`, idempotent, **copie datée automatique** du privé avant
  écriture) et vérification dédiée `_essais/_verifier_5voix_20261019.py`.
  Copies datées : `references_privees.csv.bak_avant_5voix_20261019`,
  `modules/tts.py.bak_avant_5voix_20261019`. **Vérifié** : `py_compile`,
  **206 entrées** de catalogue et **206 WAV**, les 5 voix avec leur WAV et leur
  texte, aucun identifiant en double, aucun texte de ces voix dans le public.
  **DROITS : voix d'ACTEURS de doublages → usage PRIVÉ dans l'atelier.**
  *Trois écarts de documentation corrigés au passage* (c'est le disque qui a
  raison) : `qwen_tts_service/LIRE_MOI.md` et `qwentts_service/LIRE_MOI.md`
  annonçaient **204** voix et des textes de série encore dans le privé, alors
  que les 3 voix de série ont été **retirées le 17/10** (201 voix, privé réduit à
  `Maya_normale`, tuple `_VOIX_SERIES_16_10_2026` vide). Les deux modes d'emploi
  disent maintenant **206**, avec les comptes exacts des deux fichiers de texte.

- [x] **🎙️ DOUZE VOIX MLS POUR LES PETITS RÔLES — ✅ FAIT le 21/10/2026.**
  Mémo de NIMM Voix (`passerelle_NIMM_ePub`, `MEMO_VOIX_MLS_20-10-2026`) et lot
  `sorties\voix_mls_train_pretes_20261020\08_banque_finale` : **28 lecteurs MLS**
  (Meta / LibriVox, **CC BY 4.0**) clonés, **24 retenus à l'oreille** par
  Laurent, mais **9 étaient DÉJÀ chez nous** sous un identifiant `cml` (même
  lecteur LibriVox, autre passage — vérifié par identifiant, genre et F0) : il ne
  restait que **15 timbres vraiment neufs (13 F, 2 H)**. **Douze sont entrés** :
  Albertine, Angèle, Clémence, Antoinette, Élise, Bernadette, Denise, Léonie,
  Margot, Germaine, Marcelle et Rose — **garde-robe 206 → 218** (12 WAV
  `MLS_<lecteur>_F_reference.wav` dans `qwen_tts_service/voix/`, 24 kHz mono
  16 bits vérifié), **`references.csv` 201 → 213 lignes** (UTF-8 sans BOM,
  **CRLF**, contrôlé), **fiches d'écoute 554 → 566**.
  **TRANCHE PAR LAURENT ce jour** : (1) **n'importer que les voix sûres** — les
  trois dont le texte de référence est à arbitrer (`MLS_5232_F`, `MLS_1817_H`,
  `MLS_2904_H`, corrections encore vides dans `09_textes_a_relire.csv`) restent
  **dehors** : un texte qui ne colle pas à l'audio fait bégayer le clone (leçon
  du 19/10). Ce sont **les deux seuls hommes** du lot : **aucun timbre masculin
  n'est entré** ; NIMM Voix en propose d'autres sur demande. (2) **Remplacer les
  prénoms déjà pris** : **10 des 15** propositions du mémo doublonnaient une voix
  existante (`Amélie` = `ff_amelie`, `Delphine` = `ff_delphine`, `Solange` =
  `Femme002`, `Yvette` = `Femme003`, `Firmin` = `homme_grave_6546546`, `Marius`
  = `Homme001`, `Blanche`, `Fanny`, `Jeanne`, `Ninon`) → remplaçants ci-dessus.
  Catalogue `modules/tts.py`, bloc `_VOIX_MLS_20_10_2026` placé **après le bloc
  hindi** : **0 étoile** → **hors du pool automatique** (un figurant ne doit pas
  voler la voix d'un personnage), **genre `M`** pour un homme (jamais `H`),
  **drapeau français** et accents nommés (`paysan` pour Bernadette, `quebecois`
  pour Denise). **DROITS : personnes RÉELLES, CC BY 4.0** → attribution
  « MLS / LibriVox » obligatoire en cas de diffusion, et le droit de la
  personnalité reste entier (plus strict en France) : **usage privé, prudence
  avant tout partage large**. Outils neufs : `_essais/_verif_voix_mls_20261021.py`
  (**rapport avant import** : format, doublons d'identifiant, **prénoms déjà
  pris**, remplaçants libres, textes à arbitrer),
  `_essais/_entrer_voix_mls_20261021.py` (**rapport seul** par défaut,
  `--ecrire`, `--avec-arbitrage`, idempotent, **copies datées automatiques** de
  `references.csv` et `annotations_voix.json`) et
  `_essais/_verifier_import_mls_20261021.py` (contrôle après coup). Copies
  datées : `references.csv.bak_avant_mls_20261021`,
  `annotations_voix.json.bak_avant_mls_20261021`,
  `modules/tts.py.bak_avant_mls_20261021`. **Vérifié** : `py_compile`,
  **218 entrées de catalogue et 218 WAV**, 12/12 lignes à 5 colonnes et texte
  non vide, 12/12 fiches à 0 étoile, `references.csv` sans BOM et **tout en
  CRLF**, **`test_pool_casting.py` OK** (les 12 sont bien écartées du pool) et
  **`test_lire_moi.py` OK**. **RESTE À FAIRE** : (a) répondre à NIMM Voix
  (**218 voix** au catalogue, pas les 215 annoncés — le mémo comptait 200
  publiques, il y a aussi 6 privées —, et un `POST /tts` sur
  `qwen:MLS_10620_F`) ; (b) importer les **3 voix en attente** dès que les textes
  sont corrigés ; (c) **trancher l'annexe C du mémo** (le **tirage des
  figurants** dans `voice_casting.py` : `FIGURANTS_F`/`FIGURANTS_M`, et
  `_variante_generique(rang // len)`) — **PAS faite**, c'est un chantier à part :
  elle change la voix de tous les petits rôles d'un re-cast, elle demande de
  toucher aussi `frontend/app.js` (`_CAST_VOIX_GENERIQUES`) et elle **casse
  aujourd'hui le test 6b** de `test_pool_casting.py`, qui exige 20 couples
  (hauteur, vitesse) différents — il devrait alors compter le **timbre** en plus.
- [x] **📊 LA BARRE DE PROGRESSION DES CARTES DE LIVRES DISAIT « ENTAMÉ », PAS « OÙ J'EN SUIS » — LIVRÉ le 08/12/2026.** Remarque de Laurent : « ces barres font toutes la même taille, donc elles ne représentent pas le niveau d'avancement — elles disent juste que le livre a été entamé ». C'était exact : `renderLibrary` (`frontend/app.js`) écrivait une largeur **fixe de 35 %** dès que le livre était entamé. La barre reçoit maintenant un **vrai pourcentage** : `list_books()` (`main.py`) ajoute `progress_pct`, calculé au **poids des mots** (`_pourcentage_avancee`) et non au numéro de chapitre — les chapitres d'un même livre vont de 1 000 à 40 000 mots, donc « chapitre 3 sur 38 » annoncerait 8 % là où on est à 3 %. Le poids de chaque chapitre est noté **une fois** dans la nouvelle colonne `books.chapter_words` (à l'import, et pour les livres déjà en base par `_remplir_chapitres_livres.py`) : compter les chapitres à chaque affichage de la bibliothèque coûtait **5,5 s pour les 18 livres** (mesuré). Position prise **au début du chapitre en cours** — approximative, comme demandé —, et un livre à peine commencé garde 2 % de barre pour ne pas perdre le signal « entamé ». **Remplissage : 18/18** ; **contrôle** `_verifier_barre_progression.py` **OK** (17 livres + 8 cas construits) ; `node --check frontend/app.js` **OK** ; audit `_verifier_faits_architecture.py` **0 écart**. **Copie de la base** : `data/nimm_epub.db.bak_avant_barre_progression_20261208`. **RESTE** : l'œil de Laurent sur la bibliothèque (relancer l'app — `START.bat` arrête l'ancien serveur tout seul) ; si un jour on veut plus fin, la finesse suivante serait la position **dans** le chapitre (`progress.cursor_idx`), qui demande de noter aussi le nombre de phrases par chapitre.
