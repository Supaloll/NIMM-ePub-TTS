# -*- coding: utf-8 -*-
"""LA PASSE ECHANGES : relire un dialogue comme une CONVERSATION (15/12/2026).

D'ou elle vient. Dans *Terrienne*, chapitre 2, phrases 308 a 317, la Passe 1
avait inverse tout un echange : le modele s'etait decale d'un tour, puis avait
continue a alterner A PARTIR DU MAUVAIS PIED. La cause : la Passe 1 envoie des
LOTS de 150 phrases numerotees et demande un locuteur par phrase -- un
formulaire -- et son prompt ne dit JAMAIS que les repliques en tiret alternent.

Ce que fait cette passe. Elle regroupe les phrases d'un chapitre en ECHANGES
(une conversation : suite de repliques separees par trois phrases de narration
au plus), puis envoie a l'IA **un echange par appel** -- la conversation entiere
sous les yeux du modele. On ne renvoie que les echanges SUSPECTS : ceux ou deux
repliques consecutives portent le meme locuteur, ou dont un paragraphe melange
deux voix.

Une seule copie de la regle : `modules/echanges.py` (le casting l'appelle) ;
`test_voix/_passe_echanges_decouper.py` et `_PAYANT_passe_echanges.py` ne font
que l'appeler.

MESURES DU 15/12/2026 (*Terrienne*, chapitre 2) : les 10 phrases 308-317
corrigees exactement dans le bon sens, 1 centime par essai. Trois pieges
corriges en route, chacun par une mesure :
  - la fiche entiere du livre (70 noms) lui fait prendre « Conducteur » (un
    personnage d'un AUTRE passage) pour Etienne Virgil -> fiche du CHAPITRE ;
  - un echange qui avalait deux scenes a donne « Gabrielle Collodi » pour Anne
    -> la pause de narration se compte en PHRASES, pas en paragraphes ;
  - un plafond de 40 phrases coupait la conversation en deux -> 60 phrases, et
    la coupe se fait a la plus longue pause de narration.
"""
import json

from modules.decoupage import (REGLE_ACTUELLE, REGLE_DIALOGUE,
                               REGLE_ACTUELLE_RECOLLE, REGLE_DIALOGUE_RECOLLE,
                               phrases, phrases_avec_positions)

# Phrases de narration tolerees AU MILIEU d'un echange. Au-dela, la
# conversation est finie et une autre commence.
MAX_NARRATION = 3
# Taille maximale d'un echange envoye au modele, en phrases. Au-dela on coupe
# a la PLUS LONGUE pause de narration (jamais au milieu d'une replique).
MAX_PHRASES = 60
# Phrases du livre envoyees AVANT l'echange, pour comprendre la scene (lecture
# seule : le modele ne doit pas les attribuer).
CONTEXTE_PHRASES = 12

