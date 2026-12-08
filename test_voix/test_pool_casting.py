# -*- coding: utf-8 -*-
"""Verification du pool automatique du casting apres l'arrivee de XTTS v2,
puis de NeuTTS (ajout du 16/09/2026).

A lancer avec le Python du lecteur :
    python test_voix/test_pool_casting.py

Ce que le script verifie (regle des paliers d'etoiles, decision de Laurent
du 15/09/2026, completee le 16/09/2026) :
  1. le pool se parcourt par PALIERS D'ETOILES (3, puis 2, puis 1) et, dans
     chaque palier, **Qwen**, puis Edge, puis Kokoro ;
  2. les etoiles des voix Edge sont bien celles du catalogue FRENCH_VOICES
     de main.py (c'est lui qui les transmet au module au demarrage) ;
  3. une voix notee 0 etoile est ECARTEE du pool automatique, sur tous les
     moteurs -- c'est le moyen de retirer une voix du casting automatique
     (c'est ainsi que la voix de Maya, 0 etoile le 29/09/2026, reste A LA MAIN) ;
  4. **Kyutai est ABSENT du pool** : depuis le 29/09/2026, c'est **Qwen** qui
     occupe sa place -- les 35 JUMELLES des voix Kyutai (meme extrait, donc meme
     timbre). Raison : START.bat allume qwentts.cpp, plus Kyutai ; une voix
     `kyutai:` posee par un casting ne lirait rien ;
  5. un personnage important recoit une voix du palier 3 etoiles ;
  6. un petit role (moins de 8 repliques) recoit la voix Piper generique
     (Siwis pour une femme, Tom pour un homme) ;
  7. le seuil des petits roles du client (frontend/app.js) est le meme que
     celui du serveur : sinon la fenetre du casting annoncerait « a caster »
     sur des personnages que le serveur traite comme normaux.

POURQUOI KOKORO EN DERNIER : le pool automatique ne connait pas l'etat des
moteurs. Qwen (qwentts.cpp, allume par START.bat) et Edge (en ligne) repondent
sans rien faire ; Kokoro se charge a la demande, donc il vient apres. La raison
complete est dans voice_casting._pool_par_paliers.
"""

import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
sys.stdout.reconfigure(encoding='utf-8')

from modules import voice_casting as vc                    # noqa: E402
from modules.tts import (KOKORO_VOICES, KYUTAI_VOICES, QWEN_VOICES,  # noqa: E402
                         XTTS_VOICES, NEUTTS_VOICES)

# main.py porte le catalogue des voix Edge (FRENCH_VOICES) et appelle
# vc.definir_voix_edge() au demarrage : c'est la chaine reelle du programme,
# le test la suit plutot que de recopier des valeurs.
import main                                                # noqa: E402

NOTES_EDGE   = {v["id"]: int(v.get("stars", 0)) for v in main.FRENCH_VOICES}
NOTES_XTTS   = {v["id"]: int(v.get("stars", 0)) for v in XTTS_VOICES}
NOTES_KOKORO = {v["id"]: int(v.get("stars", 0)) for v in KOKORO_VOICES}
NOTES_NEUTTS = {v["id"]: int(v.get("stars", 0)) for v in NEUTTS_VOICES}
NOTES_KYUTAI = {v["id"]: int(v.get("stars", 0)) for v in KYUTAI_VOICES}
# Depuis le 29/09/2026, ce sont les jumelles Qwen qui sont DANS le pool : leurs
# etoiles sont celles du catalogue QWEN_VOICES (les notes de Laurent y ont suivi
# les voix Kyutai).
NOTES_QWEN   = {v["id"]: int(v.get("stars", 0)) for v in QWEN_VOICES}

