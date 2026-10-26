# -*- coding: utf-8 -*-
r"""LA CONTINUITE ENTRE LES PHRASES -- banc d'ecoute, 25/10/2026.

D'OU VIENT CE BANC. Laurent, en ecoutant des livres : « je sens quelques
ruptures entre les phrases. Parfois ca s'enchaine bien, mais parfois on dirait
un lecteur qui passe d'une phrase a l'autre sans continuite, comme si la phrase
etait lue avec une intention differente. » Son idee : redonner au moteur la
phrase qu'il vient de dire, pour qu'il enchaine au lieu de repartir a froid.

CE QUE LA LECTURE DU CODE A APPRIS (et qui change la question) :
  - le moteur QWEN ne peut pas generer 100 caracteres : il monte a 2048 images
    = 163,8 s. Nos plafonds sont a nous : 540 images = 43,2 s cote service, et
    450 caracteres (~30 s) cote lecteur ;
  - DANS UN APPEL, le moteur s'entend : il est autoregressif, chaque image est
    produite en regardant le texte ET tout ce qu'il vient de dire. La
    continuite y est donc NATIVE et gratuite ;
  - ENTRE DEUX APPELS, il ne s'entend plus : la seule entree audio du moteur est
    la REFERENCE DE CLONAGE. On peut donc lui donner la phrase A comme
    reference (mode ICL : l'audio + son texte exact) pour qu'il enchaine sur B.

LES SIX VARIANTES (meme voix, 3 phrases reelles et consecutives du livre 28,
« 22/11/63 », les memes que le banc de debit) :
  A  trois requetes separees, recollees a 0,30 s -- CE QU'ON ENTEND AUJOURD'HUI
     (2 tirages : le moteur est aleatoire) ;
  B  UNE requete avec les trois phrases : le moteur gere lui-meme la suite
     (2 tirages) ;
  C  la phrase A GENeree sert de reference a B, puis B a C : « il s'ecoute et
     il continue » (le cout du re-encodage est mesure et affiche) ;
  D  trois requetes separees, mais GRAINE FIGEE et temperature 0,6 : ce que la
     variation aleatoire ajoute aux ruptures (a noter : NIMM Voix a mesure
     0,9 -> 3/20, 0,6 -> 3/20, 0,3 -> 8/20 sur les phrases VIDES : 0,6 n'aggrave
     pas, 0,3 si -- ce n'est donc pas une piste neuve, c'est un controle) ;
  E  l'audio de B, DECOUPE en trois aux silences les plus proches des
     positions attendues : est-ce que le curseur du lecteur pourrait rester
     collant ? (aucune requete en plus : c'est l'audio de B) ;
  F  le RECOUVREMENT TEXTE du contexte glissant de Kyutai : on envoie
     « fin de la phrase precedente + phrase » en UNE requete, puis on coupe au
     silence le plus proche de la position attendue (3 derniers mots, la valeur
     du lecteur). Chaque requete BRUTE est aussi gardee, pour entendre le
     residu quand la coupe tombe mal.

CE QUI EST MESURE, en plus du son : la duree de chaque prise, le temps de
calcul, le x temps reel, le cout de l'empreinte de la reference (variante C),
et -- pour C -- un INDICE de recopie du debut de A (correlation des enveloppes
+ surplus de duree), parce que le moteur a deja ete vu recopier le debut d'une
reference.

GARDE-FOUS :
  - le banc parle au service DEJA ALLUME (port 8086) et ne le modifie pas ;
  - il REFUSE de partir si le service ne repond pas ou charge encore ; s'il
    tourne sur le processeur, il le DIT (les temps seront ceux du processeur) ;
  - le cache du lecteur, la base, les voix et les catalogues ne sont PAS
    touches : tout s'ecrit dans un dossier de lot date, dans `test_voix/` ;
  - aucune texte n'est invente : les requetes envoyees sont recopiees dans
    `index_ecoute.txt`.

A LANCER : test_voix\ECOUTER_LA_CONTINUITE_QWEN.bat (double-clic), ou
    python test_voix\_banc_qwen_continuite.py
    python test_voix\_banc_qwen_continuite.py --voix Gus --garder-timbre
"""

import argparse
import base64
import datetime
import io
import json
import math
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(ICI))
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from modules import audio_gain, audio_queue        # noqa: E402
from modules.tts import _clean_text               # noqa: E402
import _mesurer_debit_qwentts as mesure           # noqa: E402

PORT_SERVICE = 8086
SERVICE = 'http://127.0.0.1:%d' % PORT_SERVICE
DELAI_S = 300.0
# Les 3 phrases REELLES du livre 28, chapitre 20 (152 a 155 caracteres) : les
# memes que le banc de debit, pour que deux campagnes se comparent.
PHRASES = list(mesure.PHRASES)
VOIX_DEFAUT = '1770_1028_000036-0002'      # le narrateur de 22/11/63
PHRASES_DEFAUT = 3

