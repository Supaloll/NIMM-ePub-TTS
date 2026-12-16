# -*- coding: utf-8 -*-
"""PASSE ECHANGES -- etape 2 : relire un dialogue comme une CONVERSATION (PAYANT).

Demande de Laurent, 15/12/2026. Le constat : dans *Terrienne* (livre 44),
phrases 308 a 317 du chapitre 2, le modele s'est decale d'un tour (« – On ne
devrait se dire que des choses personnelles... » donnee a Etienne Virgil au
lieu d'Anne Collodi), puis a continue a alterner A PARTIR DU MAUVAIS PIED
pendant cinq repliques. A l'ecoute, la conversation n'a plus ni queue ni tete.

Pourquoi cette passe est differente de la Passe 1. La Passe 1 envoie des LOTS
de 150 phrases numerotees et demande un locuteur par phrase : un formulaire.
Ici, on envoie UN ECHANGE (une conversation entiere, decoupee par
`_passe_echanges_decouper.py`) et on demande qui parle a chaque tour. Le
modele voit l'echange d'un bloc, du debut a la fin.

CE QU'IL FAIT / NE FAIT PAS :
  - par defaut il ne relit QUE les echanges SUSPECTS : ceux ou deux repliques
    consecutives portent le meme locuteur, ou dont le paragraphe melange deux
    locuteurs (le cas 317/318 de *Terrienne*) -- `--tous` relit tout ;
  - il interroge Gemini (un appel par echange) et ecrit les reponses dans
    `test_voix/passe_echanges_<Titre>_<AAAAMMJJ>.json` ;
  - il N'ECRIT RIEN DANS LA BASE (rien n'est applique sans une etape 3) ;
  - a la fin, il affiche le comparatif avant/apres echange par echange.

GARDE-FOU : sans `--je-paie` il ne part pas. `--verifier` (gratuit) montre les
echanges retenus, la taille des prompts et le cout estime.

Usage :
    python test_voix/_PAYANT_passe_echanges.py --verifier
    python test_voix/_PAYANT_passe_echanges.py --chapitre 1 --verifier
    python test_voix/_PAYANT_passe_echanges.py --je-paie
"""

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import httpx                                                    # noqa: E402

from core.epub_parser import get_chapters                        # noqa: E402
from modules.config import get_gemini_api_key                    # noqa: E402
from modules import decoupage                                    # noqa: E402
from modules.voice_casting import (GEMINI_MODEL, GEMINI_URL,     # noqa: E402
                                   PROVIDER_PRICES_USD,
                                   _normaliser_reponse)
import _passe_echanges_decouper as ech                         # noqa: E402

BASE = RACINE / 'data' / 'nimm_epub.db'
BIBLIOTHEQUE = RACINE / 'data' / 'library'
DOSSIER = Path(__file__).resolve().parent
LARGEUR = 78
LIVRE_DEFAUT = 44


def _arguments():
    options = {'je_paie': '--je-paie' in sys.argv,
               'verifier': '--verifier' in sys.argv,
               'tous': '--tous' in sys.argv,
               'montrer': '--montrer' in sys.argv,
               'livre': LIVRE_DEFAUT,
               'chapitre': None}
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--livre':
            options['livre'] = int(suivant)
        elif argument == '--chapitre':
            options['chapitre'] = int(suivant)
        elif argument == '--montrer' and suivant.isdigit():
            options['montrer'] = int(suivant)
    return options


def _connecter():
    conn = sqlite3.connect('file:%s?mode=ro' % BASE.as_posix(), uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _fiche(conn, book_id):
    """La fiche des personnages du livre, au format du casting."""
    return [{'nom': r['character_name'], 'genre': r['genre'], 'age': r['age']}
            for r in conn.execute(
                'SELECT character_name, genre, age FROM cast_fiche '
                'WHERE book_id = ? ORDER BY character_name', (book_id,))]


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


def _prompt(fiche, phrases_echange, narration=None, contexte=None):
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
                          ' l\'analyse du livre) :\n%s\n\n' % qui)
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


def _appeler(prompt):
    """Un appel Gemini, comme `_PAYANT_passe1bis_gemini.py`."""
    cle = get_gemini_api_key()
    if not cle:
        raise RuntimeError('aucune cle Gemini (data/config.json)')
    corps = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {'responseMimeType': 'application/json',
                             'thinkingConfig': {'thinkingLevel': 'LOW'}},
    }
    entetes = {'x-goog-api-key': cle, 'Content-Type': 'application/json'}
    with httpx.Client(timeout=120.0) as client:
        reponse = client.post(GEMINI_URL, headers=entetes, json=corps)
        if reponse.status_code == 400 and 'thinkingConfig' in corps['generationConfig']:
            corps['generationConfig'].pop('thinkingConfig', None)
            reponse = client.post(GEMINI_URL, headers=entetes, json=corps)
    if reponse.status_code != 200:
        raise RuntimeError('Gemini a repondu %d : %s'
                           % (reponse.status_code, reponse.text[:300]))
    return reponse.json()


