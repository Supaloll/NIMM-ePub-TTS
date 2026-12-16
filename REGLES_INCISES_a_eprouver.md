# Les règles de retrait des incises — à éprouver

**Ce document est fait pour être donné TEL QUEL à un autre assistant (LLM).**
Son but : trouver les phrases où ces règles se trompent. Écrit le 19/09/2026,
**mis à jour le 18/11/2026**.

> **Ce qui a changé le 18/11/2026**, après une mesure sur trois livres : le
> module reconnaît depuis le 24/09/2026 les **incises inversées** (« m'a-t-il
> dit », « ai-je répondu », « demanda-t-elle ») ; le programme est passé de
> « incises toujours muettes » à un **réglage par livre** (muettes, ou lues par
> le narrateur) ; et **97 contrôles automatisés** protègent maintenant le module.
> La section 4 donne les **cas réels mesurés le 18/11/2026** : ce sont eux qui
> restent à traiter.
>
> **Ce qui a changé le 08/12/2026** : six motifs sont passés sur la même phrase,
> et **deux d'entre eux trouvent souvent la même incise** (« , se dit-il, »).
> Elle était donc retirée **deux fois**, sur des indices qui avaient déjà bougé,
> ce qui **détruisait des mots prononcés** :
>
>     le livre dit     : « Voyons, se dit-il, soyons homme !
>     avant le correctif : « Voyons me !
>     depuis            : « Voyons soyons homme !
>
> Le module **dédoublonne** maintenant les incises et **garantit que deux
> incises ne se recouvrent jamais** (le plus à gauche gagne) ; une incise qui
> contient « ? », « ! » ou « ; » est **refusée** (un signe fort coupe la
> parole : le motif a débordé sur la réplique). Mesure : **33 phrases** de
> 15 livres étaient touchées, et **59 phrases** retrouvent du texte perdu —
> **aucun texte vidé, aucun raccourci**. Le banc d'incise est passé de
> **3 contrôles en échec** (« se demanda-t-elle », « se reprit-il ») à
> **108 contrôles / 0 échec**. Le **texte affiché** ne change toujours pas :
> seule la version **parlée** est réparée.
>
> **Et la liste des verbes s'est agrandie le même soir** (signalement de Laurent :
> « – Ah, quand-même, **plaisanta-t-il**, on se détend un peu… » était **tout**
> lu par le dentiste, parce que « plaisanta » n'était pas dans la liste). Mesure
> sur 15 livres castés : **131 formes** de verbes de parole n'étaient pas vues
> (« commenta » 12 fois, « approuva » 13, « rétorqua » 13, « annonça » 10,
> « affirma » 9, « pensa » 9…). **La liste est maintenant en deux morceaux, et
> c'est volontaire** :
>
> - `VERBES` : la liste historique, utilisée par **tous** les motifs. Rien n'y a
>   été ajouté.
> - `VERBES_NOUVEAUX` : les formes ajoutées. Elles ne sont acceptées que dans
>   **trois** motifs, ceux où la suite ne peut pas être ambiguë :
>   le **pronom sujet** (`, plaisanta-t-il`), le **nom propre**
>   (`, commenta Geemader`) et l'**inversion** (`, m'a-t-il plaisanté`).
>   ⚠️ **Jamais** avec un article : le motif historique accepte « article + nom »
>   pour pouvoir lire « , dit **le comte** », mais un verbe ajouté y ferait entrer
>   des **compléments** — mesuré, et c'est le piège :
>
>         « Le général, encore une fois dompté, hésita un instant ; »   -> NARRATION
>         « Il répartit la somme entre les héritiers. »                  -> NARRATION
>
>   Ces deux-là sont désormais **laissés tels quels** (un test les gèle). Coût de
>   l'ajout, mesuré : **336 phrases** dont la version parlée change sur
>   129 418 examinées, **0 phrase vidée**, et **aucune fausse incise « verbe +
>   article »** (vérifié après coup : `test_voix/_diag_verbes_risques.py` répond
>   « aucun »). Cinq verbes ont même été **écartés après mesure**
>   (« reconnut », « hésita », « repartit », puis « jeta », « prévint »).

---

## 1. Le contexte (ce que fait le programme)

Le programme lit des romans à voix haute avec **une voix différente par
personnage**. Avant d'envoyer une phrase au moteur vocal, un **nettoyage** est
appliqué.

**Règle d'or : le texte AFFICHÉ ne change jamais.** Seule la version *parlée*
est nettoyée.

Une des opérations du nettoyage consiste à **retirer les incises de parole** :
les bouts qui disent *qui* parle (« , dit-il, », « , répondit le comte, »).
Pourquoi : avec une voix par personnage, l'auditeur *entend* déjà qui parle ; ces
incises coupent la réplique en deux.

Exemple réel :

    le livre dit     : — Il partit, dit-il.
    le moteur reçoit : — Il partit.

---

## 2. Les règles, dans l'ordre

### Étape A — repérer ce qui RESSEMBLE à une incise

**Quatre** formes sont cherchées :

1. **Incise à pronom** : une virgule ou un tiret, puis un VERBE de parole, le
   « t » euphonique éventuel, puis un pronom.
   → `, dit-il` • `, s'écria-t-elle` • `, se demanda-t-elle` • `, ajouta-t-on`
