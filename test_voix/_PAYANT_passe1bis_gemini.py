# -*- coding: utf-8 -*-
"""PASSE 1 BIS -- etape 2 : la REFERENCE Gemini (PAYANT, quelques centimes).

Pourquoi le payant ici. On veut savoir si un classifieur local (gratuit) tranche
aussi bien qu'un grand modele. Il faut donc une REFERENCE : on la demande a
Gemini, sur les MEMES phrases, avec un prompt qui pose UNE question binaire.

La question posee (et c'est tout l'interet de cette passe, voir BACKLOG) :
« cette QUEUE, apres l'incise retiree, est-elle PRONONCEE par le personnage, ou
est-elle du RECIT ? » -- nos deux exemples reels servent de reference au modele :

    « - Non, dit-il, pas ca. »                    -> « pas ca » : PRONONCEE
    « - Aa arhh..., fit Virgil, bouche ouverte. » -> « bouche ouverte » : RECIT

Ce script n'ecrit RIEN dans la base : il remplit le champ `gemini` du fichier de
phrases prepare par `_passe1bis_candidates.py`.

GARDE-FOU : sans `--je-paie`, il ne part pas. `--verifier` (gratuit) montre le
nombre de phrases et le cout estime.

Usage :
    python test_voix/_PAYANT_passe1bis_gemini.py --verifier
    python test_voix/_PAYANT_passe1bis_gemini.py --je-paie
"""

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

import httpx                                                    # noqa: E402

from modules.config import get_gemini_api_key                    # noqa: E402
from modules.voice_casting import (GEMINI_MODEL, GEMINI_URL,     # noqa: E402
                                   PROVIDER_PRICES_USD)

DOSSIER = RACINE / 'test_voix'
LARGEUR = 78

# Notre fichier de phrases (le plus recent).
FICHIER = sorted(DOSSIER.glob('passe1bis_*.json'))[-1]

CONSIGNE = """Tu prepares la lecture a voix haute d'un roman francais, avec une voix
differente par personnage.

Dans chaque phrase ci-dessous, une phrase est attribuee a UN personnage. Une
INCISE de parole (« , dit-il, », « , fit Virgil, ») a deja ete retiree. Il reste
parfois une QUEUE apres cette incise.

Ta tache : pour chaque QUEUE, dire si elle est PRONONCEE par le personnage (elle
appartient a sa replique) ou si elle fait partie du RECIT (elle raconte la scene,
decrit un geste, une attitude).

Deux exemples reels :
1) Phrase : « \u2013 Non, dit-il, pas \u00e7a. » -- incise retiree « , dit-il, » --
   QUEUE : « pas \u00e7a. » -> PRONONCEE (le personnage dit : « Non, pas \u00e7a. »)
2) Phrase : « \u2013 Aa arhh\u2026, fit Virgil, bouche ouverte. » -- incise retiree
   « , fit Virgil, » -- QUEUE : « bouche ouverte. » -> RECIT (le personnage dit
   « Aa arhh\u2026 » ; « bouche ouverte » le decrit, il ne le prononce pas).

Reponds UNIQUEMENT par un JSON de cette forme, sans texte autour :
{"decisions": [{"id": 1, "queue": "prononcee"|"recit"|"incertain"}]}
"""


def _arguments():
    return {'je_paie': '--je-paie' in sys.argv,
            'verifier': '--verifier' in sys.argv}


def _prompt(groupe):
    lignes = []
    for numero, c in enumerate(groupe, 1):
        lignes.append(
            '[%d] Personnage qui parle dans la phrase : %s\n'
            "    Phrase : \u00ab %s \u00bb\n"
            "    Incise retiree : \u00ab %s \u00bb\n"
            "    QUEUE : \u00ab %s \u00bb\n"
            "    Phrase d'avant : %s\n"
            "    Phrase d'apres : %s"
            % (numero, c['locuteur'], c['phrase'], c['incise'], c['queue'],
               c['avant'][:200] or '(debut de chapitre)',
               c['apres'][:200] or '(fin de chapitre)'))
    return (CONSIGNE + '\n\nCAS A EXAMINER (%d) :\n\n' % len(groupe)
            + '\n\n'.join(lignes))


def _appeler(prompt):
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