# Ordre des moteurs DANS un palier d'etoiles. REVU LE 29/09/2026 : **Qwen passe
# EN TETE** -- c'est le moteur que START.bat allume depuis que Kyutai est eteint,
# et ce sont les 35 JUMELLES des voix Kyutai (meme extrait, donc meme timbre).
# Puis Edge (en ligne), puis Kokoro (charge a la demande). Kyutai, XTTS et NeuTTS
# sont HORS du pool : une voix dont le moteur n'est pas allume ne lit rien (leçon
# du re-cast rate du 17/09 a 18h00, et raison meme du remplacement du 29/09).
RANG_FAMILLE = {"qwen": 0, "edge": 1, "kokoro": 2}
FAMILLES_ORDRE = ("qwen", "edge", "kokoro")


def famille(identifiant):
    if identifiant.startswith("qwen:"):
        return "qwen"
    if identifiant.startswith("kyutai:"):
        return "kyutai"
    if identifiant.startswith("xtts:"):
        return "xtts"
    if identifiant.startswith("kokoro:"):
        return "kokoro"
    if identifiant.startswith("neutts:"):
        return "neutts"
    return "edge"


def etoiles(identifiant):
    return {"qwen": NOTES_QWEN, "kyutai": NOTES_KYUTAI, "xtts": NOTES_XTTS,
            "kokoro": NOTES_KOKORO,
            "neutts": NOTES_NEUTTS}.get(
        famille(identifiant), NOTES_EDGE).get(identifiant, 0)


