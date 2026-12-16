# -*- coding: utf-8 -*-
"""QUI RACONTE CHAQUE CHAPITRE ? -- la passe IA (PAYANT, quelques centimes).

POURQUOI CE SCRIPT (14/12/2026, demande de Laurent). Dans *Terrienne*, deux
instances narratives alternent : Anne Collodi raconte ses chapitres a la
premiere personne, et un NARRATEUR EXTERNE raconte les autres a la troisieme
personne. Le lecteur sait deja lire un chapitre avec la voix d'un personnage
(reglage « Narrateur : par chapitre », `modules/pov.py`) -- mais il lui faut
savoir QUI raconte, et `speaker_attribution` repond « narration » partout : le
format d'attribution n'a qu'UNE case pour le narrateur.

Cette passe pose donc la question a l'IA, une fois par chapitre :
« ce chapitre est-il raconte par un personnage (a la 1re personne), ou par un
narrateur externe (a la 3e personne) ? »

CE QU'IL FAIT / NE FAIT PAS :
  - il lit les chapitres du livre avec le VRAI parseur du lecteur ;
  - il interroge Gemini (un appel par chapitre) et ecrit ses reponses dans
    `test_voix/narrateur_par_chapitre_<Titre>_<AAAAMMJJ>.json` ;
  - il N'ECRIT RIEN DANS LA BASE : appliquer les verdicts est une autre etape ;
  - en regard, il calcule une MESURE GRATUITE (part des phrases de narration qui
    portent un marqueur de 1re personne : je / j' / moi / mon / ma / mes) : c'est
    un controle croise, pas une decision. Un desaccord est signale.

GARDE-FOU : sans `--je-paie`, il ne part pas. `--verifier` (gratuit) montre les
chapitres, la taille des extraits et le cout estime.

LIVRE : le livre 44 (*Terrienne*) par defaut -- demande de Laurent : « uniquement
sur le livre Terrienne pour le moment ».

Usage :
    python test_voix/_PAYANT_narrateur_par_chapitre.py --verifier
    python test_voix/_PAYANT_narrateur_par_chapitre.py --je-paie
    python test_voix/_PAYANT_narrateur_par_chapitre.py --livre 44 --verifier
"""

import json
import sqlite3
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

import httpx                                                    # noqa: E402

from core.epub_parser import get_chapters                        # noqa: E402
from modules.config import get_gemini_api_key                    # noqa: E402
from modules.pov import (SEUIL_PREMIERE_PERSONNE,                # noqa: E402
                         extraits_de_narration,
                         mesure_premiere_personne, phrases_de_narration)
from modules.voice_casting import (GEMINI_MODEL, GEMINI_URL,     # noqa: E402
                                   PROVIDER_PRICES_USD,
                                   _build_prompt_narration)

BASE = RACINE / 'data' / 'nimm_epub.db'
BIBLIOTHEQUE = RACINE / 'data' / 'library'
DOSSIER = Path(__file__).resolve().parent
LARGEUR = 78

# Le livre de Laurent : *Terrienne* (demande du 14/12/2026, ce livre seul).
LIVRE_DEFAUT = 44

# LA REGLE VIT AILLEURS (14/12/2026) : la mesure, les extraits et le seuil sont
# dans `modules/pov.py`, la consigne et le prompt dans `modules/voice_casting.py`
# -- le meme chemin que le CASTING, qui lance cette passe apres la Passe 2. Ce
# script-ci ne fait que les appeler (une seule copie de la regle).


def _arguments():
    options = {'je_paie': '--je-paie' in sys.argv,
               'verifier': '--verifier' in sys.argv,
               'recontroler': '--recontroler' in sys.argv,
               'livre': LIVRE_DEFAUT}
    if '--livre' in sys.argv:
        try:
            options['livre'] = int(sys.argv[sys.argv.index('--livre') + 1])
        except (IndexError, ValueError):
            raise SystemExit('--livre attend un numero de livre')
    return options


def _sans_accents(texte):
    texte = unicodedata.normalize('NFKD', texte or '')
    return ''.join(c for c in texte if not unicodedata.combining(c))


