# -*- coding: utf-8 -*-
r"""LA COUPE « CONTEXTE + PHRASE » SUR UN VRAI CHAPITRE -- mesure de surete.

POURQUOI CETTE MESURE (26/10/2026). Le banc du 25/10 a fait entendre a Laurent
que le CONTEXTE GLISSANT a la Kyutai (« fin de la phrase precedente + phrase »
dans une requete, puis on ne garde que la phrase) sonne **fluide**, et que le
bloc entier (B) l'est aussi mais deplace la couture **entre les blocs**. F est
donc la piste la moins chere (une phrase = une requete : surbrillance, cache et
prechargement intacts). SON POINT FAIBLE EST LA COUPE : si le silence choisi est
une virgule au lieu de la frontiere, la phrase perd son debut, et personne ne le
voit a l'oeil.

CE QUE CETTE MESURE VERIFIE, sur de VRAIES phrases d'un VRAI chapitre :
  1. la coupe tombe-t-elle dans un silence FRANC (>= 0,25 s, un vrai silence de
     fin de phrase) et pas dans une virgule ?
  2. la phrase gardee est-elle aussi LONGUE que la meme phrase generee SEULE
     (aucun mot mange) -- les deux prises sont comparees ;
  3. **Whisper** entend-il le DEBUT de la phrase dans la partie gardee, et
     n'entend-il PAS la fin du contexte (le residu) ? C'est le controle decisif.
  4. combien de fois faut-il renoncer (aucun silence franc pres de la position
     attendue) -- c'est le taux de repli, celui qui dirait que F est risquee.

REGLE DE COUPE TESTEE (celle qu'on mettrait en production) : on cherche le
silence franc le plus proche de la position attendue (prorata des caracteres),
dans une enveloppe de +/- `TOLERANCE_ESTIMATION` fois la duree attendue de la
phrase, et on coupe **`MARGE_FIN_S` avant la fin du silence** (on garde 60 ms
avant le premier son, pour ne pas mordre l'attaque). Pas de silence franc dans
l'enveloppe = **on renonce** (en production : on refait la phrase SANS contexte).

RIEN N'EST MODIFIE : le service est interroge (deja allume, port 8086), la base
est lue en LECTURE SEULE, et tout s'ecrit dans
`test_voix\sortie_coupe_contexte_qwen\`. Aucune voix, aucun cache du lecteur.

A LANCER (le python du lecteur, Whisper y est deja installe) :
    python test_voix\_mesurer_coupe_contexte_qwen.py
    python test_voix\_mesurer_coupe_contexte_qwen.py --livre 28 --chapitre 20 --phrases 25
"""

import argparse
import datetime
import io
import re
import sqlite3
import sys
import time
import wave
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(ICI))
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

import _banc_qwen_continuite as banc          # noqa: E402
from modules.tts import _clean_text          # noqa: E402

BIBLIOTHEQUE = RACINE / 'data' / 'library'
SORTIE = ICI / 'sortie_coupe_contexte_qwen'
RAPPORT = SORTIE / 'RAPPORT_COUPE.txt'

# Un vrai silence de fin de phrase : mesure du lot du 26/10/2026 sur un bloc de
# trois phrases -- les frontieres etaient de 0,56 et 0,66 s, les virgules de
# 0,06 a 0,36 s. A 0,25 s on ne prend pas une virgule.
SEUIL_SILENCE_FRONTIERE = 0.25
# On coupe 60 ms AVANT la fin du silence : la partie gardee commence par un peu
# de silence, jamais par une attaque de mot.
MARGE_FIN_S = 0.06
# L'enveloppe de recherche autour de la position attendue : la marge vaut au
# moins ceci, et sinon `TOLERANCE_ESTIMATION` fois la duree du contexte.
TOLERANCE_ESTIMATION = 0.60
MARGE_RECHERCHE_S = 0.40
# Le contexte doit avoir eu le temps d'etre DIT : on ne cherche pas de frontiere
# avant cette fraction de sa duree attendue (mesure du 26/10/2026 : sans ce
# garde-fou, 4 phrases sur 24 gardaient la fin du contexte).
PLANCHER_CONTEXTE = 0.55
# Tolerance sur la position du silence initial (il commence a 0, ou pas du tout).
PAS_TOLERANCE_S = 0.08
# La vitesse de lecture du moteur, mesuree le 26/10/2026 (18 a 19 caracteres/s).
CARACTERES_PAR_SECONDE = 18.5

