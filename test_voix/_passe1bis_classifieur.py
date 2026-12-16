# -*- coding: utf-8 -*-
"""PASSE 1 BIS -- etape 3 : le CLASSIFIEUR local (GRATUIT, sur la machine).

Le type d'IA dont Laurent parlait (08/12/2026) : un modele qui ne REDIGE rien, il
donne son avis sur des options. Ici, on lui presente deux affirmations et on
garde celle qu'il juge la plus probable :

    « Le passage a juger est prononce par {personnage}. »
    « Le passage a juger est raconte par le narrateur. »

C'est un modele NLI (inference de langage) : il ne genere pas de texte, donc il
n'invente pas de nom et il est tres rapide -- et il rend une PROBABILITE, ce qui
permet de savoir quand il hesite.

Ce script remplit le champ `classifieur` du fichier prepare par
`_passe1bis_candidates.py`, puis COMPARE avec la reference Gemini.

Aucune ecriture dans la base, aucun appel payant. Seul cout : le telechargement
du modele, une fois (~560 Mo), dans le cache Hugging Face.

Usage :
    python test_voix/_passe1bis_classifieur.py --verifier   (gratuit, dit si tout est pret)
    python test_voix/_passe1bis_classifieur.py --formules   (3 facons de poser la question, sur 6 cas connus)
    python test_voix/_passe1bis_classifieur.py              (inference + comparaison)
"""

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

DOSSIER = RACINE / 'test_voix'
LARGEUR = 78
FICHIER = sorted(DOSSIER.glob('passe1bis_*.json'))[-1]

# 1er choix : multilingue (entraine sur XNLI, 15 langues dont le francais).
# 2e choix, si le premier ne se charge pas sans `sentencepiece` : anglais.
MODELES = ('MoritzLaurer/mDeBERTa-v3-base-mnli-xnli',
           'typeform/distilbert-base-uncased-mnli')


def _arguments():
    modele = MODELES[0]
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--modele':
            modele = suivant
    return {'verifier': '--verifier' in sys.argv, 'modele': modele}


def _hypotheses(c):
    """Les deux affirmations soumises au modele, et le passage a juger."""
    passage = ('Phrase du roman : \u00ab %s \u00bb. '
               'Passage a juger : \u00ab %s \u00bb.' % (c['phrase'], c['queue']))
    return passage, [
        ('prononcee', 'Le passage a juger est prononce par %s.' % c['locuteur']),
        ('recit', 'Le passage a juger est raconte par le narrateur.'),
    ]


def _charger(modele):
    """(tokenizer, modele, etiquettes) -- leve une erreur si indisponible."""
    from transformers import (AutoTokenizer,
                              AutoModelForSequenceClassification)
    # `use_fast=True` : le tokenizer moderne n'a pas besoin de `sentencepiece`.
    tokenizer = AutoTokenizer.from_pretrained(modele, use_fast=True)
    modele_charge = AutoModelForSequenceClassification.from_pretrained(modele)
    modele_charge.eval()
    etiquettes = {i: str(libelle).lower()
                  for i, libelle in (modele_charge.config.id2label or {}).items()}
    return tokenizer, modele_charge, etiquettes


def _probabilites(tokenizer, modele, etiquettes, passage, hypotheses):
    """{cle: probabilite d'IMPLICATION} pour chaque affirmation."""
    import torch
    resultat = {}
    for cle, affirmation in hypotheses:
        entree = tokenizer(passage, affirmation, return_tensors='pt',
                           truncation=True, max_length=512)
        with torch.no_grad():
            logits = modele(**entree).logits[0]
        probabilites = torch.softmax(logits, dim=-1).tolist()
        indice = [i for i, nom in etiquettes.items()
                  if 'entail' in nom or nom == 'label_0']
        resultat[cle] = probabilites[indice[0]] if indice else max(probabilites)
    return resultat


