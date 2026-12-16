# -*- coding: utf-8 -*-
"""Lance TOUS les tests de l'atelier, et ne garde que l'essentiel.

Pourquoi cet outil (21/09/2026) : les tests se lançaient un par un, à la main --
et sous PowerShell, la moindre ligne écrite sur `stderr` fait croire à un échec
de la commande. Ici l'exécution est faite par Python, donc le **code de sortie**
est la seule vérité : « OK » veut dire OK.

Ce qu'il lance :
  - tous les `test_voix/test_*.js` (avec `node`) ;
  - les tests Python de la liste ci-dessous, ceux qui ne demandent ni moteur ni
    serveur particulier (les autres se lancent à la main, voir LIRE_MOI.md).

Usage : python test_voix/lancer_tous_les_tests.py
Double-clic : LANCER_TOUS_LES_TESTS.bat (même dossier)
"""

import io
import subprocess
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DOSSIER = Path(__file__).resolve().parent
RACINE = DOSSIER.parent

TESTS_PY = [
    "test_ids_ecran.py", "test_lire_moi.py",
    # Ajoute le 19/10/2026 : la fenetre « corriger le texte des voix » doit
    # afficher les PRENOMS (« Theodore (Homme002) ») et inclure Maya, qui vit
    # dans le fichier prive. Sans ce test, un retour au texte d'avant remettrait
    # des noms de fichiers et ferait disparaitre Maya sans que rien ne le dise.
    "test_outil_ecoute_prenoms.py",
    # Ajoute le 19/10/2026 : les neuf textes corriges par Laurent doivent etre
    # ceux que le service lit vraiment (public + prive), et Maya doit rester
    # dans le prive. Le CSV d'oreille est la source de verite.
    "test_corrections_voix_appliquees.py",
    "test_import_main.py",
    # Ajoute le 24/10/2026 : le CATALOGUE et le DISQUE doivent dire la meme
    # chose, pour les cinq familles a fichiers de reference (qwen, kyutai,
    # xtts, neutts, pocket). Une voix au catalogue sans fichier rend un
    # personnage MUET ; un fichier sans entree au catalogue donne une voix
    # INVISIBLE dans les menus (elle peut deja etre attribuee a un livre, donc
    # on l'entend sans pouvoir la choisir) ; et sans texte, qwen et neutts
    # refusent la voix. Lecture seule, rien a allumer.
    "test_coherence_voix.py",
    "test_pas_de_secrets.py", "test_reparer_moteurs.py",
    "test_prononciation_kokoro.py", "test_bascule_moteur.py",
    "test_start_moteur.py", "test_decoupage_phrases.py",
    # Ajoute le 18/11/2026 : le RECOLLAGE des petits morceaux (guillemet fermant
    # isole, « 1. », « Va. », « Il… »). Le decoupage les JETAIT -- 5 115
    # guillemets fermants perdus sur quatre livres, visibles a l'ecran. Ce test
    # compare le serveur et la page sur 2 000 textes tires au hasard, pour les
    # quatre regles, et verifie que les positions restent exactes (la migration
    # des voix en depend). Sans navigateur, sans moteur, sans appel facture.
    "test_recollage.py",
    "test_niveau_audio.py", "test_nettoyage_tts.py", "test_majuscules.py",
    # Ajoute le 08/12/2026 : la MEMOIRE DES CORRECTIONS de locuteur. Il verifie
    # sur une base jetable que le journal garde l'avant, l'apres, la phrase et la
    # date, qu'il n'ecrase jamais rien, et que main.py cree bien la table.
    "test_memoire_corrections.py",
    # Ajoute le 08/12/2026 : les MORCEAUX de phrase (option A). Verifie sur base
    # jetable les refus, la derniere decision qui gagne, et l'annulation.
    "test_morceaux.py",
    # Ajoute le 12/12/2026 : les SIGNETS DE PRE-DEBUG (demande de Laurent :
    # « tagger les phrases problematiques » en ecoutant). Verifie sur base
    # jetable qu'un signet ne corrige RIEN (speaker_attribution,
    # corrections_locuteur et sentence_parts restent vides), qu'un seul appui
    # suffit au volant, et que les onze categories sont celles du module.
    "test_signalements.py",
    "test_incise_seule.py", "test_pool_casting.py", "test_residus_html.py",
    "test_onglets.py",
    # Ajoute le 21/09/2026 : ce test verifie l'ATTRIBUTION des voix (dont la
    # regle des petits roles -> Jessica/Pierre). Il existait depuis le 17/09
    # mais n'etait pas dans cette liste : il ne tournait donc JAMAIS, et il
    # avait derive sans que rien ne le signale.
    "test_attribution_criteres.py",
    # Ajoute le 22/09/2026 : le DECOUPAGE AVANT L'IA. Laurent a demande que le
    # mode dialogue soit active automatiquement quand on caste un livre neuf ;
    # ce test protege ce chemin (et separe les livres deja attribues, qu'il ne
    # faut jamais toucher). Sans navigateur, sans moteur, sans appel facture.
    "test_decoupage_auto_casting.py",
    # Ajoute le 23/09/2026 : le ROGNAGE DU SILENCE DE QUEUE de Kyutai, qui
    # remplace le reglage de la pause entre paragraphes (Kyutai garde sa
    # respiration : 0,30 a 0,43 s). Testable A FROID -- aucun moteur a allumer,
    # et c'est justement ce qui permet de le mesurer sur de vrais WAV.
    "test_rogner_queue_kyutai.py",
    # Ajoute le 24/09/2026 : les INCISES INVERSEES (« m'a-t-il dit »,
    # « m'annonca-t-il », « Demanda-t-elle. »). Laurent a entendu cette incise
    # lue par le PERSONNAGE dans 22/11/63 : le module ne la voyait pas (132 sur
    # 139 dans ce livre). Ce test fige les formes reconnues, la version parlee
    # attendue, les formes volontairement laissees dehors, et surtout les deux
    # pieges : le faux positif « Dis voir, Mike » et les VRAIES questions
    # (« A-t-il mange ? ») qui ne doivent jamais etre touchees.
    "test_incises_inversees.py",
    # Ajoute le 29/09/2026 : le GARDE-FOU DE DERIVE du service Qwen3-TTS. Laurent
    # a entendu un GARGOUILLIS dans « Le Chevalier Errant » : le moteur avait
    # fabrique 163,84 s d'audio pour une replique de 8 jetons (son plafond de
    # frames, sans jamais s'arreter). Ce test tourne A FROID -- la bibliotheque du
    # moteur est importee DANS une fonction -- donc il branche un FAUX moteur et
    # verifie les trois comportements : phrase normale intacte, derive relancee,
    # derive rognee en dernier recours.
    "test_garde_fou_derive_qwentts.py",
    # Ajoute le 25/10/2026 : la COUPE du banc de continuite. Laurent entend des
    # ruptures entre les phrases (« une intention differente ») ; le banc coupe
    # l'audio a deux endroits (un bloc de phrases, et « contexte + phrase »).
    # Une coupe qui tombe mal mange un mot ou en laisse un : ce test verifie,
    # sur un signal FABRIQUE, que la coupe tombe toujours DANS un silence.
    "test_coupe_continuite.py",
    # La carte des POV (15/10/2026) : la regle ecrite une seule fois dans
    # `modules/pov.py`, et la decision de l'audit -- la carte ne dit que QUI
    # raconte, la voix se relit dans le casting (sinon elle serait figee).
    "test_pov_carte.py",
    # Ajoute le 16/12/2026 : le MODE DE LECTURE « lecteur unique » (demande de
    # Laurent). Verifie la route `PUT /api/books/{id}/multi_voice` sur une base
    # JETABLE : le drapeau du livre bascule, le livre reste caste, et AUCUNE
    # donnee du casting ne bouge (rien a refaire, rien a repayer) ; un livre non
    # caste ne peut pas passer en voix multiples. Le pendant cote page est
    # `test_lecteur_unique.js`.
    "test_lecteur_unique.py",
    # Ajoute le 16/12/2026 : la CARTE DU CODE (CARTE_DU_CODE.md). Une page de
    # reperes « fichier -> nom exact » n'a qu'un defaut possible, et il est
    # grave : rester vraie jusqu'au jour ou le code est renomme. Ce test relit
    # la carte et verifie que chaque fichier cite existe et que chaque nom cite
    # existe vraiment dans ce fichier.
    "test_carte_du_code.py",
]