LIVRE_DEFAUT = 28
CHAPITRE_DEFAUT = 20
PHRASES_DEFAUT = 25
VOIX_DEFAUT = '1770_1028_000036-0002'


# =============================================================
# LE CHAPITRE : lu par le MEME lecteur d'EPUB que l'application
# =============================================================

def texte_du_chapitre(livre, chapitre):
    """Le texte du chapitre, en LECTURE SEULE sur la base."""
    base = (RACINE / 'data' / 'nimm_epub.db').as_posix()
    connexion = sqlite3.connect('file:%s?mode=ro' % base, uri=True)
    ligne = connexion.execute('SELECT filename FROM books WHERE id = ?',
                              (livre,)).fetchone()
    connexion.close()
    if not ligne:
        raise SystemExit('ARRET : livre %s introuvable dans la base.' % livre)
    from core.epub_parser import get_chapter
    contenu = get_chapter(str(BIBLIOTHEQUE / ligne[0]), chapitre)
    if not contenu:
        raise SystemExit('ARRET : chapitre %s introuvable.' % chapitre)
    return contenu['text']


def phrases_du_chapitre(texte, maximum):
    """[(phrase nettoyee, nouveau_paragraphe)] : les phrases, dans l'ordre.

    Le nettoyage est celui du lecteur pour Qwen (`ponctuation_libre=True`),
    c'est-a-dire exactement le texte que le service recoit aujourd'hui.
    """
    passages = []
    for paragraphe in re.split(r'\n\s*\n', texte or ''):
        paragraphe = ' '.join(paragraphe.split())
        if not paragraphe:
            continue
        phrases = [p.strip() for p in
                   re.split(r'(?<=[.!?\u2026])\s+(?=[\u00ab"A-Z\u00c0-\u00dd\u2014-])',
                            paragraphe)]
        premier = True
        for phrase in phrases:
            if len(phrase) < 3:
                continue
            nettoyee = _clean_text(phrase, ponctuation_libre=True)
            if not nettoyee:
                continue
            passages.append((nettoyee, premier))
            premier = False
            if len(passages) >= maximum:
                return passages
    return passages


# =============================================================
# LA COUPE (la regle qu'on mettrait en production)
# =============================================================

def coupe_pour(brut, contexte, phrase):
    """(coupe_s ou None, detail) -- la coupe a appliquer a « contexte + phrase ».

    LA POSITION ATTENDUE N'EST PAS UN PRORATA DU TOTAL. Mesure du 26/10/2026
    (25 phrases reelles) : le prorata naif se trompe parce qu'il IGNORE le
    silence du debut de prise -- le moteur commence souvent par 0,3 a 0,4 s de
    silence, et c'est CE silence que l'algorithme prenait pour la frontiere :
    4 phrases sur 24 commencaient alors par la fin du contexte (« encore entre
    nous. Et si elle avait... »).

    On estime donc la frontiere comme : FIN DU SILENCE INITIAL + le temps qu'il
    faut au contexte pour etre dit. Et on exige que le silence choisi commence
    APRES que le contexte ait eu le temps d'etre prononce (garde-fou), sinon on
    prendrait une pause a l'interieur du contexte.

    detail = {'position': attendue, 'silence': (debut, fin) ou None,
              'largeur': largeur du silence, 'raison': texte court}
    """
    sons, taux = banc._samples(brut)
    duree = len(sons) / float(taux)
    trous = banc._silences(sons, taux)
    # Le silence INITIAL (celui que le moteur pose avant de parler).
    debut_parole = 0.0
    if trous and trous[0][0] <= PAS_TOLERANCE_S:
        debut_parole = trous[0][1]
    parole_contexte = len(contexte) / CARACTERES_PAR_SECONDE
    position = debut_parole + parole_contexte
    marge = max(MARGE_RECHERCHE_S, TOLERANCE_ESTIMATION * parole_contexte)
    plancher = debut_parole + PLANCHER_CONTEXTE * parole_contexte
    attendue = len(phrase) / CARACTERES_PAR_SECONDE
    candidats = [(debut, fin) for debut, fin in trous
                 if fin - debut >= SEUIL_SILENCE_FRONTIERE
                 and plancher <= debut <= position + marge
                 and debut <= position + attendue]
    detail = {'position': position, 'silence': None, 'largeur': 0.0,
              'raison': '', 'debut_parole': debut_parole}
    if not candidats:
        detail['raison'] = 'aucun silence franc apres le contexte'
        return None, detail
    debut, fin = min(candidats, key=lambda t: abs(t[0] - position))
    detail.update({'silence': (debut, fin), 'largeur': fin - debut})
    return fin - MARGE_FIN_S, detail


