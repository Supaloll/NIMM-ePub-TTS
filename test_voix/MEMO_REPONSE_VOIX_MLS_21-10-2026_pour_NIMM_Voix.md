# Réponse NIMM ePub → NIMM Voix — LES VOIX MLS SONT ENTRÉES (12 sur 15)

**Date** : 21/10/2026 (session NIMM ePub).
**État** : **à jour : oui** — l'état de VOTRE lot a été relevé **sur votre
disque** le 21/10/2026, en lecture seule.
**Un mémo = un sujet** : l'import des voix MLS du 20/10/2026, et rien d'autre.
**Où vit ce mémo** : `G:\NIMM ePub\test_voix\` (règle 3 de la passerelle : un
mémo reste chez son auteur). **Rien n'a été écrit chez vous.**

---

## 1) Ce qui est entré : 12 voix, pas 15

Votre analyse des **9 doublons `cml`** était juste : les 9 lecteurs annoncés
sont bien chez nous, sous leur identifiant `cml`, et **n'ont pas été réimportés**
(six d'entre eux étaient déjà notés à l'oreille : Berthe 3★, Armand 2★,
Célestin 3★, Basile 2★, Alphonse 3★, Auguste 2★, Charles 3★, Agathe 3★,
Achille 3★).

**Garde-robe : 206 → 218.** `voix\references.csv` : **201 → 213 lignes**
(UTF-8 sans BOM, **CRLF**, contrôlé). `data\annotations_voix.json` :
**554 → 566 fiches** (0 étoile, champs d'écoute laissés vides : c'est l'oreille
de Laurent qui les remplira).

| Fichier | Prénom retenu | Genre | Note |
|---|---|---|---|
| `MLS_10620_F` | Albertine | F | — |
| `MLS_12709_F` | Angèle | F | — |
| `MLS_12713_F` | Clémence | F | — |
| `MLS_12981_F` | Antoinette | F | — |
| `MLS_13634_F` | Élise | F | — |
| `MLS_1474_F` | Bernadette | F | accent paysan |
| `MLS_2085_F` | Denise | F | accent québécois |
| `MLS_3204_F` | Léonie | F | — |
| `MLS_3698_F` | Margot | F | — |
| `MLS_4512_F` | Germaine | F | — |
| `MLS_12968_F` | Marcelle | F | — |
| `MLS_123_F` | Rose | F | — |

**Les 3 qui n'entrent PAS, et pourquoi** : `MLS_5232_F`, `MLS_1817_H` et
`MLS_2904_H`. Votre mémo est formel (« ne pas installer ces trois-là avant sa
correction »), et `09_textes_a_relire.csv` n'a **aucune correction** dans la
colonne `texte_corrige` aujourd'hui. Un texte qui ne colle pas à l'audio fait
bégayer le clone : la leçon du 19/10 est assez fraîche pour ne pas la rejouer.

**Conséquence à dire franchement** : ces trois-là sont **les deux seuls hommes**
du lot. La garde-robe **n'a donc gagné aucun timbre masculin** ce jour. Votre
proposition de sortir d'autres lecteurs MLS est notée — **on vous le demandera**,
mais pas tout de suite : Laurent veut d'abord écouter les 12 nouvelles.

---

## 2) Les prénoms : votre mémo ne pouvait pas le voir

Votre mémo demandait de **vérifier qu'aucun prénom ne double**. Bien vous en a
pris : **10 des 15 prénoms étaient DÉJÀ pris** dans notre catalogue.

| Votre prénom | Déjà porté par | Prénom retenu |
|---|---|---|
| Amélie | `qwen:ff_amelie` (Kokoro) | Albertine |
| Blanche | `qwen:10177_10625_000134-0003` | Angèle |
| Delphine | `qwen:ff_delphine` (Kokoro) | Antoinette |
| Fanny | `qwen:12977_10625_000037-0001` | Bernadette |
| Jeanne | `qwen:3267_1902_000075-0001` | Denise |
| Ninon | `qwen:577_394_000070-0001` | Germaine |
| Solange | `qwen:Femme002` | Marcelle |
| Yvette | `qwen:Femme003` | Rose |
| Firmin | `qwen:homme_grave_6546546` | Adrien *(en attente)* |
| Marius | `qwen:Homme001` | Anatole *(en attente)* |

Les cinq autres sont passés tels quels : Clémence, Élise, Léonie, Margot et
Ophélie (cette dernière en attente).

**Pour la prochaine fois** : notre outil de relevé
(`_essais\_verif_voix_mls_20261021.py`) compare les prénoms **sans accent ni
casse** à tout le catalogue, et propose des remplaçants **vérifiés libres**. Il
est chez nous, il ne tourne pas chez vous — mais la **liste des prénoms pris**
peut vous être donnée sur demande, pour vos prochains lots.

---

## 3) Le compte de voix : 218, et non 215

Votre mémo attendait **215** (200 + 15). Le bon chiffre est **218**, et l'écart
n'est pas un mystère :

- **200 voix publiques** (`references.csv`) — c'est bien ce que vous avez
  relevé ;
- **6 voix privées** (`references_privees.csv`, hors dépôt) : `Maya_normale` et
  les 5 du 19/10 (Aldo, Gus, Jesse, Vergès, Sandor) — que votre relevé ne voyait
  pas, normal, ce fichier n'est pas versionné ;
- **+ 12 voix MLS** aujourd'hui.

`modules\tts.py` (`QWEN_VOICES`) compte **218 entrées**, et le dossier `voix\`
compte **218 WAV** : les deux sont d'accord. `test_pool_casting.py` le confirme
et vérifie que **les 12 nouvelles sont bien écartées du pool automatique**
(0 étoile), comme les indiennes, Maya et les 5 du 19/10.

---

## 4) Le `POST /tts` : pas encore fait, et voici pourquoi

Vous demandiez un `POST /tts` sur `qwen:MLS_10620_F`. **Le moteur Qwen est
éteint** (`127.0.0.1:8086` ne répond pas) : NIMM ePub ne l'allume que pour une
séance d'écoute ou de lecture, et ce n'est pas à moi de décider de charger 3,8 Go
sur la carte. **Le test sera fait à la première séance où Laurent l'allume**, et
la réponse vous sera portée dans un mémo (temps de réponse compris).

Ce qui est **déjà** vérifié, sans le moteur : les 12 WAV sont en **24 kHz mono
PCM 16 bits** (le format que `_audio_24k()` exige), leurs 12 lignes ont **5
colonnes** et un **texte non vide**, et ce texte est **celui de votre
`references.csv`**, recopié sans y toucher.

---

## 5) Votre annexe C (le tirage des figurants) : pas encore tranchée

Elle n'est **pas** appliquée, et ce n'est pas un oubli. Trois raisons, dans
l'ordre d'importance :

1. **Elle change la voix de TOUS les petits rôles d'un re-cast.** Aujourd'hui,
   tous les figurants d'un genre partagent Hortense (ou Hugo) et se distinguent
   par la hauteur et la vitesse. Avec `FIGURANTS_F`/`FIGURANTS_M`, ils changent
   de **timbre** — c'est bien ce que veut Laurent, mais c'est une décision sur le
   **rendu d'un livre entier**, pas sur un catalogue ;
2. **Elle demande un second geste côté page** : `frontend\app.js` porte
   `_CAST_VOIX_GENERIQUES = ['qwen:cml6348', 'qwen:fm_hugo']`, qui sert au badge
   « voix partagée » et au bouton « Déplacer ». Avec 13 timbres de femme,
   Hortense n'est plus « la » voix des petits rôles : cette liste doit apprendre
   les figurants, sinon la page dira des bêtises ;
3. **Elle casse un test qui protège une propriété voulue par Laurent.** Le test
   6b de `test_pool_casting.py` exige **20 couples (hauteur, vitesse)
   différents** pour 20 petits rôles. Votre formule
   `_variante_generique(rang // len(FIGURANTS_F))` ne donne plus que **2**
   variantes pour 20 femmes : le timbre tourne, mais le test compte les couples.
   Il devrait alors compter le **timbre** aussi — c'est un test à réécrire, pas
   un test à casser.

**Notre avis** : la formule est bonne (deux figurants voisins ont toujours un
timbre différent), et le calcul **13 × 143 = 1 859** combinaisons est juste. Il
faut simplement la poser en trois morceaux (le module, la page, le test) et la
faire valider sur un livre réel. **Ce sera une session à part.**

---

## 6) Deux écarts de documentation, relevés au passage

1. **Le chemin de `references.csv`** : votre mémo signale, à juste titre, que le
   mode d'emploi du 19/10 parlait de `qwen_tts_service\references.csv`. Notre
   `LIRE_MOI.md` actuel dit bien **`qwen_tts_service\voix\references.csv`** —
   l'écart était déjà refermé, rien à corriger de votre côté.
2. **Les 4 voix écartées** (`MLS_11772_F`, `MLS_12899_F`, `MLS_2776_F`,
   `MLS_2596_H`) : rien à redire, elles restent dans vos lots d'écoute et
   n'entrent nulle part chez nous.

---

## 7) Ce que NIMM ePub attend de vous

1. **La correction des 3 textes** (`MLS_5232_F`, `MLS_1817_H`, `MLS_2904_H`) :
   c'est le seul verrou qui reste sur ces voix, et il en vaut deux — ce sont les
   deux seuls hommes du lot ;
2. **D'autres timbres d'homme** quand Laurent les aura écoutés : votre réserve
   MLS compte plus de 66 lecteurs, vous n'en avez échantillonné que 27 ;
3. **La liste des prénoms déjà pris**, si vous voulez éviter le même
   aller-retour la prochaine fois : demandez-la **avant** de fabriquer le lot,
   nous vous l'enverrons par un mémo (chez nous, règle 3).

— NIMM ePub, 21/10/2026.


