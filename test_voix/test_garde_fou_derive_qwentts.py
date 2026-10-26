# -*- coding: utf-8 -*-
"""
Garde-fou de DERIVE du service Qwen3-TTS (renforce le 01/10/2026).

Ce qu'il verifie, SANS charger le moteur (la bibliotheque du moteur est importee
DANS une fonction, pas au niveau du module) :

  1. le plafond d'images `plafond_pour` : proportionnel a la longueur du texte,
     borne dur a 540 images = 43,2 s -- la mesure du 01/10/2026 chez NIMM Voix ;
  2. une phrase NORMALE passe telle quelle, sans etre touchee ;
  3. une phrase qui DERIVE (la sortie atteint le plafond : le moteur n'a pas
     trouve son jeton de fin) est RELANCEE **coupee en deux** : c'est la longueur
     qui cause la derive, donc relancer la phrase entiere a peu de chances de
     faire mieux ;
  4. une phrase dont la 1re sortie est VIDE (silence) est relancee a l'identique ;
  5. la GRAINE et la TEMPERATURE d'une requete arrivent bien au moteur (ajout du
     25/10/2026 pour le banc de continuite) ;
  6. une REFERENCE envoyee par le client (banc de continuite) devient bien la
     reference de voix : son texte l'accompagne, et `garder_timbre` conserve le
     timbre du catalogue tout en prenant les codes de la reference ;
  7. ce passage se fait bien par le VRAI serveur HTTP (routeur et JSON), sur un
     port libre et avec le moteur factice ;
  8. le CONTEXTE GLISSANT (26/10/2026) : « contexte + phrase » est demande en UNE
     prise, et la phrase seule est gardee (coupee dans le silence) ;
  9. quand aucun silence franc ne suit le contexte, la phrase est REF AITE sans
     contexte (etiquette `repli_contexte`) -- jamais d'audio douteux ;
 10. `NIMM_QWEN_CONTEXTE=0` remet le comportement d'avant (contexte ignore).

Le faux moteur rend des blocs de la duree demandee : aucun vrai calcul, aucune
empreinte, aucun modele. Le test ne touche ni aux voix, ni a la base.
"""
import io
import sys
import wave
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(RACINE / "qwentts_service"))

import numpy as np                      # noqa: E402
import servir_qwentts_cpp as service    # noqa: E402

ECHECS = 0


def verifier(nom, condition, detail=''):
    global ECHECS
    if condition:
        print('  OK    ' + nom)
    else:
        print('  ECHEC ' + nom + ('  -> ' + str(detail) if detail else ''))
        ECHECS += 1


class FauxMoteur:
    """Rend un bloc de la duree demandee, une duree par generation.

    Depuis le 25/10/2026 il NOTE aussi ce qu'on lui passe pour la graine et la
    temperature : c'est ce qui permet de verifier que le service les transmet
    vraiment au moteur (banc de continuite), sans charger de modele.
    """

    def __init__(self, durees):
        self.durees = list(durees)
        self.appels = 0
        self.graines = []
        self.temperatures = []
        self.references = []

    def stream(self, text=None, lang=None, ref_spk_emb=None, ref_codes=None,
               ref_text=None, max_new_tokens=None, temperature=None,
               seed=None):
        duree = self.durees[min(self.appels, len(self.durees) - 1)]
        self.appels += 1
        self.graines.append(seed)
        self.temperatures.append(temperature)
        self.references.append((ref_spk_emb, ref_codes, ref_text))
        taux = 24000
        # Amplitude 0,5 : au-dessus du seuil de silence du service (0,01), sinon
        # la phrase serait prise pour un SILENCE et non pour une derive.
        yield np.full(int(duree * taux), 0.5, dtype=np.float32), taux

    def extract_voice_ref(self, audio):
        """Une fausse empreinte : timbre et codes RECONNAISSABLES (banc)."""
        self.references.append(('extract', len(audio)))
        spk = np.full(4, 9.0, dtype=np.float32)
        codes = np.full((2, 5), 7, dtype=np.int32)      # 2 codes, 5 images

        class Empreinte:
            ref_spk_emb = spk
            ref_codes = codes

        return Empreinte()