2. **Incise à nom** : une virgule ou un tiret, puis un VERBE de parole, puis un
   nom. Ce nom peut être un nom propre (`Morrel`), une civilité avec point
   (`M. de Villefort`), un démonstratif (`celui-ci`), ou un **nom commun avec
   article** (`le comte`, `la jeune fille`).
   → `, dit Barrois` • `, dit M. de Villefort` • `, dit le comte` • `, fit celui-ci`
3. **Incise en TÊTE de phrase** (elle ouvre le morceau) :
   → `fit celui-ci avec sa voix demi-railleuse, comment vous portez-vous ?`
4. **Incise INVERSÉE** (ajoutée le 24/09/2026) : le pronom passe **avant** le
   verbe (avec le « t » euphonique), au passé composé comme au passé simple.
   → `, m'a-t-il dit` • `, m'annonça-t-il` • `, ai-je répondu` • `, a-t-il confirmé`
   C'est la forme la plus courante d'un roman à la première personne, et elle
   échappait entièrement au module : mesure du 24/09/2026, **157 incises sur
   164** de cette famille dans « 22/11/63 », **56 sur 72** dans le tome 5 — et
   Laurent les **entendait** dites par le personnage.

Un **verbe de parole** est un mot d'une **liste fermée** (~110 formes). Les plus
courants : dit, dis, dirent, répondit, répond, répliqua, s'écria, cria, demanda,
reprit, ajouta, murmura, poursuivit, continua, hasarda, observa, remarqua,
s'exclama, prononça, balbutia, soupira, grommela, gronda, tonna, vociféra,
interrompit, fit, répéta, avoua, déclara, conclut, acheva, commença, termina,
insista, objecta, riposta, répartit, interrogea, questionna, exigea, ordonna,
supplia, pria, songea, gémit, sanglota, plaida, protesta, appela, conseilla —
plus leurs formes à l'imparfait (disait, répondait, demandait, ajoutait,
reprenait, murmurait, continuait, répétait, criait, observait, songeait,
pensait, expliquait, racontait, déclarait, balbutiait, soupirait, grommelait,
insistait, avouait, concluait).

⚠️ **Un verbe de parole qui n'est pas dans cette liste n'est pas détecté du
tout** : l'incise reste et sera lue.

### Étape B — décider si on PEUT la retirer

Une incise n'est retirée que si elle est :

- **fermée** : ce qui suit commence par une **virgule** ou un **point-virgule** ;
- ou **terminale** : il ne reste rien après, ou seulement un point, un point
  d'exclamation, un point d'interrogation, des points de suspension, ou un
  guillemet fermant.

Sinon on essaie d'**étendre** (étape C). Si ça ne suffit pas, **on ne retire
rien du tout** : l'incise reste et sera lue.

### Étape C — étendre jusqu'à la virgule suivante

« , dit-il au comte, » → l'extension emporte « au comte, ». Bornes :

- une seule virgule au plus ;
- la suite ne doit contenir **aucune ponctuation forte** (`. ! ? … : ;`) ;
- la suite ne doit pas dépasser ~70 caractères.

### Étape D — la relative part avec l'incise

Si l'incise est suivie d'une **relative** (qui, dont, où, auquel, laquelle…),
elle part avec elle :

    — C'est magnifique, dit Cavalcanti, qui se grisait à ce bruit.
    → — C'est magnifique.

Mais on s'arrête à un **décrochage de sens** : un point-virgule, ou une
conjonction de coordination (`mais`, `or`, `car`, `donc`, `cependant`, `puis`…).
La relative **coordonnée** (`et qui…`) part avec l'incise ; le `que` de
conjonction, non.

### Étape E — une phrase qui n'est QU'une incise