def _cout(prompts):
    """Estimation TRES prudente du cout, en dollars (entree + sortie)."""
    prix = PROVIDER_PRICES_USD['gemini']
    entrees = sum(len(p) / 3.8 for p in prompts)
    sorties = sum(30 for _ in prompts)
    return (entrees * prix['in'] + sorties * prix['out']) / 1000000.0


def _narration_du_chapitre(conn, book_id, chapitre):
    """La fiche de narration du chapitre, si elle existe (table `pov_narrateurs`)."""
    try:
        ligne = conn.execute(
            'SELECT narrateur FROM pov_narrateurs WHERE book_id = ? '
            'AND chapter_index = ?', (book_id, chapitre)).fetchone()
    except sqlite3.Error:
        return None
    if not ligne:
        return None
    return ligne['narrateur']


def _regle_du_livre(ligne):
    """La regle de decoupage du livre -- la MEME que le serveur et la page."""
    if ligne['decoupe_dialogue']:
        return (decoupage.REGLE_DIALOGUE_RECOLLE if ligne['decoupe_recolle']
                else decoupage.REGLE_DIALOGUE)
    return (decoupage.REGLE_ACTUELLE_RECOLLE if ligne['decoupe_recolle']
            else decoupage.REGLE_ACTUELLE)


def _retenus(options, conn, ligne, fiche, regle):
    """Les echanges a envoyer : [(chapitre, debut, fin, phrases, prompt, locuteurs)]."""
    a_faire = []
    for ch in get_chapters(str(BIBLIOTHEQUE / ligne['filename'])):
        if options['chapitre'] is not None and ch['index'] != options['chapitre']:
            continue
        liste = decoupage.phrases(ch['text'], regle)
        locuteurs = dict(conn.execute(
            'SELECT sentence_idx, speaker FROM speaker_attribution '
            'WHERE book_id = ? AND chapter_index = ?',
            (options['livre'], ch['index'])).fetchall())
        # Les personnages du CHAPITRE seulement : le 15/12/2026, avec la fiche
        # entiere du livre (70 noms), le modele a donne « Conducteur » -- un
        # personnage d'un AUTRE passage -- a Etienne Virgil, parce qu'il ne
        # voyait pas qui conduisait. Ce chapitre-ci n'en compte que trois.
        noms_du_chapitre = {s for s in locuteurs.values() if s != 'narration'}
        fiche_chapitre = [p for p in fiche if p['nom'] in noms_du_chapitre]
        groupes = ech.paragraphs(ch['text'], regle)
        narration = _narration_du_chapitre(conn, options['livre'], ch['index'])
        for debut, fin in ech.echanges_du_chapitre(ch['text'], regle, groupes):
            n_repliques, ruptures, incoherences = ech.alternance_rompue(
                ch['text'], regle, locuteurs, debut, fin, groupes)
            if not options['tous'] and not ruptures and not incoherences:
                continue
            phrases_echange = [(i, liste[i]) for i in range(debut, fin + 1)]
            # Le CONTEXTE : les quelques phrases du livre juste avant l'echange.
            # Mesure du 15/12/2026 : sans elles, le modele ne voit pas que la
            # scene est dans une voiture et a donne « Conducteur » a Etienne
            # Virgil (phrases 203-216 du chapitre 2 de *Terrienne*).
            contexte = [(i, liste[i]) for i in range(max(0, debut - 12), debut)]
            prompt = _prompt(fiche_chapitre, phrases_echange, narration, contexte)
            a_faire.append((ch['index'], debut, fin, phrases_echange, prompt,
                            locuteurs))
    return a_faire