# La respiration du lecteur entre deux phrases (frontend/app.js).
PAUSE_REQUETES_S = 0.30

# Le contexte du lecteur pour Kyutai : les 3 derniers mots (CONTEXTE_MOTS).
CONTEXTE_MOTS = 3

# Variante D : la graine est FIGEE (meme valeur pour les trois phrases) et la
# temperature passe a 0,6. Valeurs figees ici pour que deux campagnes se
# comparent.
GRAINE_BANC = 1234
TEMPERATURE_BASSE = 0.6

# Detection des silences : tranches de 20 ms, seuil a 2 % du pic, silence
# utile a partir de 60 ms (en dessous, c'est une occlusion, pas une frontiere).
PAS_SILENCE_S = 0.02
SEUIL_SILENCE_RELATIF = 0.02
SILENCE_MINI_S = 0.06
MARGE_COUPE_S = 0.04        # on coupe 40 ms DANS le silence (regle de Kyutai)

# Position estimee : 15 caracteres par seconde de lecture naturelle (le meme
# ordre de grandeur que le garde-fou du service).
CARACTERES_PAR_SECONDE = 15.0

# Le titre de chaque variante, ecrit UNE fois : il sert a la notice, a l'index
# et au bilan. Sans lui, les quatre morceaux de E se presenteraient comme
# quatre variantes differentes.
TITRES = {
    'A': "AUJOURD'HUI -- trois requetes separees, recollees a 0,30 s",
    'B': 'UN SEUL BLOC -- les phrases dans une seule requete',
    'C': "IL S'ECOUTE -- la phrase A sert de reference a B, puis B a C",
    'D': 'PARAMETRES FIGES -- graine %d et temperature %.2f'
         % (GRAINE_BANC, TEMPERATURE_BASSE),
    'E': 'LE BLOC DECOUPE -- ou tomberaient les frontieres de phrase',
    'F': 'CONTEXTE DE KYUTAI -- fin de la phrase + phrase, puis coupe',
}

# =============================================================
# LE SERVICE (lecture seule : on lui parle, on ne le modifie pas)
# =============================================================

def _sante():
    """L'etat du service. Refuse de partir s'il ne repond pas."""
    try:
        with urllib.request.urlopen(SERVICE + '/sante', timeout=15) as reponse:
            etat = json.loads(reponse.read().decode('utf-8'))
    except (urllib.error.URLError, OSError) as erreur:
        raise SystemExit(
            '\n  Le service Qwen ne repond pas sur le port %d (%s).\n'
            '  Double-clique sur qwentts_service\\DEMARRER_QWENTTS_CPP_GPU.bat,\n'
            '  puis relance ce banc.\n' % (PORT_SERVICE, type(erreur).__name__))
    if not etat.get('pret'):
        raise SystemExit('\n  Le service repond, mais le moteur charge encore. '
                         'Attends la fin du chargement.\n')
    # GARDE-FOU DE VERSION (25/10/2026) : la graine et la reference audio ont
    # ete ajoutees au service ce jour-la. Un service plus ancien les IGNORE en
    # silence -- la variante C ne serait pas celle qu'on croit, et le banc
    # mentirait sans le dire. On refuse donc net, en disant quoi faire.
    if 'graine' not in etat:
        raise SystemExit(
            '\n  Le service qui repond est PLUS ANCIEN que ce banc : il ne\n'
            '  connait ni la graine ni la reference audio (ajoutees le\n'
            '  25/10/2026).\n'
            '  Ferme sa fenetre, puis double-clique sur\n'
            '  qwentts_service\\DEMARRER_QWENTTS_CPP_GPU.bat, et relance le banc.\n')
    return etat


def _demander(texte, voix, graine=None, temperature=None, reference=None):
    """Une requete au moteur.

    Renvoie (wav brut, etiquettes du service, secondes de calcul,
    secondes d'empreinte de la reference ou 0.0).
    """
    corps = {'texte': texte, 'voix': voix}
    if graine is not None:
        corps['graine'] = int(graine)
    if temperature is not None:
        corps['temperature'] = float(temperature)
    if reference is not None:
        corps['reference_audio'] = base64.b64encode(
            reference['audio']).decode('ascii')
        corps['reference_texte'] = reference['texte']
        corps['garder_timbre'] = bool(reference.get('garder_timbre'))

    donnees = json.dumps(corps).encode('utf-8')
    requete = urllib.request.Request(
        SERVICE + '/tts', data=donnees,
        headers={'Content-Type': 'application/json'})
    debut = time.perf_counter()
    try:
        with urllib.request.urlopen(requete, timeout=DELAI_S) as reponse:
            wav = reponse.read()
            etiquettes = reponse.headers.get('X-NIMM-Etiquettes') or ''
            empreinte = reponse.headers.get('X-NIMM-Empreinte') or ''
    except urllib.error.HTTPError as erreur:
        detail = ''
        try:
            detail = (json.loads(erreur.read().decode('utf-8')) or {}).get(
                'erreur', '')
        except Exception:
            pass
        raise SystemExit('\n  Le moteur a refuse une requete (code %d%s).\n'
                         % (erreur.code, (' : ' + detail) if detail else ''))
    calcul = time.perf_counter() - debut
    try:
        cout_empreinte = float(empreinte) if empreinte else 0.0
    except ValueError:
        cout_empreinte = 0.0
    return wav, etiquettes, calcul, cout_empreinte


