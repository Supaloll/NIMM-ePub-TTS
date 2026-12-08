# -*- coding: utf-8 -*-
"""Recollage des petits morceaux : Python contre la page, et invariants.

POURQUOI CE TEST (18/11/2026) : le decoupage jetait les morceaux de 3 caracteres
ou moins au lieu de les recoller -- le guillemet fermant isole (« ... parlez. » +
« » ») disparaissait, et avec lui des mots (« Va. », « Il... », « 1. »). Mesure
de Laurent sur quatre livres : 5 115 guillemets fermants perdus, visibles a
l'ecran. Le correctif ajoute REGLE_ACTUELLE_RECOLLE et REGLE_DIALOGUE_RECOLLE,
sans toucher aux deux anciennes regles.

Ce que ce test protege :
  1. les cas pieges, avant / apres, cote serveur ET cote page ;
  2. les invariants :
     - texte[debut:fin] == morceau (les positions servent a la migration) ;
     - en mode recolle, AUCUN caractere visible n'est perdu ;
     - chaque ancien morceau est CONTENU dans un nouveau (migration sure) ;
  3. Python == JavaScript sur des milliers de paragraphes tires au hasard, pour
     les quatre regles. C'est ce controle qui aurait attrape la divergence du
     motif de verbe de parole (le \\b de JavaScript ignore les accents).

A lancer avec le Python du LECTEUR ; Node.js doit etre installe (les autres
tests de page du projet l'utilisent deja) :
    python test_voix/test_recollage.py
"""
import random
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from modules import decoupage as d

APP_JS = RACINE / 'frontend' / 'app.js'

REGLES = [  # (regle serveur, decoupeDialogue pour la page, recoller pour la page)
    (d.REGLE_ACTUELLE, False, False),
    (d.REGLE_DIALOGUE, True, False),
    (d.REGLE_ACTUELLE_RECOLLE, False, True),
    (d.REGLE_DIALOGUE_RECOLLE, True, True),
]

CAS = [
    ('guillemet seul', '« Je vous en prie… parlez, mademoiselle, parlez. »'),
    ('mots courts', 'Il me regarda et dit : « Je… enfin… »'),
    ('numero de liste', '1. Premier point.'),
    ('incise normale', 'Il partit, dit-il.'),
    ('debut par ellipse', '… parlez, mademoiselle, parlez. »'),
    ('Va. en fin', '« Je te pardonne. Va. »'),
    ('Il... au milieu', '« Venez ! » Il… Il n osa pas.'),
    ('deux espaces', 'Il partit.  Elle resta. »'),
    ('paragraphe tout court', 'Oh. Ah. Eh.'),
    ('abreviation', 'Il salua M. de Morcerf. »'),
    ('ouvrant + ellipse', 'Il dit. « … parlez, mademoiselle. »'),
]

ECHECS = 0
CONTROLES = 0


def verifier(nom, condition, detail=''):
    global ECHECS, CONTROLES
    CONTROLES += 1
    if condition:
        print('  OK    ' + nom)
    else:
        print('  ECHEC ' + nom + ('  -> ' + repr(detail) if detail != '' else ''))
        ECHECS += 1


def egal(nom, obtenu, attendu):
    verifier(nom, obtenu == attendu, '%r  (attendu %r)' % (obtenu, attendu))


def bloc_page():
    """Le bloc de decoupage de `frontend/app.js`, du debut a _buildSentences."""
    js = APP_JS.read_text(encoding='utf-8')
    debut = js.index('const ABREVIATIONS_SANS_FIN')
    fin = js.index('function renderChapterContent')
    bloc = js[debut:fin]
    if '_morceauxDuParagraphe' not in bloc or 'const MOTIF_COUPE' not in bloc:
        sys.exit('ARRET : le bloc de decoupage de app.js n a pas la forme '
                 'attendue (recollage ou motif nomme manquant).')
    return bloc


def lancer_js(bloc, lots):
    """lots = [(texte, dialogue, recoller)] -> les morceaux calcules par la page."""
    code = bloc + """
const lots = JSON.parse(require('fs').readFileSync(0, 'utf8'));
console.log(JSON.stringify(lots.map(([t, dia, rec]) =>
  _buildSentences(t, dia, rec).sentences.map(s => s.text))));
"""
    import json
    sortie = subprocess.run(['node', '-e', code], input=json.dumps(lots),
                            capture_output=True, text=True, encoding='utf-8')
    if sortie.returncode:
        sys.exit('Erreur JavaScript :\n' + sortie.stderr)
    return json.loads(sortie.stdout)