def main():
    options = _arguments()
    conn = _connecter()
    ligne = conn.execute(
        'SELECT title, filename, decoupe_dialogue, decoupe_recolle '
        'FROM books WHERE id = ?', (options['livre'],)).fetchone()
    if not ligne:
        raise SystemExit('livre %d introuvable' % options['livre'])
    titre = ligne['title']
    regle = _regle_du_livre(ligne)
    fiche = _fiche(conn, options['livre'])

    print('=' * LARGEUR)
    print(' PASSE ECHANGES -- relire les dialogues comme des conversations')
    print('=' * LARGEUR)
    print('  livre    : %s (id %d)' % (titre, options['livre']))
    print('  regle    : %s' % regle)
    print('  fiche    : %d personnages' % len(fiche))
    print('  modele   : %s' % GEMINI_MODEL)

    a_faire = _retenus(options, conn, ligne, fiche, regle)
    prompts = [x[4] for x in a_faire]
    cout = _cout(prompts)
    print('  echanges : %d %s' % (
        len(a_faire), '(TOUS)' if options['tous'] else '(suspects seulement)'))
    print('  phrases  : %d' % sum(len(x[3]) for x in a_faire))
    print('  cout estime : %.5f $ (environ %.1f centimes)' % (cout, cout * 100))
    print('')
    for chapitre, debut, fin, phrases_echange, _p, _l in a_faire[:12]:
        print('   ch%-3d %4d-%4d  %2d phrases' % (chapitre, debut, fin,
                                                 len(phrases_echange)))
    if len(a_faire) > 12:
        print('   ... et %d autre(s)' % (len(a_faire) - 12))
    print('')

    if options['montrer'] and a_faire:
        choisi = a_faire[0]
        if isinstance(options['montrer'], int):
            for x in a_faire:
                if x[1] <= options['montrer'] <= x[2]:
                    choisi = x
        print('-' * LARGEUR)
        print('PROMPT DE L ECHANGE %d-%d (ce que le modele recoit vraiment) :'
              % (choisi[1], choisi[2]))
        print('-' * LARGEUR)
        print(choisi[4])
        print('-' * LARGEUR)
        print('')

    if not options['je_paie']:
        print('  RIEN N A ETE ENVOYE. Pour lancer (payant) :')
        print('     python test_voix/_PAYANT_passe_echanges.py --je-paie')
        print('  (ou --chapitre 1 --je-paie pour n essayer qu un chapitre)')
        print('=' * LARGEUR)
        conn.close()
        return 0

    if not get_gemini_api_key():
        print('  ECHELLE : aucune cle Gemini dans data/config.json.')
        conn.close()
        return 2

    prix = PROVIDER_PRICES_USD['gemini']
    cout_reel = 0.0
    resultats = []
    changes = 0
    for numero, (chapitre, debut, fin, phrases_echange, prompt, locuteurs) in \
            enumerate(a_faire, 1):
        print('  appel %d/%d -- ch %d phrases %d-%d ...'
              % (numero, len(a_faire), chapitre, debut, fin), end=' ')
        try:
            reponse = _appeler(prompt)
            texte = reponse['candidates'][0]['content']['parts'][0]['text']
            brut = json.loads(texte)
            normal = _normaliser_reponse(
                brut, fiche, {n for n, _t in phrases_echange})
        except Exception as erreur:
            print('ECHEC : %s' % str(erreur)[:120])
            continue
        usage = reponse.get('usageMetadata') or {}
        cout_reel += ((usage.get('promptTokenCount') or 0) * prix['in']
                      + (usage.get('candidatesTokenCount') or 0) * prix['out']
                      ) / 1000000.0
        apres = {p['id']: p['locuteur'] for p in normal['phrases']}
        ecarts = [(n, locuteurs.get(n, '??'), apres.get(n, '??'))
                  for n, _t in phrases_echange
                  if locuteurs.get(n, '??') != apres.get(n, '??')]
        changes += len(ecarts)
        print('%d changement(s)' % len(ecarts))
        for n, avant, maintenant in ecarts:
            print('      %5d : %-22s -> %-22s' % (n, avant, maintenant))
        resultats.append({
            'chapitre': chapitre, 'debut': debut, 'fin': fin,
            'reponse': {str(n): apres.get(n, '??') for n, _t in phrases_echange},
            'douteux': brut.get('douteux') or [],
            'changements': [{'id': n, 'avant': a, 'apres': b}
                            for n, a, b in ecarts],
        })

    print('')
    print('  cout reel : %.5f $ (environ %.1f centimes)'
          % (cout_reel, cout_reel * 100))
    print('  phrases changees : %d' % changes)
    nom = titre.replace(' ', '_').replace('/', '-')[:30]
    fichier = DOSSIER / ('passe_echanges_%s_%s.json'
                         % (nom, datetime.now().strftime('%Y%m%d_%H%M')))
    fichier.write_text(json.dumps(
        {'livre': options['livre'], 'titre': titre,
         'date': datetime.now().isoformat(), 'resultats': resultats},
        ensure_ascii=False, indent=1), encoding='utf-8')
    print('  resultat : %s' % fichier.name)
    print('  RIEN N A ETE ECRIT DANS LA BASE.')
    print('=' * LARGEUR)
    conn.close()
    return 0


if __name__ == '__main__':
    main()

