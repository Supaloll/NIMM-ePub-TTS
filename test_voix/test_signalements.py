# -*- coding: utf-8 -*-
"""LES SIGNETS DE PRE-DEBUG : la batterie de controle (12/12/2026).

Ce que ce test protege. Les signets servent a Laurent a retrouver, a la maison,
les passages qui l'ont derange en écoutant. Deux promesses faites le 12/12 :

  1. **un signet ne corrige RIEN** : `speaker_attribution`, `corrections_locuteur`
     et `sentence_parts` ne bougent pas d'une ligne. C'est la promesse explicite
     de Laurent (« pas de correction alors que le lecteur est en route ») ;
  2. **un seul appui suffit** : au volant, on marque sans categorie, et deux
     appuis sur la meme phrase ne font pas deux signets.

Le reste porte sur les categories (les trois de Laurent, plus celles du projet),
le classement a l'arret, le filtre, et l'etancheite entre profils.

Base JETABLE : la base du projet n'est jamais touchee.

Usage : python test_voix/test_signalements.py
"""
import sqlite3
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from modules import signalements                                    # noqa: E402

ECHECS = 0
TEXTE = '\u2014 Aa arhh\u2026, fit Virgil, bouche ouverte.'


def verifier(attendu, obtenu, quoi):
    global ECHECS
    if attendu == obtenu:
        print('  OK    %-46s %s' % (quoi, obtenu))
    else:
        print('  ECHEC %-46s attendu : %s   obtenu : %s'
              % (quoi, attendu, obtenu))
        ECHECS += 1


def _refus(quoi, appel):
    """Un appel qui DOIT lever ValueError."""
    try:
        appel()
        verifier('refus', 'accepte', quoi)
    except ValueError:
        verifier('refus', 'refus', quoi)