def _post_traiter(wav):
    """La chaine du lecteur, sauf vitesse et hauteur (neutres dans ce banc).

    Meme ordre que `synthesize_qwen` : queue rognee, niveau ramene dans la
    fourchette, fondu d'entree. C'est ce que Laurent entend dans le lecteur.
    """
    wav = audio_queue.rogner_queue_wav(wav)
    wav = audio_gain.normaliser_wav_parole(wav)
    return audio_gain.fondu_entree_wav(wav)


# =============================================================
# LE WAV : lire, ecrire, coller, mesurer
# =============================================================

def _samples(octets):
    """Un WAV 16 bits -> (echantillons float32 mono, taux)."""
    import numpy as np

    with wave.open(io.BytesIO(octets), 'rb') as lecture:
        canaux = lecture.getnchannels()
        largeur = lecture.getsampwidth()
        taux = lecture.getframerate()
        brut = lecture.readframes(lecture.getnframes())
    if largeur != 2:
        raise SystemExit("\n  WAV non 16 bits : ce banc n'en attend pas.\n")
    sons = np.frombuffer(brut, dtype='<i2').astype(np.float32) / 32768.0
    if canaux > 1:
        sons = sons.reshape(-1, canaux).mean(axis=1)
    return sons, taux


def _wav_depuis(sons, taux):
    """Des echantillons float32 -> un WAV mono 16 bits."""
    import numpy as np

    entier = np.clip(np.asarray(sons, dtype=np.float32), -1.0, 1.0)
    entier = (entier * 32767.0).astype('<i2')
    memoire = io.BytesIO()
    with wave.open(memoire, 'wb') as sortie:
        sortie.setnchannels(1)
        sortie.setsampwidth(2)
        sortie.setframerate(int(taux))
        sortie.writeframes(entier.tobytes())
    return memoire.getvalue()


def _duree(octets):
    with wave.open(io.BytesIO(octets), 'rb') as lecture:
        return lecture.getnframes() / float(lecture.getframerate() or 1)


def _coller(prises, pause_s=PAUSE_REQUETES_S):
    """Recolle des WAV (meme format) avec `pause_s` de silence entre eux."""
    with wave.open(io.BytesIO(prises[0]), 'rb') as premier:
        canaux = premier.getnchannels()
        largeur = premier.getsampwidth()
        taux = premier.getframerate()
    silence = b'\x00' * int(taux * pause_s) * canaux * largeur
    flux = io.BytesIO()
    with wave.open(flux, 'wb') as sortie:
        sortie.setnchannels(canaux)
        sortie.setsampwidth(largeur)
        sortie.setframerate(taux)
        for index, octets in enumerate(prises):
            if index:
                sortie.writeframes(silence)
            with wave.open(io.BytesIO(octets), 'rb') as prise:
                sortie.writeframes(prise.readframes(prise.getnframes()))
    return flux.getvalue()



# =============================================================
# LES SILENCES : couper sans manger de syllabe
# =============================================================

def _silences(sons, taux):
    """[(debut_s, fin_s)] des silences francs du signal (20 ms par tranche)."""
    import numpy as np

    pas = max(1, int(PAS_SILENCE_S * taux))
    nombre = len(sons) // pas
    if nombre <= 0:
        return []
    blocs = np.abs(np.asarray(sons[:nombre * pas],
                              dtype=np.float32)).reshape(nombre, pas)
    energie = np.sqrt((blocs ** 2).mean(axis=1))
    pic = float(energie.max())
    seuil = max(0.003, SEUIL_SILENCE_RELATIF * pic)
    muet = energie < seuil
    trous = []
    debut = None
    for index, valeur in enumerate(muet):
        if valeur and debut is None:
            debut = index
        elif not valeur and debut is not None:
            if (index - debut) * pas / float(taux) >= SILENCE_MINI_S:
                trous.append((debut * pas / float(taux),
                              index * pas / float(taux)))
            debut = None
    if (debut is not None
            and (nombre - debut) * pas / float(taux) >= SILENCE_MINI_S):
        trous.append((debut * pas / float(taux), nombre * pas / float(taux)))
    return trous


def _positions_attendues(textes, duree_s):
    """[(position_s, caracteres cumules)] des frontieres entre les phrases."""
    total = float(sum(len(t) for t in textes)) or 1.0
    positions = []
    cumul = 0
    for texte in textes[:-1]:
        cumul += len(texte)
        positions.append((duree_s * cumul / total, cumul))
    return positions