CONSIGNE = """Tu prepares la lecture a voix haute d'un roman francais : chaque personnage aura une voix differente.

Voici UN ECHANGE DE DIALOGUE, recopie tel quel depuis le chapitre, avec les numeros de phrases du livre.

CE QU'EST UN ECHANGE : les phrases qui commencent par un tiret cadratin (« – ») sont des REPLIQUES. La parole passe NORMALEMENT d'un personnage a l'autre : A dit une chose, B repond, A repond... C'est l'alternance. Ce n'est pas une loi absolue : deux repliques de suite peuvent etre du meme personnage s'il enchaine, et c'est le SENS du texte qui le dit. Mais une inversion d'un tour se propage a tout l'echange : verifie donc toujours la COHERENCE d'ensemble de la conversation avant de repondre.

DEUX REGLES QUI COMPTENT PLUS QUE TOUT :
1. Une phrase qui ne commence PAS par un tiret et qui suit une replique est la SUITE de cette replique (le decoupage a coupe une phrase longue en plusieurs morceaux) : elle va au MEME personnage, jamais a un autre. Exception : une INCISE de parole (« dit-il », « repondit Anne », « fit-il en riant ») est de la NARRATION.
2. Une phrase qui ne contient aucun mot prononce par un personnage (un geste, une description, un constat du recit) est de la NARRATION.

PERSONNAGES QUI PARLENT DANS CE CHAPITRE (nom canonique, genre, age) -- utilise EXACTEMENT ce nom ; un autre personnage du livre ne doit PAS etre utilise ici :
{fiche}

{bloc_narration}
ECHANGE A ETUDIER :
{contexte}{phrases}

CONSIGNES :
- Pour chaque phrase, determine qui parle : un personnage de la fiche, ou la narration.
- Si un personnage n'est pas dans la fiche et qu'il parle vraiment dans cet echange, ajoute-le a "nouveaux" avec un nom explicite, son genre et son age.
- Si tu hesites sur une phrase, mets son numero dans "douteux".

Reponds UNIQUEMENT avec un JSON de cette forme exacte, sans texte autour, sans repeter le texte :
{{"nouveaux": [{{"nom": "...", "genre": "H", "age": "adulte"}}],
  "repliques": {{"Nom exact du personnage": [numeros des phrases qu'il prononce]}},
  "douteux": []}}

Toute phrase qui n'apparait dans AUCUNE liste est consideree comme de la NARRATION.
N'utilise QUE les numeros fournis ci-dessus : n'en invente aucun, n'en oublie aucun.
Si un bloc CONTEXTE precede l'echange, ce sont les phrases du livre juste AVANT : elles servent seulement a comprendre la scene. NE RIEN REPONDRE pour elles -- ne mets JAMAIS leurs numeros dans ta reponse."""


def regle_du_livre(book_row):
    """La regle de decoupage d'un livre, depuis les deux drapeaux de `books`."""
    if book_row["decoupe_dialogue"]:
        return (REGLE_DIALOGUE_RECOLLE if book_row["decoupe_recolle"]
                else REGLE_DIALOGUE)
    return (REGLE_ACTUELLE_RECOLLE if book_row["decoupe_recolle"]
            else REGLE_ACTUELLE)


def est_replique(texte):
    return texte.lstrip().startswith(('–', '—', '-', '«'))


def paragraphs(texte, regle):
    """Les phrases regroupees PAR PARAGRAPHE : [[(idx, debut, fin, phrase)]] .

    Pourquoi le paragraphe et non la phrase : dans un dialogue en tiret, une
    replique longue est decoupee en plusieurs phrases, et seule la PREMIERE
    porte le tiret. Le paragraphe est l'unite qui dit « ici, quelqu'un parle ».
    """
    avec = phrases_avec_positions(texte, regle)
    groupes = []
    precedent_fin = None
    for idx, (debut, fin, phrase) in enumerate(avec):
        if precedent_fin is not None and '\n\n' not in texte[precedent_fin:debut]:
            groupes[-1].append((idx, debut, fin, phrase))
        else:
            groupes.append([(idx, debut, fin, phrase)])
        precedent_fin = fin
    return groupes



def echanges_du_chapitre(texte, regle, groupes=None):
    """Les echanges du chapitre : [(debut, fin)] en numeros de phrase."""
    groupes = groupes or paragraphs(texte, regle)
    sortie = []
    debut = None
    creux = 0                    # PHRASES de narration pure depuis la derniere replique
    dernier_fin_replique = None
    for groupe in groupes:
        idx_debut, idx_fin = groupe[0][0], groupe[-1][0]
        if est_replique(groupe[0][3]):
            if debut is None:
                debut = idx_debut
            creux = 0
            dernier_fin_replique = idx_fin
        elif debut is not None:
            creux += len(groupe)
            if creux > MAX_NARRATION:
                sortie.append((debut, dernier_fin_replique))
                debut = None
                creux = 0
    if debut is not None and dernier_fin_replique is not None:
        sortie.append((debut, dernier_fin_replique))
    decoupes = []
    for d, f in sortie:
        decoupes.extend(_couper_long(texte, regle, d, f, groupes))
    return decoupes