def parole_de(sons, taux):
    """(debut, fin) de la PAROLE : les silences de tete et de queue exclus.

    Lecon du 21/09/2026 (mesure du contexte de Kyutai) : pour comparer deux
    prises du meme texte, c'est la duree de PAROLE qui compte -- les silences de
    bord, eux, varient d'une prise a l'autre et faussent tout.
    """
    trous = banc._silences(sons, taux)
    duree = len(sons) / float(taux)
    debut = 0.0
    if trous and trous[0][0] <= PAS_TOLERANCE_S:
        debut = trous[0][1]
    fin = duree
    for debut_trou, fin_trou in reversed(trous):
        if fin_trou >= duree - PAS_TOLERANCE_S:
            fin = debut_trou
        else:
            break
    return debut, max(debut, fin)




# =============================================================
# LE CONTROLE DECISIF : ce que Whisper entend au debut
# =============================================================

def mots_comparables(texte, virer_majuscules=False):
    """Les mots de 4 lettres et plus, en minuscules (les accents restent).

    `virer_majuscules` : on ECARTE les noms propres. Leçon du 30/09/2026 (banc
    du chapitre Pocket) : Whisper ecorche les prenoms et les lieux (« Sadie »
    devient « sa dis »), et compter ces ecarts accuserait le moteur a tort.
    """
    mots = re.findall(r"[A-Za-z\u00c0-\u00ff']{4,}",
                      (texte or '').replace('\u2019', "'"))
    if virer_majuscules:
        mots = [mot for mot in mots if not mot[0].isupper()]
    return [mot.lower() for mot in mots]


def verifier_debut(phrase, contexte, transcrit):
    """(trouves, attendus, manquants, residus) -- le debut est-il intact ?

    `trouves` : combien des PREMIERS mots de la phrase Whisper a entendus (les
    noms propres sont ecartes, voir `mots_comparables`).
    `residus` : les mots de la fin du contexte qui s'entendent ENCORE (la coupe
    serait tombee trop tot). On ne compte que les mots du contexte qui ne sont
    PAS dans la phrase, sinon tout serait faux.
    """
    attendus = mots_comparables(phrase, virer_majuscules=True)[:6]
    dits = set(mots_comparables(transcrit))
    trouves = sum(1 for mot in attendus if mot in dits)
    manquants = [mot for mot in attendus if mot not in dits]
    dans_la_phrase = set(mots_comparables(phrase))
    fin_du_contexte = mots_comparables(contexte)[-3:]
    residus = [mot for mot in fin_du_contexte
               if mot not in dans_la_phrase and mot in dits]
    return trouves, len(attendus), manquants, residus


def charger_whisper():
    """Le modele de transcription : deja installe et deja en cache."""
    import whisper
    return whisper.load_model('base')