def _coupes_pour(octets, textes):
    """Ou couper un audio qui contient `textes` : (coupes, details, trous).

    Pour chaque frontiere attendue (au prorata des caracteres), on prend le
    silence franc le plus proche -- et jamais deux fois le meme silence.
    `details` = [(position attendue, coupe retenue, silence trouve ou None)].
    """
    sons, taux = _samples(octets)
    duree = len(sons) / float(taux)
    trous = _silences(sons, taux)
    restants = list(trous)
    coupes = []
    details = []
    for position, _cumul in _positions_attendues(textes, duree):
        if not restants:
            coupes.append(position)
            details.append((position, position, None))
            continue
        debut, fin = min(restants, key=lambda t: abs(t[0] - position))
        restants.remove((debut, fin))
        marge = min(MARGE_COUPE_S, (fin - debut) / 2.0)
        coupe = debut + marge
        coupes.append(coupe)
        details.append((position, coupe, (debut, fin)))
    return coupes, details, trous


def _decouper(octets, coupes):
    """Le WAV en morceaux, aux positions donnees (en secondes)."""
    sons, taux = _samples(octets)
    bornes = [0.0] + [max(0.0, c) for c in coupes] + [len(sons) / float(taux)]
    morceaux = []
    for index in range(len(bornes) - 1):
        debut = int(bornes[index] * taux)
        fin = int(bornes[index + 1] * taux)
        morceaux.append(_wav_depuis(sons[debut:fin], taux))
    return morceaux