def _couper_long(texte, regle, d, f, groupes=None):
    """Un echange trop long est coupe a sa PLUS LONGUE pause de narration."""
    if f - d + 1 <= MAX_PHRASES:
        return [(d, f)]
    groupes = groupes or paragraphs(texte, regle)
    runs = []                      # [debut, fin] de chaque pause, en phrases
    courant = None
    for groupe in groupes:
        g_debut, g_fin = groupe[0][0], groupe[-1][0]
        if g_fin < d or g_debut > f:
            continue
        if est_replique(groupe[0][3]):
            courant = None
            continue
        if courant is None:
            courant = [g_debut, g_fin]
            runs.append(courant)
        else:
            courant[1] = g_fin
    # Une pause qui touche un bord ne coupe rien.
    candidats = [r for r in runs if r[0] > d and r[1] < f]
    if not candidats:
        milieu = (d + f) // 2
        return (_couper_long(texte, regle, d, milieu, groupes)
                + _couper_long(texte, regle, milieu + 1, f, groupes))
    meilleur = max(candidats, key=lambda r: (r[1] - r[0], -r[0]))
    return (_couper_long(texte, regle, d, meilleur[1], groupes)
            + _couper_long(texte, regle, meilleur[1] + 1, f, groupes))


def paragraphes_repliques(texte, regle, d, f, groupes=None):
    """Les paragraphes-REPLIQUES de [d, f] : [(debut, fin)] en phrases."""
    out = []
    for groupe in (groupes or paragraphs(texte, regle)):
        gd, gf = groupe[0][0], groupe[-1][0]
        if gf < d or gd > f:
            continue
        if est_replique(groupe[0][3]):
            out.append((gd, gf))
    return out


def alternance_rompue(texte, regle, locuteurs, d, f, groupes=None):
    """Deux repliques CONSECUTIVES (narration ignoree) du meme personnage,
    et repliques dont les phrases ne portent pas toutes le meme locuteur."""
    parag = paragraphes_repliques(texte, regle, d, f, groupes)
    qui = [locuteurs.get(gd, '??') for gd, _gf in parag]
    ruptures = [parag[k][0] for k in range(1, len(parag))
                if qui[k] == qui[k - 1] and qui[k] != 'narration']
    # INCOHERENCE (15/12/2026) : deux PERSONNAGES differents dans le meme
    # paragraphe-replique. « narration » n'en est pas un : la regle « dialogue »
    # separe l'incise (« demanda-t-elle. ») de sa replique, et ce morceau-la va
    # legitimement au recit -- le compter faisait crier au defaut sur des
    # paragraphes parfaitement sains (277/278 de *Terrienne*, chapitre 2).
    incoherences = []
    for gd, gf in parag:
        noms = {locuteurs.get(i, '??') for i in range(gd, gf + 1)} - {'narration'}
        if len(noms) > 1:
            incoherences.append((gd, gf))
    return len(parag), ruptures, incoherences


def suspects(texte, regle, locuteurs, groupes=None, forts_seulement=False):
    """Les echanges a revoir : [(debut, fin, ruptures, incoherences)].

    `forts_seulement` (ce que le CASTING demande) : ne garder que les
    INCOHERENCES -- deux personnages dans un meme paragraphe-replique. Mesure
    du 15/12/2026 sur *Terrienne* : **4 incoherences contre 128 ruptures**, et
    4 ruptures sur 5 sont un enchainement NORMAL (le meme personnage qui dit
    deux repliques de suite : « – Merci, monsieur. » … « – Vous pouvez laisser
    la radio, dit-elle. »). Les envoyer toutes a l'IA coutait plus cher que le
    casting entier. L'outil d'atelier, lui, montre tout (`forts_seulement`
    faux par defaut).
    """
    groupes = groupes or paragraphs(texte, regle)
    out = []
    for d, f in echanges_du_chapitre(texte, regle, groupes):
        n_repliques, ruptures, incoherences = alternance_rompue(
            texte, regle, locuteurs, d, f, groupes)
        if incoherences or (ruptures and not forts_seulement):
            out.append((d, f, ruptures, incoherences))
    return out