def main():
    print('LES SIGNETS DE PRE-DEBUG')
    print('')
    with tempfile.TemporaryDirectory() as dossier:
        conn = sqlite3.connect(str(Path(dossier) / 'essai.db'))

        print('LA TABLE')
        signalements.assurer_table(conn)
        signalements.assurer_table(conn)     # idempotence
        tables = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")]
        verifier(True, 'signalements' in tables, 'la table existe')
        colonnes = [r[1] for r in conn.execute(
            'PRAGMA table_info(signalements)')]
        for nom in ('user_id', 'book_id', 'chapter_index', 'sentence_idx',
                    'texte', 'voix', 'motif', 'mot', 'graphie', 'note',
                    'statut', 'date', 'modifie'):
            verifier(True, nom in colonnes, 'elle a la colonne %s' % nom)
        print('')

        print('LES CATEGORIES')
        verifier(11, len(signalements.MOTIFS), 'onze categories (dix + Autre)')
        verifier(len(signalements.MOTIFS), len(signalements.MOTIFS_CLES),
                 'les cles sont uniques')
        for cle in ('locuteur', 'prononciation', 'parasite'):
            verifier(True, cle in signalements.MOTIFS_CLES,
                     'la categorie %s de Laurent existe' % cle)
        for cle in ('fin_replique', 'nombre', 'debit', 'couture', 'saut',
                    'texte', 'voix_personnage', 'autre'):
            verifier(True, cle in signalements.MOTIFS_CLES,
                     'la categorie %s du projet existe' % cle)
        verifier(True, all(cle.isascii() and ' ' not in cle
                           for cle in signalements.MOTIFS_CLES),
                 'toutes les cles sont stables (ascii, sans espace)')
        verifier(11, len(signalements.libelles()),
                 'libelles() rend les onze categories')
        verifier('inconnu', signalements.libelle_de('inconnu'),
                 'une cle inconnue se rend telle quelle')
        verifier('', signalements.libelle_de(''),
                 'la cle vide ne rend rien')
        print('')

        print('LE GESTE DU VOLANT : UN SEUL APPUI, SANS CATEGORIE')
        identifiant, nouveau = signalements.enregistrer(
            conn, 1, 44, 2, 367, texte=TEXTE, voix='qwen:1770_1028_000036-0002')
        verifier(True, bool(identifiant), 'le signet est cree')
        verifier(True, nouveau, 'il est neuf')
        second, nouveau2 = signalements.enregistrer(conn, 1, 44, 2, 367)
        verifier(identifiant, second, 'deux appuis = le MEME signet')
        verifier(False, nouveau2, 'le second appui ne cree rien')
        verifier(1, signalements.compter(conn, 44, 1), 'un seul signet en base')
        ligne = signalements.lister(conn, 44, 1)[0]
        verifier(TEXTE, ligne['texte'], 'la phrase est gardee')
        verifier('qwen:1770_1028_000036-0002', ligne['voix'],
                 'la voix employee est gardee')
        verifier('', ligne['motif'], 'un signet du volant n a pas de categorie')
        verifier('ouvert', ligne['statut'], 'il est ouvert')
        print('')

        print('LES REFUS')
        _refus('motif inconnu a la pose',
               lambda: signalements.enregistrer(conn, 1, 44, 2, 368,
                                                motif='invente'))
        _refus('motif inconnu au classement',
               lambda: signalements.classer(conn, identifiant, motif='invente'))
        _refus('statut inconnu',
               lambda: signalements.classer(conn, identifiant,
                                            statut='peut-etre'))
        print('')

        print('CLASSER A L ARRET')
        verifier(True, signalements.classer(conn, identifiant, motif='couture',
                                            note='c est Virgil qui parle'),
                 'le classement passe')
        ligne = signalements.lister(conn, 44, 1)[0]
        verifier('couture', ligne['motif'], 'le motif est garde')
        verifier('c est Virgil qui parle', ligne['note'], 'la note est gardee')
        verifier(True, bool(ligne['motif_libelle']),
                 'le libelle accompagne le motif')
        verifier(True, bool(ligne['modifie']), 'la date de modification est notee')
        signalements.classer(conn, identifiant, note='verifie a la maison')
        ligne = signalements.lister(conn, 44, 1)[0]
        verifier('couture', ligne['motif'],
                 'changer la note ne touche pas au motif')
        feinte = signalements.classer(conn, 999999, motif='parasite')
        verifier(False, feinte, 'classer un signet inconnu ne fait rien')
        print('')

        print('NON CLASSES D ABORD, PUIS LE FILTRE')
        signalements.enregistrer(conn, 1, 44, 5, 10, texte='Un autre passage.')
        liste = signalements.lister(conn, 44, 1)
        verifier(2, len(liste), 'deux signets pour le livre')
        verifier('', liste[0]['motif'], 'le non classe passe devant')
        verifier('couture', liste[1]['motif'], 'le classe vient apres')
        verifier(1, len(signalements.lister(conn, 44, 1, motif='couture')),
                 'le filtre par motif')
        verifier(1, len(signalements.lister(conn, 44, 1, motif='')),
                 'le filtre non classe')
        print('')

        print('UN AUTRE PROFIL NE VOIT NI NE SUPPRIME RIEN')
        verifier(0, len(signalements.lister(conn, 44, 2)),
                 'Nadia ne voit pas les signets de Laurent')
        verifier(False, signalements.supprimer(conn, identifiant, user_id=2),
                 'Nadia ne supprime pas celui de Laurent')
        verifier(2, signalements.compter(conn, 44, 1),
                 'les signets de Laurent sont intacts')
        verifier(True, signalements.supprimer(conn, identifiant, user_id=1),
                 'Laurent supprime le sien')
        verifier(1, signalements.compter(conn, 44, 1), 'il en reste un')
        print('')

        print('STATISTIQUES ET SIGNETS D UN CHAPITRE')
        stats = signalements.statistiques(conn, 44, 1)
        verifier(1, stats.get('', 0), 'un signet non classe compte')
        verifier({10: ['']}, signalements.pour_chapitre(conn, 44, 5, 1),
                 'le chapitre rend ses signets (cle = n de phrase)')
        verifier({}, signalements.pour_chapitre(conn, 44, 6, 1),
                 'un chapitre sans signet rend un vide')
        print('')

        print('LA PROMESSE DE LAURENT : UN SIGNET NE CORRIGE RIEN')
        conn.execute('CREATE TABLE speaker_attribution (book_id INTEGER, '
                     'chapter_index INTEGER, sentence_idx INTEGER, speaker TEXT)')
        conn.execute('CREATE TABLE corrections_locuteur (id INTEGER PRIMARY KEY, '
                     'book_id INTEGER, chapter_index INTEGER, sentence_idx INTEGER, '
                     'avant TEXT, apres TEXT, date TEXT)')
        conn.execute('CREATE TABLE sentence_parts (id INTEGER PRIMARY KEY, '
                     'book_id INTEGER, chapter_index INTEGER, '
                     'sentence_idx INTEGER, locuteur TEXT)')
        conn.commit()
        neuf, _ = signalements.enregistrer(conn, 1, 44, 9, 1, texte='Encore.')
        signalements.classer(conn, neuf, motif='parasite')
        for table in ('speaker_attribution', 'corrections_locuteur',
                      'sentence_parts'):
            nombre = conn.execute('SELECT COUNT(*) FROM %s' % table).fetchone()[0]
            verifier(0, nombre, '%s n a pas bouge' % table)
        conn.close()

    print('')
    print('LE BRANCHEMENT')
    source = (RACINE / 'main.py').read_text(encoding='utf-8')
    verifier(True, 'memoire_signalements.assurer_table(conn)' in source,
             'main.py cree la table au demarrage')
    for route in ('/api/signalements/motifs', '/api/signalements/{book_id}',
                  '/api/signalements/{book_id}/{identifiant}'):
        verifier(True, route in source, 'la route %s existe' % route)
    print('')
    print('TOUT EST OK' if ECHECS == 0
          else '%d VERIFICATION(S) EN ECHEC' % ECHECS)
    return 0 if ECHECS == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