def transcrire(chemin, modele):
    return modele.transcribe(str(chemin), language='fr',
                             fp16=False)['text'].strip()


# =============================================================
# LA MESURE D'UNE PHRASE
# =============================================================

def mesurer_une_phrase(numero, phrase, contexte, voix):
    """Deux prises (seule, puis avec contexte), et la coupe de la seconde."""
    resultat = {'numero': numero, 'phrase': phrase, 'contexte': contexte,
                'repli': False, 'coupe': None, 'detail': None,
                'duree_seule': 0.0, 'duree_gardee': 0.0, 'calcul': 0.0,
                'parole_seule': 0.0, 'parole_gardee': 0.0,
                'transcrit': '', 'trouves': 0, 'attendus': 0,
                'manquants': [], 'residus': []}

    # 1) la phrase SEULE -- la reference de duree (aucune coupe)
    brut_seule, _e, calcul, _m = banc._demander(phrase, voix)
    resultat['duree_seule'] = banc._duree(brut_seule)
    resultat['calcul'] += calcul
    (SORTIE / 'seules' / ('%02d_seule.wav' % numero)).write_bytes(brut_seule)
    sons, taux = banc._samples(brut_seule)
    debut, fin = parole_de(sons, taux)
    resultat['parole_seule'] = fin - debut

    # 2) « contexte + phrase », puis la coupe
    brut, _e, calcul, _m = banc._demander((contexte + ' ' + phrase).strip(), voix)
    resultat['calcul'] += calcul
    (SORTIE / 'bruts' / ('%02d_brut.wav' % numero)).write_bytes(brut)

    coupe, detail = coupe_pour(brut, contexte, phrase)
    resultat['detail'] = detail
    if coupe is None:
        resultat['repli'] = True
        return resultat

    garde = banc._decouper(brut, [coupe])[1]
    resultat['coupe'] = coupe
    resultat['duree_gardee'] = banc._duree(garde)
    sons, taux = banc._samples(garde)
    debut, fin = parole_de(sons, taux)
    resultat['parole_gardee'] = fin - debut
    (SORTIE / 'gardees' / ('%02d_gardee.wav' % numero)).write_bytes(garde)
    return resultat


def _mediane(valeurs):
    valeurs = sorted(valeurs)
    if not valeurs:
        return 0.0
    milieu = len(valeurs) // 2
    return (valeurs[milieu] if len(valeurs) % 2
            else 0.5 * (valeurs[milieu - 1] + valeurs[milieu]))



# =============================================================
# LE RAPPORT
# =============================================================