« demanda Morrel. » ne devient pas vide : le programme joue un **court silence**
(150 ms) à la place. Sinon le moteur vocal recevrait un texte vide, et la phrase
disparaîtrait de l'écoute.

### Étape F — le nettoyage final

- la **ponctuation basse restée en tête** de phrase après un retrait est
  supprimée (espace, `,` `;` `:` `.` `…`) — mais **jamais** le tiret de dialogue
  ni le guillemet ouvrant, qui sont légitimes ;
- `;` devient `,` ; ` : ` devient `,` ; les parenthèses deviennent des virgules ;
- le `!` devient `,` dans une phrase **courte** (25 caractères ou moins), et `.`
  dans une phrase entière ;
- un point final n'est jamais ajouté après « Monsieur », « Madame », « Docteur »…

---

## 3. LES GARDE-FOUS (ce qui ne doit JAMAIS arriver)

1. **Jamais de mot orphelin.** « j'écoute, répondit le jeune homme ; parlez. » ne
   doit JAMAIS donner « j'écoute jeune homme ; parlez. » (le mot reste collé,
   le sens casse).
2. **Jamais de phrase vidée** (sinon : plus aucun son).
3. **Jamais de suppression du sujet de la réplique** : seuls les mots de
   l'incise partent.
4. **La casse et la forme du nom comptent** : `répondit le jeune homme` est une
   incise, mais pas `répondit avec humeur` (pas de nom) ni `répondit fort`.
5. **Frontière de mot** : « maudit-il » ou « interdit-elle » ne doivent pas être
   pris pour « dit-il » / « dit-elle ».

---

## 4. EXEMPLES (déjà connus — ne les repropose pas)

**RETIRÉ** (le texte parlé) :

    — Il partit, dit-il.                                → — Il partit.
    — Le fait est, dit Barrois, que je meurs de soif.   → — Le fait est que je meurs de soif.
    — Il partit, dit-il en souriant.                    → — Il partit.
    bonjour, dit-il au comte.                           → bonjour.
    j'écoute, répondit le jeune homme ; parlez.         → j'écoute ; parlez.
    criait Villefort ; où est-il ?                      → où est-il ?      (incise en tête)

**GARDÉ** (et donc **lu**, faute de mieux) :

    — Mais vous, mademoiselle, dit Morrel vous qui êtes si chère ?   (incise NON fermée)
    ajouta Valentine en s'adressant à Noirtier.                      (la phrase n'est QUE l'incise)
    — Non, dit avec un imperceptible sourire de mépris le comte.     (complément AVANT le nom)