def main_test():
    # On repasse par la fonction de main.py : le test verifie la chaine
    # complete, pas seulement le calcul interne du module.
    vc.definir_voix_edge(main.FRENCH_VOICES)

    print("1) pool compose par paliers d'etoiles, Qwen (jumelles de Kyutai) puis Edge puis Kokoro")
    print("   ... et, depuis le 21/11/2026, les voix a ROLE RESERVE (etranger) passent")
    print("   APRES toutes les autres : c'est un critere AVANT les etoiles (decision de Laurent)")
    for genre, pool in (("F", vc.DEDICATED_VOICES_F), ("M", vc.DEDICATED_VOICES_M)):
        # Cle de tri : d'abord « reservee ou non », PUIS le palier d'etoiles, PUIS
        # la famille de moteur. Le premier critere est celui du 21/11/2026 : une
        # voix etrangere, meme 3 etoiles, vient apres une voix francaise 1 etoile.
        cles = [(bool(vc._role_en_dernier(v)), -etoiles(v), RANG_FAMILLE[famille(v)])
                for v in pool]
        assert cles == sorted(cles), "l'ordre des paliers est faux : %s" % cles
        details = []
        for palier in (3, 2, 1):
            familles = [f for f in FAMILLES_ORDRE
                        if any(etoiles(v) == palier and famille(v) == f for v in pool)]
            details.append("%d* %s" % (palier, "+".join(familles) or "-"))
        print("   %s : %d voix au total | %s" % (genre, len(pool), " ; ".join(details)))
        print("      premieres : %s" % ", ".join(pool[:4]))

    print("2) les etoiles des voix Edge viennent du catalogue de main.py")
    for identifiant, note in vc._EDGE_STARS.items():
        attendu = NOTES_EDGE.get(identifiant)
        assert attendu is None or note == attendu, \
            "%s : %s dans le pool, %s dans le catalogue" % (identifiant, note, attendu)
    assert vc.DEDICATED_VOICES_F[0].startswith("qwen:"), vc.DEDICATED_VOICES_F[0]
    assert vc.DEDICATED_VOICES_M[0].startswith("qwen:"), vc.DEDICATED_VOICES_M[0]
    assert etoiles(vc.DEDICATED_VOICES_F[0]) == 3, vc.DEDICATED_VOICES_F[0]
    assert etoiles(vc.DEDICATED_VOICES_M[0]) == 3, vc.DEDICATED_VOICES_M[0]

    print("3) voix notees 0 etoile ECARTEES du pool (tous les moteurs)")
    for genre, pool in (("F", vc.DEDICATED_VOICES_F), ("M", vc.DEDICATED_VOICES_M)):
        nulles = [v for v in pool if etoiles(v) <= 0]
        assert not nulles, "voix a 0 etoile encore dans le pool %s : %s" % (genre, nulles)
    ecartees = {"edge": [i for i, n in NOTES_EDGE.items() if n == 0],
                "xtts": [i for i, n in NOTES_XTTS.items() if n == 0],
                "kokoro": [i for i, n in NOTES_KOKORO.items() if n == 0],
                "kyutai": [i for i, n in NOTES_KYUTAI.items() if n == 0],
                "qwen": [i for i, n in NOTES_QWEN.items() if n == 0],
                "neutts": [i for i, n in NOTES_NEUTTS.items() if n == 0]}
    for moteur, identifiants in ecartees.items():
        for identifiant in identifiants:
            assert identifiant not in vc.DEDICATED_VOICES_F
            assert identifiant not in vc.DEDICATED_VOICES_M
        print("   %-6s %s" % (moteur, ", ".join(identifiants) or "aucune"))

    print("4) Qwen EN TETE du pool ; Kyutai, XTTS et NeuTTS hors du pool (29/09/2026)")
    for genre, pool in (("F", vc.DEDICATED_VOICES_F), ("M", vc.DEDICATED_VOICES_M)):
        assert pool and pool[0].startswith("qwen:"), pool[:3]
        for prefixe in ("kyutai:", "xtts:", "neutts:"):
            intrus = [v for v in pool if v.startswith(prefixe)]
            assert not intrus, \
                "%s ne doit plus etre dans le pool : %s" % (prefixe, intrus[:5])
        print("   %s : %d voix Qwen en tete (aucune Kyutai, XTTS ni NeuTTS)"
              % (genre, sum(1 for v in pool if v.startswith("qwen:"))))

    print("4 bis) voix a ROLE RESERVE apres toutes les autres (21/11/2026)")
    # Question de Laurent du 21/11/2026 : « la qualite prime, puis le role
    # etranger doit etre conditionne au fait qu'un personnage est explicitement
    # vu comme etranger ». Les fiches du casting n'ont que genre et age, donc
    # le pool ne sait pas encore reconnaitre un personnage etranger : en
    # attendant, ces voix passent EN DERNIER. Elles restent dans le pool (un
    # livre qui en a besoin les trouve) et restent choisissables a la main.
    for genre, pool in (("F", vc.DEDICATED_VOICES_F), ("M", vc.DEDICATED_VOICES_M)):
        reservees = [v for v in pool if vc._role_en_dernier(v)]
        if reservees:
            premier = min(pool.index(v) for v in reservees)
            intrus = [v for v in pool[premier:] if not vc._role_en_dernier(v)]
            assert not intrus, \
                "des voix non reservees passent apres une reservee %s : %s" \
                % (genre, intrus[:5])
            # ... et elles ne sont pas MELANGEES : tout le bloc reserve est a la fin.
            assert pool[premier:] == reservees, \
                "le bloc des voix reservees n'est pas d'un seul tenant %s" % genre
        print("   %s : %d voix reservees sur %d, toutes en fin de pool"
              % (genre, len(reservees), len(pool)))
        roles = sorted({(vc.lire_annotations_voix().get(v)
                         or vc.lire_annotations_voix().get(vc._jumelle_neutts(v))
                         or {}).get("role") or "(vide)" for v in reservees})
        print("      roles concernes : %s" % ", ".join(roles))

    print("5) attribution automatique (6 personnages importants)")
    fiche = [
        {"nom": "Alice", "genre": "F", "age": "adulte"},
        {"nom": "Beatrice", "genre": "F", "age": "jeune"},
        {"nom": "Camille", "genre": "F", "age": "age"},
        {"nom": "Daniel", "genre": "H", "age": "adulte"},
        {"nom": "Etienne", "genre": "H", "age": "adulte"},
        {"nom": "Felix", "genre": "H", "age": "jeune"},
    ]
    compte = {p["nom"]: 40 for p in fiche}
    voix = vc.assign_voices(fiche, compte)
    for nom in sorted(voix):
        print("   %-10s %-34s %s" % (nom, voix[nom]["voice_id"], voix[nom]["pitch"]))
    # Les roles les plus presents doivent partir du PALIER 3 etoiles : c'est
    # tout l'interet de la regle (les meilleurs timbres aux roles principaux).
    palier3 = set(v for v in vc.DEDICATED_VOICES_F if etoiles(v) == 3)
    palier3 |= set(v for v in vc.DEDICATED_VOICES_M if etoiles(v) == 3)
    hors_palier = {n: v["voice_id"] for n, v in voix.items()
                   if v["voice_id"] not in palier3}
    assert not hors_palier, "role important hors du palier 3 etoiles : %s" % hors_palier
    # Les deux roles les plus presents partent sur les MEILLEURES voix Qwen :
    # meme exigence qu'avant (paliers d'etoiles), mais sur le moteur que
    # START.bat allume depuis le 29/09/2026 -- les jumelles exactes des voix
    # Kyutai, avec les memes timbres et les memes notes d'ecoute.
    assert voix["Alice"]["voice_id"].startswith("qwen:"), voix["Alice"]
    assert voix["Daniel"]["voice_id"].startswith("qwen:"), voix["Daniel"]

    print("6) petit role (2 repliques) -> voix GENERIQUE de son genre (Jessica/Pierre)")
    fiche2 = fiche + [{"nom": "Petit", "genre": "H", "age": "adulte"},
                      {"nom": "Petite", "genre": "F", "age": "adulte"}]
    compte2 = dict(compte)
    compte2["Petit"] = 2
    compte2["Petite"] = 2
    voix2 = vc.assign_voices(fiche2, compte2)
    print("   Petit  -> %r" % voix2["Petit"]["voice_id"])
    print("   Petite -> %r" % voix2["Petite"]["voice_id"])
    # DECISION DE LAURENT (21/09/2026, voix changees le 01/10/2026) : les petits
    # roles sont joues par DEUX voix, une par genre -- Hortense (femmes) et Hugo
    # (hommes), en QWEN depuis le 01/10/2026 (avant : Jessica/Pierre, en Piper,
    # la source des gargouillis). Elles remplacent le voice_id VIDE qui prevaut
    # depuis le 15/09/2026 (les petits roles etaient alors lus par le NARRATEUR).
    assert voix2["Petit"]["voice_id"] == vc.GENERIC_VOICE_M, voix2["Petit"]["voice_id"]
    assert voix2["Petite"]["voice_id"] == vc.GENERIC_VOICE_F, voix2["Petite"]["voice_id"]
    assert vc.GENERIC_VOICE_F == "qwen:cml6348", vc.GENERIC_VOICE_F   # Hortense
    assert vc.GENERIC_VOICE_M == "qwen:fm_hugo", vc.GENERIC_VOICE_M   # Hugo
    assert voix2["Petit"]["pitch"] == "+0Hz", voix2["Petit"]["pitch"]
    # ...et un petit role ne consomme PAS une voix du pool dedie.
    dediees_utilisees = [v["voice_id"] for n, v in voix2.items()
                         if n not in ("Petit", "Petite")]
    assert "" not in dediees_utilisees
    assert vc.GENERIC_VOICE_F not in dediees_utilisees
    assert vc.GENERIC_VOICE_M not in dediees_utilisees

    print("6b) variantes de timbre des petits roles (question de Laurent)")
    fiche3 = [{"nom": "H%02d" % i, "genre": "H", "age": "adulte"} for i in range(20)]
    fiche3 += [{"nom": "F%02d" % i, "genre": "F", "age": "adulte"} for i in range(20)]
    compte3 = {p["nom"]: 2 for p in fiche3}
    voix3 = vc.assign_voices(fiche3, compte3)
    couples_h = set((voix3[n]["pitch"], voix3[n]["rate"]) for n in compte3
                    if n.startswith("H"))
    couples_f = set((voix3[n]["pitch"], voix3[n]["rate"]) for n in compte3
                    if n.startswith("F"))
    print("   20 hommes : %d couples (hauteur, vitesse) differents" % len(couples_h))
    print("   20 femmes : %d couples (hauteur, vitesse) differents" % len(couples_f))
    assert len(couples_h) == 20, sorted(couples_h)
    assert len(couples_f) == 20, sorted(couples_f)
    # Les bornes doivent rester CELLES DES CURSEURS du casting (frontend/app.js :
    # hauteur -20..+20 par pas de 4, vitesse -30..+30 par pas de 5) : une valeur
    # hors bornes serait ramenee par le curseur a l'affichage, et la fiche
    # montrerait autre chose que ce qui est enregistre.
    assert vc.NB_VARIANTES_GENERIQUES == 143, vc.NB_VARIANTES_GENERIQUES
    assert min(vc.PITCH_VARIANTES) == -20 and max(vc.PITCH_VARIANTES) == 20, \
        vc.PITCH_VARIANTES
    assert min(vc.RATE_VARIANTES) == -30 and max(vc.RATE_VARIANTES) == 30, \
        vc.RATE_VARIANTES
    assert all(p % 4 == 0 for p in vc.PITCH_VARIANTES), vc.PITCH_VARIANTES
    assert all(r % 5 == 0 for r in vc.RATE_VARIANTES), vc.RATE_VARIANTES
    assert len(set(vc.PITCH_VARIANTES)) == len(vc.PITCH_VARIANTES)
    # Deux petits roles VOISINS doivent avoir une hauteur differente (c'est
    # l'ordre choisi pour les variantes) : deux personnages qui se repondent
    # dans un dialogue ne doivent pas sonner pareil.
    voisins = [voix3[n] for n in sorted(compte3) if n.startswith("H")]
    assert all(voisins[i]["pitch"] != voisins[i + 1]["pitch"]
               for i in range(len(voisins) - 1)), \
        [v["pitch"] for v in voisins]

    print("7) seuil et voix generiques : le client et le serveur doivent dire pareil")
    with open(os.path.join(RACINE, "frontend", "app.js"), encoding="utf-8") as f:
        js = f.read()
    trouve = re.search(r"_CAST_MINOR_THRESHOLD\s*=\s*(\d+)", js)
    assert trouve, "constante _CAST_MINOR_THRESHOLD absente de frontend/app.js"
    seuil_client = int(trouve.group(1))
    print("   client %d / serveur %d" % (seuil_client, vc.MINOR_THRESHOLD))
    assert seuil_client == vc.MINOR_THRESHOLD, \
        "le seuil du client (%d) differe de celui du serveur (%d)" \
        % (seuil_client, vc.MINOR_THRESHOLD)
    # Les deux voix generiques doivent etre LES MEMES des deux cotes, et dans
    # le meme ordre ([0] femmes, [1] hommes) : la page s'en sert pour le bouton
    # « Deplacer » et pour ne pas compter les petits roles comme « voix
    # partagee ». Deux listes qui divergent = une page qui envoie ailleurs.
    trouve = re.search(r"_CAST_VOIX_GENERIQUES\s*=\s*\[([^\]]+)\]", js)
    assert trouve, "constante _CAST_VOIX_GENERIQUES absente de frontend/app.js"
    liste_client = re.findall(r"'([^']+)'", trouve.group(1))
    attendu = [vc.GENERIC_VOICE_F, vc.GENERIC_VOICE_M]
    print("   client %s / serveur %s" % (liste_client, attendu))
    assert liste_client == attendu, \
        "les voix generiques du client (%s) different du serveur (%s)" \
        % (liste_client, attendu)

    print("")
    print("TOUT EST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main_test())