def _groupes(candidates):
    """Les candidates par chapitre : un appel par chapitre (l'ordre compte)."""
    par_chapitre = {}
    for c in candidates:
        par_chapitre.setdefault(c['chapter'], []).append(c)
    return [par_chapitre[ch] for ch in sorted(par_chapitre)]


def _cout(prompts):
    """Estimation TRES prudente du cout, en dollars (entree + sortie)."""
    prix = PROVIDER_PRICES_USD['gemini']
    entrees = sum(len(p) / 3.8 for p in prompts)
    sorties = sum(20 for _ in prompts)
    return (entrees * prix['in'] + sorties * prix['out']) / 1000000.0


def main():
    options = _arguments()
    donnees = json.loads(FICHIER.read_text(encoding='utf-8'))
    candidates = donnees['candidates']
    groupes = _groupes(candidates)
    prompts = [_prompt(g) for g in groupes]

    print('=' * LARGEUR)
    print(' PASSE 1 BIS -- REFERENCE Gemini')
    print('=' * LARGEUR)
    print('  fichier  : %s' % FICHIER.name)
    print('  livre    : %s (id %d)' % (donnees['titre'], donnees['livre']))
    print('  phrases  : %d, en %d appel(s) (un par chapitre)'
          % (len(candidates), len(groupes)))
    print('  modele   : %s' % GEMINI_MODEL)
    print('  cout estime : %.5f $ (environ %.1f centimes)'
          % (_cout(prompts), _cout(prompts) * 100))
    print('')

    if not options['je_paie']:
        print('  RIEN N A ETE ENVOYE. Pour lancer (payant) :')
        print('     python test_voix/_PAYANT_passe1bis_gemini.py --je-paie')
        print('=' * LARGEUR)
        return 0

    cle = get_gemini_api_key()
    if not cle:
        print('  ECHELLE : aucune cle Gemini dans data/config.json.')
        return 2

    prix = PROVIDER_PRICES_USD['gemini']
    cout_reel = 0.0
    for numero, (groupe, prompt) in enumerate(zip(groupes, prompts), 1):
        chapitre = groupe[0]['chapter']
        print('  appel %d/%d -- chapitre %d (%d phrase(s))...'
              % (numero, len(groupes), chapitre, len(groupe)), end=' ')
        try:
            reponse = _appeler(prompt)
            texte = reponse['candidates'][0]['content']['parts'][0]['text']
            decisions = json.loads(texte).get('decisions') or []
        except Exception as erreur:
            print('ECHEC : %s' % str(erreur)[:120])
            continue
        usage = reponse.get('usageMetadata') or {}
        cout_reel += ((usage.get('promptTokenCount') or 0) * prix['in']
                      + (usage.get('candidatesTokenCount') or 0) * prix['out']
                      ) / 1000000.0
        par_id = {}
        for d in decisions:
            try:
                par_id[int(d.get('id'))] = str(d.get('queue') or '').strip()
            except (TypeError, ValueError):
                continue
        for position, c in enumerate(groupe, 1):
            valeur = par_id.get(position)
            if valeur in ('prononcee', 'recit', 'incertain'):
                c['gemini'] = valeur
            else:
                c['gemini'] = 'illisible'
        print('OK (%d decisions)' % len(decisions))

    FICHIER.write_text(json.dumps(donnees, ensure_ascii=False, indent=1),
                       encoding='utf-8')

    print('')
    print('-' * LARGEUR)
    print('  %-4s %-6s %-22s %-46s %s'
          % ('ch.', 'idx', 'personnage', 'queue', 'Gemini'))
    print('-' * LARGEUR)
    for c in candidates:
        print('  %-4d %-6d %-22s %-46s %s'
              % (c['chapter'], c['idx'], c['locuteur'][:22], c['queue'][:46],
                 c['gemini'] or '?'))
    print('-' * LARGEUR)
    compte = {}
    for c in candidates:
        compte[c['gemini'] or '?'] = compte.get(c['gemini'] or '?', 0) + 1
    print('  repartition : %s' % ', '.join('%s=%d' % (k, v)
                                           for k, v in sorted(compte.items())))
    print('  cout reel : %.5f $' % cout_reel)
    print('')
    print(' ETAPE SUIVANTE : le classifieur local, sur les MEMES phrases')
    print('   python test_voix/_passe1bis_classifieur.py --verifier')
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