def _connexion():
    """Base en LECTURE SEULE : ce script n'ecrit jamais rien."""
    conn = sqlite3.connect('file:%s?mode=ro' % BASE.as_posix(), uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _lire_livre(book_id):
    """(titre, chemin de l'epub, voix du narrateur)."""
    conn = _connexion()
    try:
        ligne = conn.execute(
            'SELECT title, filename, narrator_voice FROM books WHERE id = ?',
            (book_id,)).fetchone()
        if not ligne:
            raise SystemExit('livre %d introuvable dans la base' % book_id)
        return (ligne['title'], BIBLIOTHEQUE / ligne['filename'],
                ligne['narrator_voice'] or '(defaut)')
    finally:
        conn.close()


def _regle_du_livre(book_id):
    """La REGLE de decoupage du livre -- la MEME que le serveur et la page.

    Piege mesure le 14/12/2026 : sans elle, les numeros de phrases ne tombent
    pas sur ceux de `speaker_attribution` (*Terrienne* est en « dialogue +
    recolle » : 224 phrases au chapitre 25, contre 217 avec la regle d'origine).
    La regle suit les deux drapeaux du livre, comme `_regle_du_livre()` dans
    `main.py`.
    """
    from modules.decoupage import (REGLE_ACTUELLE, REGLE_DIALOGUE,
                                   REGLE_ACTUELLE_RECOLLE,
                                   REGLE_DIALOGUE_RECOLLE)
    conn = _connexion()
    try:
        ligne = conn.execute(
            'SELECT decoupe_dialogue, decoupe_recolle FROM books WHERE id = ?',
            (book_id,)).fetchone()
    finally:
        conn.close()
    dialogue = bool(ligne and ligne['decoupe_dialogue'])
    recolle = bool(ligne and ligne['decoupe_recolle'])
    if dialogue:
        return REGLE_DIALOGUE_RECOLLE if recolle else REGLE_DIALOGUE
    return REGLE_ACTUELLE_RECOLLE if recolle else REGLE_ACTUELLE


def _caster(book_id):
    """Les personnages du livre, du plus bavard au moins bavard : [(nom, n)]."""
    conn = _connexion()
    try:
        return [(ligne[0], ligne[1] or 0) for ligne in conn.execute(
            'SELECT character_name, line_count FROM voices '
            'WHERE book_id = ? ORDER BY line_count DESC', (book_id,))]
    finally:
        conn.close()


def _attribution(book_id):
    """{(chapitre, phrase): locuteur} -- table speaker_attribution."""
    conn = _connexion()
    try:
        return {(chapitre, phrase): locuteur for chapitre, phrase, locuteur
                in conn.execute(
                    'SELECT chapter_index, sentence_idx, speaker '
                    'FROM speaker_attribution WHERE book_id = ?', (book_id,))}
    finally:
        conn.close()


def _appeler(prompt):
    """Un appel Gemini -- la seule ligne du script qui coute de l'argent."""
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
        if (reponse.status_code == 400
                and 'thinkingConfig' in corps['generationConfig']):
            corps['generationConfig'].pop('thinkingConfig', None)
            reponse = client.post(GEMINI_URL, headers=entetes, json=corps)
    if reponse.status_code != 200:
        raise RuntimeError('Gemini a repondu %d : %s'
                           % (reponse.status_code, reponse.text[:300]))
    return reponse.json()


def _cout(prompts, sortie=80):
    """Estimation TRES prudente du cout, en dollars (entree + sortie)."""
    prix = PROVIDER_PRICES_USD['gemini']
    entrees = sum(len(p) / 3.8 for p in prompts)
    sorties = sum(sortie for _ in prompts)
    return (entrees * prix['in'] + sorties * prix['out']) / 1000000.0


def _nom_de_fichier(titre_livre, jour):
    """Le fichier de verdicts : `narrateur_par_chapitre_<Titre>_<AAAAMMJJ>.json`."""
    propre = ''.join(c for c in _sans_accents(titre_livre)
                     if c.isalnum() or c in ' -_').strip().replace(' ', '_')
    return DOSSIER / ('narrateur_par_chapitre_%s_%s.json' % (propre, jour))


def main():
    options = _arguments()
    titre_livre, chemin, narrateur = _lire_livre(options['livre'])
    if not chemin.exists():
        print('FICHIER EPUB INTROUVABLE : %s' % chemin)
        return 2
    casting = _caster(options['livre'])
    attribution = _attribution(options['livre'])
    regle = _regle_du_livre(options['livre'])
    chapitres = get_chapters(str(chemin))

    examines = []
    for chapitre in chapitres:
        phrases = phrases_de_narration(chapitre.get('text') or '',
                                       chapitre.get('index'), attribution, regle)
        debut, milieu, fin = extraits_de_narration(phrases)
        examines.append({
            'index': chapitre.get('index'),
            'titre': chapitre.get('title') or '',
            'nb_phrases_narration': len(phrases),
            'mesure_1re_personne': round(mesure_premiere_personne(phrases), 1),
            'debut': debut,
            'prompt': _build_prompt_narration(titre_livre, chapitre, casting,
                                              debut, milieu, fin),
            'verdict': '',
            'nom': '',
            'pourquoi': '',
        })
    prompts = [examine['prompt'] for examine in examines]
    cout = _cout(prompts)
    cle = get_gemini_api_key()

    print('=' * LARGEUR)
    print(' NARRATEUR PAR CHAPITRE -- la passe IA (PAYANT)')
    print('=' * LARGEUR)
    print('  livre    : %s (id %d)' % (titre_livre, options['livre']))
    print('  narrateur: %s' % narrateur)
    print('  chapitres: %d, un appel chacun' % len(examines))
    print('  decoupage: %s' % regle)
    print('  modele   : %s' % GEMINI_MODEL)
    print('  cout estime : %.5f $ (environ %.1f centimes)'
          % (cout, cout * 100))
    print('  cle Gemini  : %s' % ('presente' if cle else 'ABSENTE'))

    if options['recontroler']:
        # GRATUIT : recalcule la mesure croisee et la reecrit dans le fichier de
        # verdicts -- AUCUN appel a l'IA. Sert quand la REGLE de decoupage a ete
        # corrigee apres coup (14/12/2026 : *Terrienne* est en « dialogue +
        # recolle », et la mesure du premier passage avait ete faite avec la
        # regle d'origine).
        fichiers = sorted(
            DOSSIER.glob('narrateur_par_chapitre_*_*.json'),
            key=lambda chemin_json: chemin_json.stat().st_mtime)
        if not fichiers:
            print('  aucun fichier de verdicts dans test_voix/')
            return 2
        fichier = fichiers[-1]
        enregistrement = json.loads(fichier.read_text(encoding='utf-8'))
        mesures = {examine['index']: examine['mesure_1re_personne']
                   for examine in examines}
        accords = desaccords = 0
        print('')
        print('  %-44s %s' % ('fichier :', fichier.name))
        print('  %-44s %s' % ('regle de decoupage :', regle))
        print('-' * LARGEUR)
        print('  ch | verdict IA | nom                | mesure | accord | titre')
        print('-' * LARGEUR)
        for chapitre in enregistrement['chapitres']:
            chapitre['mesure_1re_personne'] = mesures.get(
                chapitre['index'], 0.0)
            attendu = ('personnage' if chapitre['mesure_1re_personne']
                       >= SEUIL_PREMIERE_PERSONNE else 'externe')
            verdict = chapitre['verdict']
            if verdict in ('incertain', 'echec', 'illisible', ''):
                accord = '-'
            elif verdict == attendu:
                accord = 'oui'
                accords += 1
            else:
                accord = 'NON'
                desaccords += 1
            print('  %3d| %-10s | %-18s | %5.1f%% | %-6s | %s'
                  % (chapitre['index'], verdict[:10],
                     (chapitre['nom'] or '--')[:18],
                     chapitre['mesure_1re_personne'], accord,
                     chapitre['titre'][:24]))
        enregistrement['mesure_regle'] = regle
        fichier.write_text(json.dumps(enregistrement, ensure_ascii=False,
                                      indent=1), encoding='utf-8')
        print('-' * LARGEUR)
        print('  accords mesure/IA : %d   |   desaccords : %d'
              % (accords, desaccords))
        print('  RIEN N A ETE ENVOYE, RIEN N A ETE PAYE.')
        print('=' * LARGEUR)
        return 0

    if options['verifier'] or not options['je_paie']:
        print('')
        print('  ch | phrases narration | mesure 1re pers. | debut du chapitre')
        print('  ' + '-' * 70)
        for examine in examines:
            print('  %3d| %5d             | %6.1f %%        | %s'
                  % (examine['index'], examine['nb_phrases_narration'],
                     examine['mesure_1re_personne'], examine['debut'][:40]))
        print('')
        if not options['je_paie']:
            print('  RIEN N A ETE ENVOYE. Pour lancer (payant) :')
            print('     python test_voix/_PAYANT_narrateur_par_chapitre.py'
                  ' --je-paie')
        print('=' * LARGEUR)
        return 0

    if not cle:
        print('  ECHELLE : aucune cle Gemini dans data/config.json.')
        return 2

    jour = datetime.now().strftime('%Y%m%d')
    fichier = _nom_de_fichier(titre_livre, jour)
    prix = PROVIDER_PRICES_USD['gemini']
    cout_reel = 0.0
    enregistrement = {
        'livre': options['livre'], 'titre': titre_livre, 'modele': GEMINI_MODEL,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'consigne': 'narrateur par chapitre, version 1 (14/12/2026)',
        'cout_usd': 0.0, 'chapitres': [],
    }
    print('')
    for numero, examine in enumerate(examines, 1):
        print('  appel %d/%d -- chapitre %d...'
              % (numero, len(examines), examine['index']), end=' ')
        reponse = None
        try:
            reponse = _appeler(examine['prompt'])
            texte = reponse['candidates'][0]['content']['parts'][0]['text']
            verdict = json.loads(texte)
        except Exception as erreur:
            print('ECHEC : %s' % str(erreur)[:120])
            examine['verdict'] = 'echec'
            verdict = {}
        if reponse is not None:
            usage = reponse.get('usageMetadata') or {}
            cout_reel += ((usage.get('promptTokenCount') or 0) * prix['in']
                          + (usage.get('candidatesTokenCount') or 0)
                          * prix['out']) / 1000000.0
            if examine['verdict'] != 'echec':
                valeur = str(verdict.get('verdict') or '').strip().lower()
                if valeur not in ('personnage', 'externe', 'incertain'):
                    valeur = 'illisible'
                examine['verdict'] = valeur
                examine['nom'] = str(verdict.get('nom') or '').strip()
                examine['pourquoi'] = str(
                    verdict.get('pourquoi') or '').strip()[:300]
                print('%s%s' % (valeur, (' (%s)' % examine['nom'])
                                if examine['nom'] else ''))
        enregistrement['chapitres'].append(
            {nom: valeur for nom, valeur in examine.items() if nom != 'prompt'})
        enregistrement['cout_usd'] = round(cout_reel, 6)
        # On ecrit apres CHAQUE appel : une coupure ne perd rien de ce qui a
        # ete paye.
        fichier.write_text(json.dumps(enregistrement, ensure_ascii=False,
                                      indent=1), encoding='utf-8')

    print('')
    print('-' * LARGEUR)
    print('  ch | verdict IA | nom                | mesure | accord | titre')
    print('-' * LARGEUR)
    accords = desaccords = 0
    for chapitre in enregistrement['chapitres']:
        attendu = ('personnage' if chapitre['mesure_1re_personne']
                   >= SEUIL_PREMIERE_PERSONNE else 'externe')
        verdict = chapitre['verdict']
        if verdict in ('incertain', 'echec', 'illisible', ''):
            accord = '-'
        elif verdict == attendu:
            accord = 'oui'
            accords += 1
        else:
            accord = 'NON'
            desaccords += 1
        print('  %3d| %-10s | %-18s | %5.1f%% | %-6s | %s'
              % (chapitre['index'], verdict[:10],
                 (chapitre['nom'] or '--')[:18],
                 chapitre['mesure_1re_personne'], accord,
                 chapitre['titre'][:24]))
    print('-' * LARGEUR)
    print('  accords mesure/IA : %d   |   desaccords : %d'
          % (accords, desaccords))
    print('  cout reel : %.5f $' % cout_reel)
    print('  fichier   : %s' % fichier.name)
    print('  RIEN N A ETE ECRIT DANS LA BASE.')
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