def construire_prompt(fiche, phrases_echange, narration=None, contexte=None):
    """Le prompt d'un echantillon : la conversation, son contexte, la fiche.

    `fiche` : les personnages QUI PARLENT DANS CE CHAPITRE (nom, genre, age) --
    jamais la fiche entiere du livre (mesure du 15/12/2026 : avec les 70 noms de
    *Terrienne*, le modele a donne « Conducteur », un personnage d'un autre
    passage, a Etienne Virgil).
    """
    bloc_narration = ''
    if narration:
        from modules.pov import est_externe
        if est_externe(narration):
            qui = ("le narrateur n'est pas un personnage (narrateur externe) :"
                   " le recit est ecrit a la troisieme personne")
        else:
            qui = ("le narrateur est le personnage \u00ab %s \u00bb (le recit est"
                   " raconte de son point de vue)" % narration)
        bloc_narration = ('NARRATION DE CE CHAPITRE (information donnee par'
                          " l'analyse du livre) :\n%s\n\n" % qui)
    bloc_contexte = ''
    if contexte:
        bloc_contexte = (
            "CONTEXTE (phrases du livre juste AVANT l'echange -- pour comprendre"
            " la scene seulement, NE RIEN REPONDRE pour elles) :\n"
            + '\n'.join('[%d] %s' % (numero, texte)
                        for numero, texte in contexte) + '\n\n')
    return CONSIGNE.format(
        fiche=json.dumps(fiche, ensure_ascii=False),
        bloc_narration=bloc_narration,
        contexte=bloc_contexte,
        phrases='\n'.join('[%d] %s' % (numero, texte)
                          for numero, texte in phrases_echange))


def defauts(texte, regle, locuteurs, d, f, groupes=None):
    """Nombre de defauts mesurables d'un echange : ruptures + incoherences."""
    _n, ruptures, incoherences = alternance_rompue(texte, regle, locuteurs,
                                                   d, f, groupes)
    return len(ruptures) + len(incoherences)


async def analyser_chapitre(texte, regle, locuteurs, fiche, provider="gemini",
                            narration=None, plafond=None, forts_seulement=False):
    """Relit les echanges SUSPECTS d'un chapitre.

    Rend une liste de dicts, UN PAR ECHANGE :
        {'debut', 'fin', 'propose': {numero: locuteur}, 'defauts_avant': n}

    `locuteurs` : {numero de phrase: nom} tel qu'en base (l'attribution du
    chapitre). `fiche` : les personnages du chapitre. `plafond` (facultatif) :
    nombre maximal d'appels -- un garde-fou pour ne jamais payer une fortune.
    `forts_seulement` : voir `suspects` (le casting dit oui).

    L'appel passe par `voice_casting._call_llm` (le meme moteur que la Passe 1)
    et la reponse par `voice_casting._normaliser_reponse` : aucun format JSON
    n'est reimplemente ici.
    """
    from modules import voice_casting
    liste = phrases(texte, regle)
    groupes = paragraphs(texte, regle)
    sortie = []
    appels = 0
    for d, f, ruptures, incoherences in suspects(texte, regle, locuteurs,
                                                 groupes, forts_seulement):
        if plafond is not None and appels >= plafond:
            break
        phrases_echange = [(i, liste[i]) for i in range(d, f + 1)]
        contexte = [(i, liste[i])
                    for i in range(max(0, d - CONTEXTE_PHRASES), d)]
        prompt = construire_prompt(fiche, phrases_echange, narration, contexte)
        reponse = await voice_casting._call_llm(prompt, provider)
        normal = voice_casting._normaliser_reponse(
            reponse, fiche, {n for n, _t in phrases_echange})
        appels += 1
        sortie.append({
            'debut': d, 'fin': f,
            'propose': {p['id']: p['locuteur']
                        for p in normal.get('phrases', [])},
            'defauts_avant': len(ruptures) + len(incoherences),
        })
    return sortie, appels