def ecrire_rapport(resultats, options, etat):
    """Le rapport chiffre : ce qui decide, et ce qui reste a ecouter."""
    faites = [r for r in resultats if not r['repli']]
    replis = [r for r in resultats if r['repli']]
    largeurs = [r['detail']['largeur'] for r in faites]
    ratios = [(r['parole_gardee'] / r['parole_seule']) for r in faites
              if r['parole_seule']]
    ecarts = [(r['coupe'] - r['detail']['position']) for r in faites]
    debut_parfait = [r for r in faites if r['trouves'] == r['attendus']]
    avec_residu = [r for r in faites if r['residus']]
    avec_manque = [r for r in faites if r['manquants']]
    calcul = sum(r['calcul'] for r in resultats)
    audio = sum(r['duree_gardee'] for r in faites)
    liste = lambda lot: (', '.join('n°%02d' % r['numero'] for r in lot)
                         if lot else '')

    lignes = [
        'LA COUPE « CONTEXTE + PHRASE » SUR UN VRAI CHAPITRE',
        '=' * 78,
        '',
        'Fait le %s' % datetime.datetime.now().strftime('%d/%m/%Y a %H:%M'),
        'Moteur : %s -- %s' % (etat.get('moteur'), etat.get('appareil')),
        'Voix   : %s' % options.voix,
        'Source : livre %d, chapitre %d' % (options.livre, options.chapitre),
        'Regle  : frontiere = fin du silence initial + duree du contexte,',
        '         silence franc >= %.2f s commence apres %.0f %% du contexte,'
        % (SEUIL_SILENCE_FRONTIERE, 100 * PLANCHER_CONTEXTE),
        '         coupe %.2f s avant la fin de ce silence' % MARGE_FIN_S,
        '',
        '-' * 78,
        'BILAN',
        '-' * 78,
        '',
        '  phrases mesurees         : %d' % len(resultats),
        '  coupes trouvees          : %d' % len(faites),
        '  REPLIS (aucun silence)   : %d %s' % (len(replis), liste(replis)),
        '  largeur du silence       : mediane %.2f s (de %.2f a %.2f)'
        % (_mediane(largeurs), min(largeurs) if largeurs else 0.0,
           max(largeurs) if largeurs else 0.0),
        '  ecart a l estimation     : mediane %.2f s (de %.2f a %.2f)'
        % (_mediane(ecarts), min(ecarts) if ecarts else 0.0,
           max(ecarts) if ecarts else 0.0),
        '  duree de PAROLE gardee / seule : mediane %.3f (de %.3f a %.3f)'
        % (_mediane(ratios), min(ratios) if ratios else 0.0,
           max(ratios) if ratios else 0.0),
        '  Whisper, debut intact    : %d / %d' % (len(debut_parfait),
                                                 len(faites)),
        '  Whisper, mots NON RECONNUS : %d %s' % (len(avec_manque),
                                                  liste(avec_manque)),
        '  Whisper, RESIDU contexte : %d %s' % (len(avec_residu),
                                               liste(avec_residu)),
        '  calcul total             : %.1f s pour %.1f s gardees'
        % (calcul, audio),
        '',
        '-' * 78,
        'PHRASE PAR PHRASE (les parties gardees sont dans gardees/)',
        '-' * 78,
        '',
    ]
    for r in resultats:
        if r['repli']:
            lignes += ['  n°%02d  REPLI (%s)' % (r['numero'],
                                                 r['detail']['raison']),
                       '        phrase : %s' % r['phrase'], '']
            continue
        pourcentage = (100.0 * (r['parole_gardee'] / r['parole_seule'] - 1)
                       if r['parole_seule'] else 0.0)
        lignes.append('  n°%02d  silence %.2f s | coupe a %.2f s (attendue %.2f)'
                      ' | PAROLE gardee %.2f s contre %.2f s seule (%+.0f %%)'
                      % (r['numero'], r['detail']['largeur'], r['coupe'],
                         r['detail']['position'], r['parole_gardee'],
                         r['parole_seule'], pourcentage))
        lignes.append('        contexte : ...%s' % r['contexte'])
        lignes.append('        phrase   : %s' % r['phrase'])
        lignes.append('        whisper  : debut %d/%d%s%s'
                      % (r['trouves'], r['attendus'],
                         (' | NON RECONNU ' + ', '.join(r['manquants']))
                         if r['manquants'] else '',
                         (' | RESIDU ' + ', '.join(r['residus']))
                         if r['residus'] else ''))
        if r['transcrit']:
            lignes.append('        entendu  : %s' % r['transcrit'])
        lignes.append('')
    lignes += [
        '-' * 78,
        'A SAVOIR',
        '-' * 78,
        '',
        "  - un REPLI n'est pas un echec : en production, on referait la phrase",
        "    SANS contexte (le comportement d'aujourd'hui). Ce qui compte est",
        '    le NOMBRE de replis.',
        '  - Whisper se trompe sur les mots rares : mesure du 26/10/2026, les',
        "    7 « non reconnus » de la 2e campagne etaient TOUS des graphies",
        '    (« cacheté » pour « cachetée », « mais voké » pour « m\'évoquait ») :',
        "    un mot non reconnu seul n'est pas une preuve. Un RESIDU, si.",
        '',
    ]
    RAPPORT.write_text('\n'.join(lignes), encoding='utf-8')