def main():
    options = _arguments()
    donnees = json.loads(FICHIER.read_text(encoding='utf-8'))
    candidates = donnees['candidates']

    print('=' * LARGEUR)
    print(' PASSE 1 BIS -- CLASSIFIEUR local (gratuit)')
    print('=' * LARGEUR)
    print('  fichier : %s' % FICHIER.name)
    print('  phrases : %d' % len(candidates))
    print('  modele  : %s' % options['modele'])
    print('  aucune ecriture en base, aucun appel payant')
    print('')
    try:
        tokenizer, modele, etiquettes = _charger(options['modele'])
    except Exception as erreur:
        print('  ECHEC du chargement : %s' % str(erreur)[:300])
        print('')
        print('  (le modele se telecharge au premier usage, ~560 Mo ;')
        print('   si le message parle de sentencepiece, essayer :')
        print('     --modele %s)' % MODELES[1])
        print('=' * LARGEUR)
        return 2
    print('  charge. etiquettes : %s' % etiquettes)
    print('')

    if '--formules' in sys.argv:
        _essai_formules(tokenizer, modele, etiquettes)
        return 0

    if options['verifier']:
        passage, hypotheses = _hypotheses(candidates[0])
        essai = _probabilites(tokenizer, modele, etiquettes, passage, hypotheses)
        print('  essai sur la 1re phrase : %s' % essai)
        print('  TOUT EST PRET (relancer sans --verifier pour tout traiter).')
        print('=' * LARGEUR)
        return 0

    for c in candidates:
        passage, hypotheses = _hypotheses(c)
        essai = _probabilites(tokenizer, modele, etiquettes, passage, hypotheses)
        gagnant = max(essai, key=essai.get)
        c['classifieur'] = gagnant
        c['classifieur_detail'] = {cle: round(v, 4) for cle, v in essai.items()}

    FICHIER.write_text(json.dumps(donnees, ensure_ascii=False, indent=1),
                       encoding='utf-8')
    _rapport(candidates)
    return 0


# Six cas dont on CONNAIT la reponse : deux sont les exemples de Laurent
# (08/12/2026), les autres sont evidents a l'oreille. Ils servent a savoir si une
# formulation du classifieur tient la route AVANT de juger la technologie.
CAS_CONNUS = (
    ('\u2013 Aa arhh\u2026, fit Virgil, bouche ouverte.', 'bouche ouverte.',
     'recit'),
    ('\u2013 Non, dit-il, pas \u00e7a.', 'pas \u00e7a.', 'prononcee'),
    ('\u2013 Oui, oui, balbutia-il, bien s\u00fbr\u2026', 'bien s\u00fbr\u2026',
     'prononcee'),
    ("\u2013 Prenez garde \u00e0 vous, dit-elle encore, et elle s'en va.",
     "et elle s'en va.", 'recit'),
    ("\u2013 C'est pour \u00e7a que je le fais, a-t-elle seulement dit, et elle "
     "s'en est all\u00e9e.", "et elle s'en est all\u00e9e.", 'recit'),
    ('\u2013 Bien s\u00fbr, mademoiselle, r\u00e9pond-elle sur un ton '
     'professionnel, mais le l\u00e9ger tremblement de ses l\u00e8vres ne '
     "m'\u00e9chappe pas.", 'mais le l\u00e9ger tremblement de ses l\u00e8vres '
     "ne m'\u00e9chappe pas.", 'recit'),
)

# Trois facons de poser la question. La 1re est celle utilisee par defaut
# ci-dessus ; les deux autres existent parce qu'un modele NLI a besoin d'une
# affirmation VERIFIABLE dans le texte qu'on lui donne.
FORMULES = (
    ('nom (par defaut)',
     'Le passage a juger est prononce par le personnage.',
     'Le passage a juger est raconte par le narrateur.'),
    ('sans nom',
     'Le passage fait partie de ce que dit le personnage a voix haute.',
     'Le passage decrit la scene et n est pas prononce.'),
    ('citation',
     'Le personnage prononce ces mots : \u00ab le passage a juger \u00bb.',
     'Le narrateur raconte ceci : \u00ab le passage a juger \u00bb.'),
)