def preparer(durees):
    """Branche un faux moteur et une voix en cache. Rend le faux moteur."""
    moteur = FauxMoteur(durees)
    service._moteur = moteur
    service._voix_cache = {"essai": (Path("_inexistant.wav"), "texte de reference")}
    # Le timbre et les codes du CATALOGUE sont reconnaissables (zeros) : c'est ce
    # qui permet de dire, a la fin, d'ou viennent ceux qui ont servi.
    service._empreintes = {"essai": (np.zeros(4, dtype=np.float32),
                                     np.zeros((2, 3), dtype=np.int32))}
    return moteur


class FauxMoteurContexte:
    """Un signal STRUCTURE : silence de tete, « contexte », pause, « phrase ».

    Le silence de tete (0,30 s) est celui que le moteur pose vraiment, et c'est
    lui qui trompait l'estimation au prorata (mesure du 26/10/2026). La pause
    apres le contexte est reglable : c'est elle qui decide si la coupe est sure
    (>= 0,25 s) ou non (repli).
    """

    def __init__(self, pause_apres_contexte=0.50):
        self.pause = pause_apres_contexte
        self.textes = []

    def stream(self, text=None, lang=None, ref_spk_emb=None, ref_codes=None,
               ref_text=None, max_new_tokens=None, temperature=None,
               seed=None):
        self.textes.append(text)
        taux = 24000

        def son(duree):
            return np.full(int(duree * taux), 0.30, dtype=np.float32)

        def trou(duree):
            return np.zeros(int(duree * taux), dtype=np.float32)

        yield np.concatenate([trou(0.30), son(0.80), trou(self.pause),
                              son(2.00), trou(0.20)]), taux


def preparer_contexte(pause_apres_contexte=0.50):
    """Branche le faux moteur STRUCTURE. Rend le moteur."""
    moteur = FauxMoteurContexte(pause_apres_contexte)
    service._moteur = moteur
    service._voix_cache = {"essai": (Path("_inexistant.wav"), "texte de reference")}
    service._empreintes = {"essai": (np.zeros(4, dtype=np.float32),
                                     np.zeros((2, 3), dtype=np.int32))}
    return moteur


def duree_du_wav(octets):
    with wave.open(io.BytesIO(octets), "rb") as f:
        return f.getnframes() / float(f.getframerate() or 1)