def lancer(commande):
    """(code de sortie, sortie complete) : le code est la seule verite."""
    r = subprocess.run(commande, cwd=str(RACINE), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    echecs = []

    print("")
    print("=" * 66)
    print(" TOUS LES TESTS DE NIMM ePub")
    print("=" * 66)

    print("")
    print("--- Tests de la page (JavaScript) ---")
    for fichier in sorted(DOSSIER.glob("test_*.js")):
        code, sortie = lancer(["node", str(fichier)])
        print(("  OK    " if code == 0 else "  ECHEC ") + fichier.name)
        if code != 0:
            echecs.append(fichier.name)
            for ligne in sortie.splitlines()[-6:]:
                print("        " + ligne)

    print("")
    print("--- Tests du serveur (Python) ---")
    for nom in TESTS_PY:
        chemin = DOSSIER / nom
        if not chemin.exists():
            print("  (absent) " + nom)
            continue
        code, sortie = lancer([sys.executable, str(chemin)])
        print(("  OK    " if code == 0 else "  ECHEC ") + nom)
        if code != 0:
            echecs.append(nom)
            for ligne in sortie.splitlines()[-6:]:
                print("        " + ligne)

    print("")
    print("=" * 66)
    if not echecs:
        print(" TOUT EST OK")
    else:
        print(" EN ECHEC : " + ", ".join(echecs))
        print(" (le detail des controles est affiche ci-dessus)")
    print("=" * 66)
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