**CAS CONNUS ET NON RÉSOLUS** (à ne pas re-signaler, sauf si tu apportes mieux) :

    — Eh !        (une interjection de 5 caractères : le moteur invente un mot)
    dit Mme Danglars en signant.     (civilité SANS point : le motif s'arrête à « Mme »)
    , dit avec un sourire le comte   (complément avant le nom : non détecté)

### 4 bis. LES CAS RÉELS MESURÉS LE 18/11/2026 (le gisement à traiter)

Mesure faite sur trois livres du projet : les incises **retirées** sont déjà
nombreuses (856 dans le tome 5, 359 dans « 22/11/63 », 253 dans *Terrienne*),
mais certaines restent **gardées** — donc **lues**, et lues par le personnage
puisque le morceau lui appartient. C'est le défaut que Laurent entend :

| Livre | phrases | incise retirée | incise **gardée** (donc lue) |
|---|---|---|---|
| Monte-Cristo T5 | 5 127 | 856 | **101** (2,0 %) |
| 22/11/63 | 25 216 | 359 | **54** (0,2 %) |
| Terrienne | 8 610 | 253 | **33** (0,4 %) |

Phrases **réelles** restées lues, et la famille qu'elles semblent former :

    — Oui, dit-il posément.                                     (adverbe après)
    — Un type bien, dit-elle seulement.                          (adverbe après)
    reprit Geemader pour la troisième fois.                      (complément après)
    demanda Mme de Villefort éludant la question.                (participe présent après)
    demanda la voix métallique et contenue de Mme de Villefort.  (le nom est LOIN du verbe)
    m'a-t-elle dit de ce ton cassant que prennent les gens…      (extension > 70 caractères)

⚠️ **Le point à comprendre avant de proposer** : ces incises ne sont pas
« incomprises », elles sont **refusées par prudence**. La règle n'accepte de
retirer une incise que si elle est **fermée par une virgule** ou **terminale**.
« dit-il posément » n'est ni l'un ni l'autre : on ne retire rien, et le texte
part au moteur tel quel. Le levier est donc **local et gratuit**, pas un appel
à un modèle.

---

## 5. TA MISSION

> **Ce qui a déjà été fait — ne le refais pas.** Le 19/09/2026, deux assistants
> ont planché sur ces règles. Le premier (Claude) a **lu le code et fait tourner
> plus de 100 phrases** : ses cas ont été retenus. Le second (Mistral) a
> raisonné « au bon sens », sans exécuter : sur 11 cas proposés, **2 seulement
> étaient vrais**, trois de ses « défauts graves » étaient le comportement
> **voulu**, et son conseil principal était **dangereux** (il proposait de ne pas
> retirer l'incise quand le mot suivant est le sujet de la phrase, ce qui
> supprimerait une foule de retraits légitimes). D'où la règle du jeu ci-dessous.

Tu es un **chercheur de failles**. On te donne ces règles ; ton but est de
trouver les phrases **françaises réalistes** (roman du XIXᵉ siècle, style Dumas,
et roman contemporain à la première personne) où elles se trompent.

Cherche trois familles de défauts, par ordre d'importance :

**A. RETRAIT À TORT** *(le plus grave)* — la règle retire du texte qui ne devait
pas partir : un mot de la réplique, un morceau de description, le sujet…
Donne la phrase, ce que la règle fait, et pourquoi c'est faux.

**B. RETRAIT MANQUÉ** — l'incise reste lue alors qu'elle devrait partir. Cherche
en particulier :
- les **verbes de parole absents de la liste** (chuchota, susurra, rugit, bégaya,
  persifla, lança, jeta, lâcha, rétorqua, s'indigna, s'écria-t-il de nouveau…),
- les **constructions inhabituelles** : incise au milieu d'une incidente, incise
  après un point d'exclamation, **deux incises dans la même phrase**, inversion
  AVEC UN NOM avant le verbe (« le comte dit », « ce fut Morrel qui répondit »)
  — les inversions à **pronom** (« m'a-t-il dit ») sont désormais gérées, ne les
  cherche plus —, incise après une parenthèse, incise avec le verbe avant le nom
  (« demanda, d'une voix sèche, le comte ») ;
- **et surtout la famille mesurée le 18/11/2026** (section 4 bis) : un
  **complément court** qui suit le verbe et le nom (« dit-il posément », « reprit
  Geemader pour la troisième fois »), un **participe présent** après
  (« demanda Mme de Villefort éludant la question »), et un **nom éloigné du
  verbe** (« demanda la voix métallique et contenue de Mme de Villefort »).

**C. EFFET DE BORD** — la règle produit un texte bizarre : double virgule,
ponctuation orpheline, phrase qui perd son sens, majuscule en plein milieu, deux
incises qui se chevauchent.

**Contraintes** : pas de phrases artificielles ; pas de cas déjà cités en
section 4 ; et **explique toujours par quelle étape précise le défaut passe**.

---

## 6. CE QUE TU DOIS RENDRE

### La règle du jeu (elle vient d'un échec réel)

- **Exécute** : le module est joint avec ce document (`modules/incises.py`).
  Fais-le tourner sur tes phrases, et donne la **sortie réelle** (texte avant →
  texte après). Une proposition non testée ne sera pas retenue : c'est ce qui a
  coulé le second assistant du 19/09.
- **Explique par quelle étape le défaut passe** (A, B, C, D, E ou F).
- **Mesure ce que tu peux mesurer**, et **dis clairement quand tu ne peux pas** :
  les textes des livres restent privés, donc ne fabrique pas de statistiques.
- **Trois propositions maximum**, classées par (gain attendu / risque de casser).
  Une règle simple et vérifiable vaut mieux qu'une réécriture élégante.
- Le **garde-fou** à ne jamais franchir : une version naïve essayée le 19/09
  abîmait **78 % des phrases qu'elle touchait** (588 sur 756). On préfère une
  incise lue à une réplique amputée.

Un tableau, une ligne par cas trouvé :

| # | Phrase du livre | Ce que la règle fait | Le défaut | Gravité | Correction proposée |
|---|---|---|---|---|---|

Puis, à la fin : **les 5 cas les plus dangereux**, classés, avec la raison.

Si une famille ne te donne rien, **dis-le franchement** plutôt que d'inventer
des cas impossibles : on préfère un « je n'ai rien trouvé » honnête à dix faux
positifs.