def _verifier_le_serveur_http():
    """Le VRAI routeur du service, sur un port libre, avec le moteur factice.

    Pourquoi ce detour : le banc de continuite parle au service par HTTP. Si le
    seul point casse est le passage JSON (graine, temperature, reference en
    base64), le test en memoire ne le verrait pas. Ici, un vrai serveur repond,
    et on lui envoie exactement ce que le banc envoie -- mais avec un moteur
    factice : aucun modele n'est charge, et le moteur de Laurent n'est pas
    touche (ce serveur ecoute sur un port libre, pas sur 8086).
    """
    import base64
    import json
    import threading
    import urllib.error
    import urllib.request

    moteur = preparer([1.0])
    service._infos['pret'] = True
    serveur = service.ServiceQwentts(('127.0.0.1', 0), service.Repondeur)
    port = serveur.server_address[1]
    threading.Thread(target=serveur.serve_forever, daemon=True).start()

    reference_wav = service._wav_depuis_pcm(
        np.full(2400, 0.2, dtype=np.float32), 24000)

    def poster(corps):
        donnees = json.dumps(corps).encode('utf-8')
        requete = urllib.request.Request(
            'http://127.0.0.1:%d/tts' % port, data=donnees,
            headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(requete, timeout=30) as reponse:
            return (reponse.read(),
                    reponse.headers.get('X-NIMM-Etiquettes') or '',
                    reponse.headers.get('X-NIMM-Empreinte') or '')

    try:
        audio, etiquettes, empreinte = poster(
            {'texte': 'Bonjour.', 'voix': 'essai', 'graine': 4321,
             'temperature': 0.6})
        verifier('le service repond un WAV', audio[:4] == b'RIFF', audio[:4])
        verifier('la graine arrive au moteur', moteur.graines[-1] == 4321,
                 moteur.graines[-1])
        verifier('la temperature arrive au moteur',
                 moteur.temperatures[-1] == 0.6, moteur.temperatures[-1])
        verifier("les etiquettes disent la graine", 'graine4321' in etiquettes,
                 etiquettes)

        audio, etiquettes, empreinte = poster(
            {'texte': 'Bonjour.', 'voix': 'essai',
             'reference_audio': base64.b64encode(reference_wav).decode('ascii'),
             'reference_texte': 'la phrase A', 'garder_timbre': True})
        verifier('la reference est acceptee', audio[:4] == b'RIFF', audio[:4])
        verifier('les etiquettes disent la reference',
                 'ref_audio' in etiquettes, etiquettes)
        verifier("le cout de l'empreinte revient dans l'en-tete",
                 empreinte != '', empreinte)

        try:
            poster({'texte': 'Bonjour.', 'voix': 'essai',
                    'reference_audio': base64.b64encode(reference_wav).decode('ascii')})
            verifier('une reference SANS texte est refusee', False, 'acceptee')
        except urllib.error.HTTPError as erreur:
            verifier('une reference SANS texte est refusee (code 400)',
                     erreur.code == 400, erreur.code)
    finally:
        serveur.shutdown()
        serveur.server_close()


def main():
    print('')
    print('=' * 66)
    print(' GARDE-FOU DE DERIVE -- service Qwen3-TTS')
    print('=' * 66)

    print('')
    print("1) le plafond d'images est proportionnel, borne dur a 540")
    verifier('duree attendue : plancher de 8 s',
             service.duree_attendue('') == 8.0, service.duree_attendue(''))
    verifier('plafond court : 250 images',
             service.plafond_pour('a' * 14) == 250,
             service.plafond_pour('a' * 14))
    verifier('plafond long : borne dur a 540 images',
             service.plafond_pour('a' * 4000) == 540,
             service.plafond_pour('a' * 4000))
    verifier('une sortie de 163,84 s est une DERIVE',
             service.sortie_derivee(163.84, 'Oui, je suis la.') is True)
    verifier("une sortie de 2 s n'est pas une derive",
             service.sortie_derivee(2.0, 'Oui, je suis la.') is False)

    texte = 'Oui, je suis la.'

    print('')
    print('2) une phrase NORMALE passe telle quelle')
    preparer([2.0])
    _wav, duree, _vram, etiquettes = service.generer_wav(texte, 'essai')
    verifier('la duree rendue est celle du moteur (2 s)',
             abs(duree - 2.0) < 0.05, duree)
    verifier('aucune etiquette de derive', etiquettes == '', etiquettes)

    print('')
    print('3) une phrase qui DERIVE est relancee COUPEE EN DEUX')
    texte_long = ('Il marchait dans la rue sans regarder personne, et le vent '
                  'portait au loin le bruit des voitures qui passaient.')
    moteur = preparer([163.84, 2.0, 2.0])
    _wav, duree, _vram, etiquettes = service.generer_wav(texte_long, 'essai')
    verifier('trois appels au moteur (1 entiere + 2 moities)',
             moteur.appels == 3, moteur.appels)
    verifier("l'etiquette dit 'derivee'", 'derivee' in etiquettes, etiquettes)
    verifier("l'etiquette dit 'coupee_en_deux'",
             'coupee_en_deux' in etiquettes, etiquettes)
    verifier('les deux moities plus 0,10 s de silence (4,1 s)',
             abs(duree - 4.1) < 0.1, duree)

    print('')
    print("4) une sortie VIDE (silence) est relancee a l'identique")
    moteur = preparer([0.0, 1.5])
    _wav, duree, _vram, etiquettes = service.generer_wav(texte, 'essai')
    verifier('la reprise apres un silence rend la phrase (1,5 s)',
             abs(duree - 1.5) < 0.05, duree)
    verifier("l'etiquette dit 'vide_relancee'",
             'vide_relancee' in etiquettes, etiquettes)
    verifier('deux appels au moteur', moteur.appels == 2, moteur.appels)

    print('')
    print('5) la GRAINE et la TEMPERATURE transmises au moteur (25/10/2026)')
    moteur = preparer([1.0])
    service.generer_wav(texte, 'essai')
    verifier('sans demande : la graine du service (-1 = aleatoire)',
             moteur.graines == [-1], moteur.graines)
    verifier('sans demande : la temperature du service',
             moteur.temperatures == [service.TEMPERATURE], moteur.temperatures)
    moteur = preparer([1.0])
    service.generer_wav(texte, 'essai', graine=1234, temperature=0.6)
    verifier('graine figee : transmise telle quelle',
             moteur.graines == [1234], moteur.graines)
    verifier('temperature d essai : transmise telle quelle',
             moteur.temperatures == [0.6], moteur.temperatures)

    print('')
    print('6) une REFERENCE envoyee par le client devient la voix de reference')
    # Un petit WAV 24 kHz mono, fabrique par le service lui-meme.
    reference_wav = service._wav_depuis_pcm(
        np.full(2400, 0.2, dtype=np.float32), 24000)
    mesures = {}
    moteur = preparer([1.0])
    service.generer_wav(texte, 'essai', mesures=mesures,
                        reference={'audio': reference_wav,
                                   'texte': 'la phrase A',
                                   'garder_timbre': False})
    spk, codes, texte_reference = moteur.references[-1]
    verifier("le texte de la reference est celui du client",
             texte_reference == 'la phrase A', texte_reference)
    verifier("le TIMBRE vient de la reference (pas du catalogue)",
             spk is not None and float(np.asarray(spk).max()) == 9.0, spk)
    verifier("les CODES viennent de la reference",
             codes is not None and int(np.asarray(codes).max()) == 7, codes)
    verifier("le cout de l'empreinte est mesure", 'empreinte_s' in mesures,
             mesures)

    moteur = preparer([1.0])
    service.generer_wav(texte, 'essai',
                        reference={'audio': reference_wav,
                                   'texte': 'la phrase A',
                                   'garder_timbre': True})
    spk, codes, _texte = moteur.references[-1]
    verifier("garder_timbre : le TIMBRE du catalogue est garde",
             spk is not None and float(np.asarray(spk).max()) == 0.0, spk)
    verifier("garder_timbre : les CODES viennent quand meme de la reference",
             codes is not None and int(np.asarray(codes).max()) == 7, codes)

    print('')
    print('7) le POST /tts transmet bien tout cela (VRAI serveur, moteur factice)')
    _verifier_le_serveur_http()

    print('')
    print('8) le CONTEXTE GLISSANT : « contexte + phrase », puis on coupe (26/10/2026)')
    moteur = preparer_contexte(0.50)
    _wav, duree, _vram, etiquettes = service.generer_wav(
        texte, 'essai', contexte='trois derniers mots')
    verifier("une seule prise au moteur, avec le contexte", len(moteur.textes) == 1,
             moteur.textes)
    verifier('la demande envoyee commence par le contexte',
             moteur.textes and moteur.textes[0].startswith('trois derniers mots'),
             moteur.textes)
    verifier("l'etiquette dit 'contexte'", 'contexte' in etiquettes, etiquettes)
    verifier('aucun repli', 'repli_contexte' not in etiquettes, etiquettes)
    # 3,80 s au total ; la coupe tombe a 1,54 s (1,60 s - 0,06 s) -> 2,26 s.
    verifier('la phrase seule est gardee (2,26 s)', abs(duree - 2.26) < 0.08, duree)

    print('')
    print('9) pas de silence franc apres le contexte -> phrase refaite SANS')
    moteur = preparer_contexte(0.10)
    _wav, duree, _vram, etiquettes = service.generer_wav(
        texte, 'essai', contexte='trois derniers mots')
    verifier("l'etiquette dit 'repli_contexte'", 'repli_contexte' in etiquettes,
             etiquettes)
    verifier('deux prises : avec, puis sans contexte', len(moteur.textes) == 2,
             moteur.textes)
    verifier('la seconde prise est la phrase SEULE',
             moteur.textes and moteur.textes[1] == texte, moteur.textes)
    # Le faux moteur rend 3,40 s avec une pause de 0,10 s (0,30+0,80+0,10+2,00+0,20)
    verifier('la prise entiere est gardee (3,40 s)', abs(duree - 3.40) < 0.08,
             duree)

    print('')
    print('10) NIMM_QWEN_CONTEXTE=0 : le contexte est ignore (comme avant)')
    service.CONTEXTE_ACTIF = False
    try:
        moteur = preparer_contexte(0.50)
        _wav, duree, _vram, etiquettes = service.generer_wav(
            texte, 'essai', contexte='trois derniers mots')
        verifier('la demande envoyee est la phrase SEULE',
                 moteur.textes == [texte], moteur.textes)
        verifier('aucune etiquette de contexte', 'contexte' not in etiquettes,
                 etiquettes)
    finally:
        service.CONTEXTE_ACTIF = True

    print('')
    print('=' * 66)
    print('TOUT EST OK' if ECHECS == 0
          else '%d VERIFICATION(S) EN ECHEC' % ECHECS)
    print('=' * 66)
    return 0 if ECHECS == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