def _enveloppe(sons, taux, duree_s=2.0):
    """L'enveloppe (energie par tranche de 20 ms) des `duree_s` premieres s."""
    import numpy as np

    pas = max(1, int(PAS_SILENCE_S * taux))
    nombre = min(len(sons) // pas, int(duree_s / PAS_SILENCE_S))
    if nombre <= 0:
        return np.zeros(1, dtype=np.float32)
    blocs = np.abs(np.asarray(sons[:nombre * pas],
                              dtype=np.float32)).reshape(nombre, pas)
    return np.sqrt((blocs ** 2).mean(axis=1))


def _correlation(a, b):
    """Correlation de deux enveloppes (1 = identiques, 0 = rien en commun)."""
    import numpy as np

    nombre = min(len(a), len(b))
    if nombre < 5:
        return 0.0
    premier = np.asarray(a[:nombre], dtype=np.float64)
    second = np.asarray(b[:nombre], dtype=np.float64)
    premier = premier - premier.mean()
    second = second - second.mean()
    denominateur = math.sqrt(float((premier * premier).sum())
                             * float((second * second).sum()))
    return (float((premier * second).sum()) / denominateur
            if denominateur else 0.0)


def _contexte_de(texte, mots=CONTEXTE_MOTS):
    """Les `mots` DERNIERS mots d'une phrase (la regle du lecteur pour Kyutai)."""
    morceaux = (texte or '').split()
    if mots <= 0 or not morceaux:
        return ''
    if len(morceaux) <= mots:
        return ' '.join(morceaux)
    return ' '.join(morceaux[-mots:])


def _joindre(etiquettes):
    """Les etiquettes du service, SANS doublon (trois requetes identiques n'ont
    pas besoin de dire trois fois la meme chose)."""
    return ' '.join(dict.fromkeys(etiquettes))


# =============================================================
# LE LOT : notice et index
# =============================================================

def _ecrire_notice(dossier, voix, etat, textes, lignes):
    """LISEZ-MOI.txt : ce qu'on ecoute, et comment l'ecouter."""
    contenu = '\n'.join([
        "LOT D'ECOUTE -- LA CONTINUITE ENTRE LES PHRASES (Qwen)",
        '=' * 74,
        '',
        'Fait le %s' % datetime.datetime.now().strftime('%d/%m/%Y a %H:%M'),
        'Moteur : %s -- %s -- %s'
        % (etat.get('moteur'), etat.get('appareil'), etat.get('variante')),
        'Voix   : %s' % voix,
        '',
        'LES TROIS PHRASES (reelles, consecutives -- livre 28, « 22/11/63 ») :',
        '',
    ] + ['  P%d : %s' % (numero, texte)
         for numero, texte in enumerate(textes, 1)] + [
        '',
        '-' * 74,
        'CE QUE CE LOT ESSAIE DE DEPARTAGER',
        '-' * 74,
        '',
        '  Tu entends des ruptures entre les phrases : « comme si la phrase',
        '  etait lue avec une intention differente ». Aujourd hui, chaque phrase',
        '  est une requete SEPAREE : le moteur repart a froid, avec un tirage',
        '  aleatoire (temperature 0,9). Voici ce que donnent six facons de faire.',
        '',
        '  A  AUJOURD HUI : trois requetes separees, recollees a 0,30 s.',
        '     (2 prises : le moteur est aleatoire, deux prises ne sonnent pas',
        '      pareil -- si un defaut ne sort qu une fois sur deux, c est lui.)',
        '',
        '  B  UN BLOC : les trois phrases dans UNE seule requete. Le moteur',
        '     entend ce qu il vient de dire et gere lui-meme la suite.',
        '     (2 prises, meme raison.)',
        '',
        '  C  IL S ECOUTE : la phrase A generee sert de REFERENCE de voix pour',
        '     B, puis B pour C. C est ton idee. Deux choses a surveiller : la',
        '     voix peut DERIVER (chaque phrase devient la reference de la',
        '     suivante) et le moteur peut RECOPIER le debut de A (il l a deja',
        '     fait sur des extraits de voix). Le cout du re-encodage est ecrit',
        '     dans index_ecoute.txt.',
        '',
        '  D  PARAMETRES FIGES : trois requetes separees, mais graine figee et',
        '     temperature 0,6. Controle : NIMM Voix a mesure 3/20 phrases vides',
        '     a 0,9 comme a 0,6 (0,3 en fait 8/20) -- on ecoute surtout si le',
        '     tirage aleatoire explique les ruptures.',
        '',
        '  E  LE BLOC DECOUPE : c est l audio de B, coupe en trois aux silences',
        '     les plus proches des frontieres attendues (aucune requete en plus).',
        '     But : le curseur du lecteur pourrait-il rester collant ? Ecoute',
        '     chaque morceau : il doit commencer sur le premier mot de la phrase,',
        '     sans syllabe mangee ni syllabe en trop. Le fichier recoupe a 0,30 s',
        '     montre ce que le lecteur jouerait avec ses pauses habituelles.',
        '',
        '  F  LE CONTEXTE GLISSANT DE KYUTAI : « fin de la phrase precedente +',
        '     phrase » dans une requete, puis on coupe au silence le plus proche',
        '     de la position attendue. Les requetes BRUTES sont dans F_brut/ :',
        '     c est la qu on entend le residu quand la coupe tombe mal.',
        '',
        '-' * 74,
        'LES FICHIERS',
        '-' * 74,
        '',
    ])
    contenu += '\n'.join(lignes)
    contenu += '\n' + '\n'.join([
        '',
        '-' * 74,
        'COMMENT ECOUTER',
        '-' * 74,
        '',
        'Prends-les dans l ordre (A, A, B, B, C, D, E, F), puis reviens sur',
        'celles qui t ont surpris. Le meme texte, la meme voix : seule la',
        'facon de demander change.',
        '',
        'Puis ecris ton verdict dans index_ecoute.txt (un bloc par variante).',
        '',
    ])
    (dossier / 'LISEZ-MOI.txt').write_text(contenu, encoding='utf-8')


def _ecrire_index(dossier, requetes, fichiers):
    """index_ecoute.txt : les requetes REELLES, les mesures, et la place du verdict."""
    lignes = [
        "INDEX D'ECOUTE -- a remplir par Laurent",
        '=' * 74,
        '',
        'Sous chaque bloc : ce qui a ete envoye au moteur (mot pour mot), ce que',
        'ca a coute, et ton verdict.',
        '',
    ]
    ordre = []
    for entree in fichiers:
        if entree['variante'] not in ordre:
            ordre.append(entree['variante'])
    for lettre in ordre:
        lignes.append('-' * 74)
        lignes.append('[%s] %s' % (lettre, TITRES.get(lettre, '')))
        lignes.append('')
        for numero, demande in requetes.get(lettre, []):
            lignes.append('     requete %s : « %s »' % (numero, demande))
        lignes.append('')
        for entree in fichiers:
            if entree['variante'] != lettre:
                continue
            lignes.append('     %-32s %6.2f s   %-26s %s'
                          % (entree['nom'], entree['duree'],
                             entree['mesure'], entree['etiquettes']))
            if entree.get('note'):
                lignes.append('        %s' % entree['note'])
        lignes.append('')
        lignes.append('     ton verdict : ..................................................')
        lignes.append('                   ..................................................')
        lignes.append('')
    (dossier / 'index_ecoute.txt').write_text('\n'.join(lignes),
                                              encoding='utf-8')


# =============================================================
# LE PROGRAMME
# =============================================================

def _enregistrer(dossier, fichiers, nom, audio, variante, titre, calcul,
                 etiquettes='', note=''):
    """Ecrit un fichier du lot et tient le bilan (une entree par fichier)."""
    (dossier / nom).write_bytes(audio)
    duree = _duree(audio)
    ratio = (duree / calcul) if calcul else 0.0
    # Un fichier qui ne vient d'AUCUNE requete (le decoupage de B) n'a pas de
    # temps de calcul : on le DIT, plutot que d'afficher un x0,00 trompeur.
    mesure_txt = (('calcul %5.1f s   x%.2f' % (calcul, ratio)) if calcul
                  else 'reutilise (audio de B)')
    fichiers.append({'variante': variante, 'titre': titre, 'nom': nom,
                     'duree': duree, 'calcul': calcul, 'ratio': ratio,
                     'mesure': mesure_txt,
                     'etiquettes': ('[%s]' % etiquettes) if etiquettes else '',
                     'note': note})
    print('  %-32s %6.2f s   %-26s %s'
          % (nom, duree, mesure_txt,
             ('[%s]' % etiquettes) if etiquettes else ''))
    return duree


def main():
    analyseur = argparse.ArgumentParser(
        description='La continuite entre les phrases, a l oreille de Laurent.')
    analyseur.add_argument('--voix', default=VOIX_DEFAUT,
                           help='identifiant de voix du service (defaut : %s)'
                                % VOIX_DEFAUT)
    analyseur.add_argument('--phrases', type=int, default=PHRASES_DEFAUT,
                           help='nombre de phrases, de 2 a %d (defaut : %d)'
                                % (len(PHRASES), PHRASES_DEFAUT))
    analyseur.add_argument('--tirages', type=int, default=2,
                           help='prises pour A et B (defaut : 2)')
    analyseur.add_argument('--dossier', default='',
                           help='dossier de lot (defaut : un dossier date)')
    analyseur.add_argument('--garder-timbre', action='store_true',
                           help='variante C : garder le timbre du catalogue et '
                                'ne prendre que les codes de l audio fourni')
    analyseur.add_argument('--sans-chauffe', action='store_true',
                           help='ne pas payer la chauffe (la 1re phrase d une '
                                'voix coute son empreinte)')
    analyseur.add_argument('--service', default='',
                           help='adresse du service (defaut : celui du port %d).'
                                ' Sert aux essais a froid, sur un faux service'
                                % PORT_SERVICE)
    options = analyseur.parse_args()

    global SERVICE
    if options.service:
        SERVICE = options.service.rstrip('/')

    if not 2 <= options.phrases <= len(PHRASES):
        raise SystemExit('ARRET : --phrases doit etre entre 2 et %d.'
                         % len(PHRASES))
    if options.tirages < 1:
        raise SystemExit('ARRET : --tirages doit valoir au moins 1.')

    etat = _sante()
    textes = [_clean_text(texte, ponctuation_libre=True)
              for texte in PHRASES[:options.phrases]]
    if len(textes) < 2:
        raise SystemExit('ARRET : aucune phrase exploitable.')

    horodatage = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    dossier = (Path(options.dossier) if options.dossier
               else ICI / ('ecoute_continuite_' + horodatage))
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / 'F_brut').mkdir(parents=True, exist_ok=True)

    print('')
    print('=' * 74)
    print('LA CONTINUITE ENTRE LES PHRASES -- banc Qwen')
    print('=' * 74)
    print('  moteur : %s -- %s -- %s'
          % (etat.get('moteur'), etat.get('appareil'), etat.get('variante')))
    print('  voix   : %s' % options.voix)
    print('  phrases: %d, %d tirages pour A et B'
          % (len(textes), options.tirages))
    print('  lot    : %s' % dossier)
    appareil = str(etat.get('appareil') or '')
    if 'carte' not in appareil.lower():
        print('')
        print('  ATTENTION : le moteur tourne sur « %s ». Les TEMPS mesures'
              % appareil)
        print('              seront ceux du processeur ; le SON, lui, se compare')
        print('              quand meme.')
    try:
        temperature_service = float(etat.get('temperature') or 0.9)
    except (TypeError, ValueError):
        temperature_service = 0.9
    if abs(temperature_service - 0.9) > 1e-6:
        print('')
        print('  ATTENTION : le service tourne a temperature %.2f, or la'
              % temperature_service)
        print('              variante A doit representer « aujourd hui » (0,9).')

    fichiers = []
    requetes = {}

    # --- la chauffe : la premiere phrase d'une voix paie son empreinte -------
    if not options.sans_chauffe:
        debut = time.perf_counter()
        _demander(textes[0], options.voix)
        print('')
        print('  chauffe faite en %.1f s (non comptee : empreinte de la voix)'
              % (time.perf_counter() - debut))

    # --- A : aujourd hui ----------------------------------------------------
    print('')
    print("A) AUJOURD'HUI -- trois requetes separees, recollees a 0,30 s")
    bruts_A = []
    for tirage in range(1, options.tirages + 1):
        prises, bruts, calcul, etiquettes, demandes = [], [], 0.0, [], []
        for numero, texte in enumerate(textes, 1):
            brut, etiq, cout, _empreinte = _demander(texte, options.voix)
            prises.append(_post_traiter(brut))
            bruts.append(brut)
            calcul += cout
            if etiq:
                etiquettes.append(etiq)
            demandes.append((numero, texte))
        audio = _coller(prises)
        if tirage == 1:
            bruts_A = bruts
        requetes['A'] = demandes
        _enregistrer(dossier, fichiers, 'A%d_aujourdhui.wav' % tirage, audio,
                     'A', 'AUJOURD HUI -- trois requetes separees', calcul,
                     _joindre(etiquettes))

    # --- B : un bloc --------------------------------------------------------
    print('')
    print('B) UN SEUL BLOC -- les phrases dans une seule requete')
    bloc = ' '.join(textes)
    requetes['B'] = [(1, bloc)]
    audio_B1 = None
    for tirage in range(1, options.tirages + 1):
        brut, etiq, calcul, _empreinte = _demander(bloc, options.voix)
        audio = _post_traiter(brut)
        if tirage == 1:
            audio_B1 = audio
        _enregistrer(dossier, fichiers, 'B%d_un_bloc.wav' % tirage, audio,
                     'B', 'UN SEUL BLOC -- une requete pour les trois phrases',
                     calcul, etiq)

    # --- C : il s'ecoute ----------------------------------------------------
    print('')
    print("C) IL S'ECOUTE -- la phrase A sert de reference a B, puis B a C")
    prises, calcul, etiquettes, demandes = [], 0.0, [], []
    total_empreinte = 0.0
    reference = None
    brut_c2 = None
    for numero, texte in enumerate(textes, 1):
        brut, etiq, cout, empreinte = _demander(texte, options.voix,
                                                reference=reference)
        prises.append(_post_traiter(brut))
        calcul += cout
        total_empreinte += empreinte
        if etiq:
            etiquettes.append(etiq)
        if numero == 2:
            brut_c2 = brut
        demandes.append((numero,
                         ('[reference : la phrase P%d generee] ' % (numero - 1)
                          + texte) if numero > 1 else texte))
        reference = {'audio': brut, 'texte': texte,
                     'garder_timbre': options.garder_timbre}
    audio = _coller(prises)
    requetes['C'] = demandes
    note_c = ("cout de l'empreinte de la reference : %.1f s au total -- c'est ce "
              "que cette piste ajoute par phrase" % total_empreinte)
    if brut_c2 is not None and len(bruts_A) >= 2:
        sons_c2, taux = _samples(brut_c2)
        enveloppe_c2 = _enveloppe(sons_c2, taux)
        sons_a1, _ = _samples(bruts_A[0])
        sons_a2, _ = _samples(bruts_A[1])
        corr_p1 = _correlation(enveloppe_c2, _enveloppe(sons_a1, taux))
        corr_p2 = _correlation(enveloppe_c2, _enveloppe(sons_a2, taux))
        if corr_p1 >= 0.75 and corr_p1 > corr_p2 + 0.15:
            verdict = 'RECOPIE probable du debut de la phrase P1'
        elif corr_p1 >= 0.55 and corr_p1 > corr_p2 + 0.10:
            verdict = 'recopie possible du debut de la phrase P1'
        else:
            verdict = 'pas de recopie nette du debut de la phrase P1'
        note_c += ('\n        recopie : correlation avec le debut de P1 %.2f, '
                   'avec P2 seule %.2f -> %s' % (corr_p1, corr_p2, verdict))
        print('  -> %s (P1 %.2f / P2 %.2f)' % (verdict, corr_p1, corr_p2))
    _enregistrer(dossier, fichiers, 'C_reference_audio.wav', audio, 'C',
                 "IL S'ECOUTE -- la phrase A sert de reference a B", calcul,
                 _joindre(etiquettes), note_c)

    # --- D : parametres figes ----------------------------------------------
    print('')
    print('D) PARAMETRES FIGES -- graine %d et temperature %.2f'
          % (GRAINE_BANC, TEMPERATURE_BASSE))
    prises, calcul, etiquettes, demandes = [], 0.0, [], []
    for numero, texte in enumerate(textes, 1):
        brut, etiq, cout, _empreinte = _demander(
            texte, options.voix, graine=GRAINE_BANC,
            temperature=TEMPERATURE_BASSE)
        prises.append(_post_traiter(brut))
        calcul += cout
        if etiq:
            etiquettes.append(etiq)
        demandes.append((numero, texte))
    requetes['D'] = demandes
    _enregistrer(dossier, fichiers, 'D_graine_et_06.wav', _coller(prises), 'D',
                 'PARAMETRES FIGES -- graine %d, temperature %.2f'
                 % (GRAINE_BANC, TEMPERATURE_BASSE), calcul,
                 _joindre(etiquettes))

    # --- E : le bloc decoupe ------------------------------------------------
    print('')
    print('E) LE BLOC DECOUPE -- ou tomberaient les frontieres de phrase ?')
    if audio_B1:
        coupes, details, _trous = _coupes_pour(audio_B1, textes)
        morceaux = _decouper(audio_B1, coupes)
        for numero, morceau in enumerate(morceaux, 1):
            _enregistrer(dossier, fichiers, 'E_B_decoupe_%d.wav' % numero,
                         morceau, 'E',
                         'LE BLOC DECOUPE -- morceau %d' % numero, 0.0)
        _enregistrer(dossier, fichiers, 'E_B_recoupe_300ms.wav',
                     _coller(morceaux), 'E',
                     'LE BLOC DECOUPE -- recoupe avec les pauses du lecteur',
                     0.0)
        for numero, (position, coupe, silence) in enumerate(details, 1):
            if silence is None:
                texte_detail = ('frontiere %d : AUCUN silence trouve, coupe au '
                                'prorata a %.2f s' % (numero, coupe))
            else:
                texte_detail = ('frontiere %d : attendue a %.2f s, coupee a '
                                '%.2f s dans un silence de %.2f s'
                                % (numero, position, coupe,
                                   silence[1] - silence[0]))
            print('  %s' % texte_detail)
        requetes['E'] = [(1, 'aucune requete : c\'est l\'audio de B1')]

    # --- F : le contexte de Kyutai -----------------------------------------
    print('')
    print('F) LE CONTEXTE DE KYUTAI -- fin de la phrase precedente + phrase')
    prises, calcul, etiquettes, demandes = [], 0.0, [], []
    for numero, texte in enumerate(textes, 1):
        contexte = _contexte_de(textes[numero - 2]) if numero > 1 else ''
        demande = (contexte + ' ' + texte).strip() if contexte else texte
        brut, etiq, cout, _empreinte = _demander(demande, options.voix)
        calcul += cout
        if etiq:
            etiquettes.append(etiq)
        if contexte:
            (dossier / 'F_brut' / ('F%d_brut.wav' % numero)).write_bytes(brut)
            coupes, details, _trous = _coupes_pour(brut, [contexte, texte])
            coupe = details[0][1]
            silence = details[0][2]
            morceaux = _decouper(brut, [coupe])
            tail = morceaux[1] if len(morceaux) > 1 else brut
            if silence is None:
                detail = ('P%d : aucun silence trouve -- coupe au prorata a '
                          '%.2f s, la coupe est peut-etre au milieu d\'un mot'
                          % (numero, coupe))
                print('  %s' % detail)
            else:
                detail = ('P%d : coupe a %.2f s (silence de %.2f s) pour '
                          '%.2f s de phrase attendue'
                          % (numero, coupe, silence[1] - silence[0],
                             len(texte) / CARACTERES_PAR_SECONDE))
                print('  %s' % detail)
            requetes.setdefault('F', []).append(
                (numero, 'contexte « %s » + phrase « %s »' % (contexte, texte)))
        else:
            tail = brut
            requetes.setdefault('F', []).append(
                (numero, texte + '   (1re phrase : pas de contexte)'))
        prises.append(_post_traiter(tail))
    _enregistrer(dossier, fichiers, 'F_contexte_texte.wav', _coller(prises), 'F',
                 'CONTEXTE DE KYUTAI -- fin de la phrase + phrase, puis coupe',
                 calcul, _joindre(etiquettes))

    # --- le bilan, la notice, l'index --------------------------------------
    lignes_notice = ['  %-32s %6.2f s  %s'
                     % (entree['nom'], entree['duree'], entree['etiquettes'])
                     for entree in fichiers]
    _ecrire_notice(dossier, options.voix, etat, textes, lignes_notice)
    _ecrire_index(dossier, requetes, fichiers)
    (ICI / '_dernier_lot_continuite.txt').write_text(str(dossier),
                                                     encoding='utf-8')

    print('')
    print('=' * 74)
    print('BILAN (le x temps reel est le chiffre qui dit si le moteur suit)')
    print('=' * 74)
    vus = []
    for entree in fichiers:
        if entree['variante'] in vus:
            continue
        vus.append(entree['variante'])
        lignes = [e for e in fichiers if e['variante'] == entree['variante']]
        duree = sum(e['duree'] for e in lignes)
        calcul = sum(e['calcul'] for e in lignes)
        print('  %s  %-52s %6.1f s d\'audio  %5.1f s de calcul'
              % (entree['variante'],
                 TITRES.get(entree['variante'], '')[:52], duree, calcul))
    print('')
    print('=' * 74)
    print("C'EST PRET")
    print('=' * 74)
    print('  %d fichiers dans : %s' % (len(fichiers), dossier))
    print('')
    print('  A FAIRE MAINTENANT :')
    print('    - glisser ce dossier sur test_voix\\OUVRIR_UN_LOT_POUR_ECOUTER.bat')
    print('    - ecouter A, A, B, B, C, D, E, F, dans cet ordre')
    print('    - remplir index_ecoute.txt (un verdict par bloc)')
    print('')
    print('  Les requetes envoyees sont recopiees mot pour mot dans '
          'index_ecoute.txt.')
    print('')
    return 0


if __name__ == '__main__':
    sys.exit(main())