# =============================================================
# LE PROGRAMME
# =============================================================

def main():
    analyseur = argparse.ArgumentParser(
        description='La coupe « contexte + phrase » sur un vrai chapitre.')
    analyseur.add_argument('--livre', type=int, default=LIVRE_DEFAUT)
    analyseur.add_argument('--chapitre', type=int, default=CHAPITRE_DEFAUT)
    analyseur.add_argument('--phrases', type=int, default=PHRASES_DEFAUT)
    analyseur.add_argument('--voix', default=VOIX_DEFAUT)
    analyseur.add_argument('--sans-whisper', action='store_true',
                           help='ne pas transcrire (mesure de duree seulement)')
    options = analyseur.parse_args()

    etat = banc._sante()
    texte = texte_du_chapitre(options.livre, options.chapitre)
    phrases = phrases_du_chapitre(texte, options.phrases * 3)

    print('')
    print('=' * 78)
    print('LA COUPE « CONTEXTE + PHRASE » SUR UN VRAI CHAPITRE')
    print('=' * 78)
    print('  moteur : %s -- %s' % (etat.get('moteur'), etat.get('appareil')))
    print('  voix   : %s' % options.voix)
    print('  source : livre %d, chapitre %d -- %d phrases disponibles'
          % (options.livre, options.chapitre, len(phrases)))
    print('  regle  : frontiere = fin du silence initial + duree du contexte,')
    print('           silence franc >= %.2f s apres %.0f %% du contexte, coupe'
          % (SEUIL_SILENCE_FRONTIERE, 100 * PLANCHER_CONTEXTE))
    print('           %.2f s avant la fin de ce silence' % MARGE_FIN_S)

    SORTIE.mkdir(parents=True, exist_ok=True)
    for sous in ('seules', 'bruts', 'gardees'):
        (SORTIE / sous).mkdir(exist_ok=True)

    modele = None if options.sans_whisper else charger_whisper()
    if modele is not None:
        print('  whisper: modele « base » charge')
    print('')

    # La chauffe (l'empreinte de la voix), non comptee.
    banc._demander('Bonjour.', options.voix)

    resultats = []
    for numero, (phrase, nouveau_paragraphe) in enumerate(phrases, 1):
        if nouveau_paragraphe or numero < 2:
            continue                     # pas de contexte : rien a couper
        contexte = banc._contexte_de(phrases[numero - 2][0])
        if not contexte:
            continue
        debut = time.perf_counter()
        resultat = mesurer_une_phrase(numero, phrase, contexte, options.voix)
        if resultat['repli']:
            print('  %02d  REPLI : %s' % (numero,
                                          resultat['detail']['raison']))
        else:
            if modele is not None:
                chemin = SORTIE / 'gardees' / ('%02d_gardee.wav' % numero)
                resultat['transcrit'] = transcrire(chemin, modele)
                (resultat['trouves'], resultat['attendus'],
                 resultat['manquants'],
                 resultat['residus']) = verifier_debut(phrase, contexte,
                                                       resultat['transcrit'])
            print('  %02d  silence %.2f s | coupe %.2f s | PAROLE %.2f s contre'
                  ' %.2f s seule | debut %d/%d%s%s  (%.1f s)'
                  % (numero, resultat['detail']['largeur'], resultat['coupe'],
                     resultat['parole_gardee'], resultat['parole_seule'],
                     resultat['trouves'], resultat['attendus'],
                     (' | RESIDU ' + ', '.join(resultat['residus']))
                     if resultat['residus'] else '',
                     (' | NON RECONNU ' + ', '.join(resultat['manquants']))
                     if resultat['manquants'] else '',
                     time.perf_counter() - debut))
        resultats.append(resultat)
        if len(resultats) >= options.phrases:
            break

    ecrire_rapport(resultats, options, etat)
    print('')
    print('=' * 78)
    print('RAPPORT ECRIT : %s' % RAPPORT)
    print('=' * 78)
    return 0


if __name__ == '__main__':
    sys.exit(main())

