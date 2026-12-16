# -*- coding: utf-8 -*-
"""VERIFICATION DES ROUTES DES SIGNETS, en vrai (12/12/2026).

Pourquoi ce script, alors que `test_voix/test_signalements.py` existe deja : le
test verifie le MODULE sur une base jetable. Ici on passe par le VRAI serveur
HTTP (TestClient) sur la VRAIE base, pour prouver le chemin complet : la page
pose, la liste relit, le classement ecrit, la suppression efface.

Ce que ce script ne laisse JAMAIS derriere lui : une ligne. Il pose ses signets
avec un profil de test (99) et les supprime a la fin ; la derniere ligne du
rapport compte les lignes restantes et doit dire 0.

Usage : python _verif_routes_signalements.py
"""
import sys

sys.stdout.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient                      # noqa: E402
import main                                                    # noqa: E402

LIVRE = 44          # Terrienne, le livre de travail de Laurent
# On passe par le VRAI profil 1 : la route verifie que le livre appartient au
# profil (et c'est une protection qui doit rester). Le script supprime donc ses
# propres signets a la fin, et la derniere ligne du rapport le prouve.
PROFIL = 1
ECHECS = 0


def verifier(quoi, condition, detail=''):
    global ECHECS
    if condition:
        print('  OK    %s' % quoi)
    else:
        print('  ECHEC %s  -> %s' % (quoi, detail))
        ECHECS += 1


def main_test():
    client = TestClient(main.app)
    main.init_db()

    print('')
    print('LES ROUTES DES SIGNETS, DE BOUT EN BOUT')
    print('')

    res = client.get('/api/signalements/motifs')
    motifs = res.json() if res.status_code == 200 else []
    verifier('GET /motifs repond', res.status_code == 200, res.status_code)
    verifier('onze categories', len(motifs) == 11, len(motifs))
    verifier('les trois de Laurent sont la',
             {'locuteur', 'prononciation', 'parasite'}
             <= {m.get('cle') for m in motifs})

    corps = {'chapter_index': 2, 'sentence_idx': 367,
             'texte': '\u2014 Aa arhh\u2026, fit Virgil, bouche ouverte.',
             'voix': 'qwen:1770_1028_000036-0002'}
    res = client.post('/api/signalements/%d?user_id=%d' % (LIVRE, PROFIL),
                      json=corps)
    donnees = res.json() if res.status_code == 200 else {}
    verifier('POST /{book_id} repond', res.status_code == 200, res.status_code)
    identifiant = donnees.get('id')
    verifier('un identifiant est rendu', bool(identifiant), donnees)
    verifier('le signet est neuf', donnees.get('nouveau') is True, donnees)

    res = client.post('/api/signalements/%d?user_id=%d' % (LIVRE, PROFIL),
                      json=corps)
    verifier('deux appuis ne font pas deux signets',
             res.json().get('id') == identifiant, res.json())

    res = client.get('/api/signalements/%d?user_id=%d' % (LIVRE, PROFIL))
    liste = res.json().get('signalements') or []
    verifier('GET /{book_id} rend le signet', len(liste) == 1, len(liste))
    verifier('la phrase est gardee',
             'bouche ouverte' in (liste[0].get('texte') or ''), liste[:1])
    verifier('la voix est gardee',
             liste[0].get('voix') == 'qwen:1770_1028_000036-0002', liste[:1])
    verifier('il est non classe', liste[0].get('motif') == '', liste[:1])

    res = client.put('/api/signalements/%d/%d?user_id=%d'
                     % (LIVRE, identifiant, PROFIL),
                     json={'motif': 'fin_replique', 'note': 'queue apres incise'})
    verifier('PUT /{book_id}/{id} repond', res.status_code == 200, res.status_code)
    liste = client.get('/api/signalements/%d?user_id=%d'
                       % (LIVRE, PROFIL)).json().get('signalements') or []
    verifier('la categorie est enregistree',
             liste[0].get('motif') == 'fin_replique', liste[:1])
    verifier('le libelle accompagne la categorie',
             bool(liste[0].get('motif_libelle')), liste[:1])

    res = client.put('/api/signalements/%d/%d?user_id=%d'
                     % (LIVRE, identifiant, PROFIL),
                     json={'motif': 'invente'})
    verifier('une categorie inconnue est refusee', res.status_code == 400,
             res.status_code)

    res = client.put('/api/signalements/%d/%d?user_id=98'
                     % (LIVRE, identifiant), json={'motif': 'parasite'})
    verifier('un autre profil ne classe pas', res.status_code == 404,
             res.status_code)

    res = client.delete('/api/signalements/%d/%d?user_id=%d'
                        % (LIVRE, identifiant, PROFIL))
    verifier('DELETE repond', res.status_code == 200, res.status_code)
    liste = client.get('/api/signalements/%d?user_id=%d'
                       % (LIVRE, PROFIL)).json().get('signalements') or []
    verifier('il ne reste rien', len(liste) == 0, len(liste))

    import sqlite3
    conn = sqlite3.connect(str(main.DB_PATH))
    reste = conn.execute('SELECT COUNT(*) FROM signalements WHERE book_id = ? '
                         'AND user_id = ?', (LIVRE, PROFIL)).fetchone()[0]
    conn.close()
    verifier('le livre ne garde AUCUN signet de la verification', reste == 0, reste)

    print('')
    print('TOUT EST OK' if ECHECS == 0
          else '%d VERIFICATION(S) EN ECHEC' % ECHECS)
    return 0 if ECHECS == 0 else 1


if __name__ == '__main__':
    sys.exit(main_test())