def _essai_formules(tokenizer, modele, etiquettes):
    """Quelle formulation du classifieur tient la route ? Mesure sur 6 cas."""
    print('ESSai DES FORMULATIONS (6 cas dont on connait la reponse)')
    for nom, affirmative, negative in FORMULES:
        justes = 0
        details = []
        for phrase, queue, attendu in CAS_CONNUS:
            passage = ('Phrase du roman : \u00ab %s \u00bb. '
                       'Passage a juger : \u00ab %s \u00bb.' % (phrase, queue))
            essai = _probabilites(tokenizer, modele, etiquettes, passage,
                                  [('prononcee', affirmative),
                                   ('recit', negative)])
            gagnant = max(essai, key=essai.get)
            if gagnant == attendu:
                justes += 1
            details.append('%s/%s (%.2f-%.2f)'
                           % (gagnant[:4], attendu[:4], essai['prononcee'],
                              essai['recit']))
        print('  %-18s : %d/6   %s' % (nom, justes, ' '.join(details)))
    print('')


def _rapport(candidates):
    """Le tableau final : ce que dit Gemini, ce que dit le classifieur."""
    print('-' * LARGEUR)
    print('  %-4s %-6s %-20s %-38s %-11s %s'
          % ('ch.', 'idx', 'personnage', 'queue', 'Gemini', 'classifieur'))
    print('-' * LARGEUR)
    accords = 0
    desaccords = []
    sans_gemini = 0
    for c in candidates:
        gemini = c.get('gemini') or '?'
        local = c.get('classifieur') or '?'
        if gemini in (None, '?', 'illisible'):
            sans_gemini += 1
        elif gemini == local:
            accords += 1
        else:
            desaccords.append(c)
        print('  %-4d %-6d %-20s %-38s %-11s %s'
              % (c['chapter'], c['idx'], c['locuteur'][:20], c['queue'][:38],
                 gemini, local))
    print('-' * LARGEUR)
    traites = len(candidates) - sans_gemini
    print('  phrases : %d   gemini lisible : %d' % (len(candidates), traites))
    if traites:
        print('  ACCORD : %d sur %d (%.0f %%)'
              % (accords, traites, 100.0 * accords / traites))
    print('  DESACCORDS : %d' % len(desaccords))
    print('')
    if desaccords:
        print('  A ECOUTER (les deux moteurs ne disent pas la meme chose) :')
        for c in desaccords:
            detail = c.get('classifieur_detail') or {}
            print('')
            print('    livre %d ch.%d [%d]  %s'
                  % (c['book_id'], c['chapter'], c['idx'], c['locuteur']))
            print('      phrase  : %s' % c['phrase'][:100])
            print('      queue   : %s' % c['queue'][:100])
            print('      gemini  : %s     classifieur : %s  (%s)'
                  % (c['gemini'], c['classifieur'], detail))
    compte = {}
    for c in candidates:
        cle = (c.get('gemini') or '?', c.get('classifieur') or '?')
        compte[cle] = compte.get(cle, 0) + 1
    print('')
    print('  tableau de correspondance :')
    for (gemini, local), nombre in sorted(compte.items(),
                                          key=lambda x: -x[1]):
        print('     gemini=%-10s classifieur=%-10s %d' % (gemini, local, nombre))
    print('')
    print('=' * LARGEUR)
    print(' CE QUE CES CHIFFRES NE DISENT PAS : sans verite terrain, l accord')
    print('  n est PAS une preuve. C est TON OREILLE qui tranche les desaccords')
    print('  (livre + chapitre + numero, dans le texte affiche).')
    print('=' * LARGEUR)


if __name__ == '__main__':
    sys.exit(main())