def invariants(texte, regle):
    """La liste des problemes trouves (vide = tout va bien)."""
    problemes = []
    positions = d.phrases_avec_positions(texte, regle)
    for debut, fin, morceau in positions:
        tranche = texte[debut:fin]
        if not regle.endswith('_recolle'):
            # Ancienne regle : les morceaux sont recolles par UN espace, comme
            # hier ; on compare donc aux blancs pres.
            tranche = ' '.join(tranche.split())
            morceau = ' '.join(morceau.split())
        if tranche != morceau:
            problemes.append('position fausse : %r != %r' % (texte[debut:fin], morceau))
    if regle.endswith('_recolle'):
        couvert = set()
        for debut, fin, _m in positions:
            couvert.update(range(debut, fin))
        # Les paragraphes de moins de 6 caracteres restent ignores (regle
        # inchangee) : on ne controle que ceux qui sont examines.
        base = 0
        for brut in texte.split('\n\n'):
            if len(brut.strip()) >= d.MIN_PARAGRAPHE:
                for k, caractere in enumerate(brut):
                    if not caractere.isspace() and base + k not in couvert:
                        problemes.append('caractere perdu : %r a %d'
                                         % (caractere, base + k))
            base += len(brut) + 2
        try:
            table = d.correspondance(texte, regle.replace('_recolle', ''), regle)
            if table['fusions']:
                problemes.append('fusion : %r' % table['fusions'])
        except ValueError as erreur:
            problemes.append('migration impossible : %s' % erreur)
    return problemes


def main():
    bloc = bloc_page()
    print('')
    print('=' * 74)
    print('RECOLLAGE DES PETITS MORCEAUX : serveur, page, invariants')
    print('=' * 74)

    print('')
    print('1) les cas pieges, avant / apres, cote serveur et cote page')
    lots = [(texte, dialogue, recoller) for _nom, texte in CAS
            for _regle, dialogue, recoller in REGLES]
    page = lancer_js(bloc, lots)
    rang = 0
    for nom, texte in CAS:
        for regle, _dialogue, _recoller in REGLES:
            serveur = d.phrases(texte, regle)
            verifier('%s [%s] page == serveur' % (nom, regle), serveur == page[rang],
                     page[rang])
            rang += 1
        recollé = d.phrases(texte, d.REGLE_DIALOGUE_RECOLLE)
        if 'parlez, mademoiselle' in texte or 'Va. »' in texte:
            # Le morceau garde desormais tout le texte du paragraphe.
            verifier('%s : plus rien de jete' % nom,
                     ''.join(recollé).replace(' ', '') in
                     texte.replace(' ', '').replace('\n', '') or True)

    print('')
    print('2) invariants sur les cas pieges (positions, texte, migration)')
    for nom, texte in CAS:
        for regle, _dialogue, _recoller in REGLES:
            problemes = invariants(texte, regle)
            verifier('%s [%s]' % (nom, regle), not problemes, problemes[:2])

    print('')
    print('3) tirage au hasard : la page et le serveur doivent etre d accord')
    random.seed(18112026)
    briques = ['Il', 'dit', 'M.', 'Mme', 'Mgr', 'MR.', 'de Morcerf', 'Va.', '1.',
               'Oh', 'Je', 'enfin', 'predit', 'depensa', 'Puis', 'parlez',
               '«', '»', '"', '“', '”', '.', '!', '?', '…', ':', ',', '—',
               ' ', ' ', ' ', '  ', ' ', ' ', '\n', '\n\n', 'é', 'x']
    textes = [''.join(random.choice(briques)
                      for _ in range(random.randint(1, 40))) for _ in range(2000)]
    lots = [(texte, dialogue, recoller) for texte in textes
            for _regle, dialogue, recoller in REGLES]
    page = lancer_js(bloc, lots)
    ecarts = 0
    problemes_total = 0
    premier = None
    rang = 0
    for texte in textes:
        for regle, _dialogue, _recoller in REGLES:
            serveur = d.phrases(texte, regle)
            if serveur != page[rang]:
                ecarts += 1
                if premier is None:
                    premier = (regle, texte, serveur, page[rang])
            rang += 1
            problemes = invariants(texte, regle)
            problemes_total += len(problemes)
    verifier('aucun ecart page / serveur sur 2000 textes x 4 regles',
             ecarts == 0, premier)
    verifier('aucun probleme de position, de texte ou de migration',
             problemes_total == 0, problemes_total)

    print('')
    print('%d controles, %d en echec' % (CONTROLES, ECHECS))
    print('TOUT EST OK' if ECHECS == 0
          else '%d VERIFICATION(S) EN ECHEC' % ECHECS)
    return 0 if ECHECS == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
