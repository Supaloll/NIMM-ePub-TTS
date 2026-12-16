# -*- coding: utf-8 -*-
"""LA MÉMOIRE DES CORRECTIONS DE LOCUTEUR (08/12/2026).

Pourquoi ce module. On sait déjà corriger une phrase lue de travers (l'outil
d'atelier `test_voix/_corriger_locuteur.py`) — mais la correction ne laissait
**aucune trace** : `speaker_attribution` ne garde que le nom du locuteur, et
l'ancienne valeur disparaît. Chaque écoute de Laurent était donc perdue, alors
que c'est la donnée la plus précieuse du projet : des phrases que les modèles
ratent, arbitrées par une oreille humaine.

Ce que la table garde, phrase par phrase :
  - la **PHRASE elle-même** (`texte`) : sans elle, une correction devient
    inutilisable dès que le découpage change (les numéros de phrases bougent —
    leçon du 18/09/2026) ;
  - l'**AVANT** et l'**APRÈS** (le locuteur d'avant, celui qu'on a décidé) ;
  - la **SOURCE** de la décision : `humain`, `ia` (passe ciblée) ou `regle` ;
  - la **DATE**.

C'est un JOURNAL, pas un état : on AJOUTE, on n'écrase jamais. Deux corrections
successives de la même phrase laissent deux lignes — c'est ce qui raconte
l'histoire (« l'IA disait X, Laurent a dit Y ») et c'est la matière d'une mesure
de qualité ou d'un futur entraînement.

La table n'est PAS la source de vérité de la lecture : `speaker_attribution`
reste ce que lit le lecteur (`/api/books/{id}/chapter/{n}`). Une correction
s'écrit donc dans les DEUX. Ce module ne change aucun comportement existant :
sans correction, rien ne bouge.
"""

from datetime import datetime

TABLE = 'corrections_locuteur'
SOURCES = ('humain', 'ia', 'regle')


def assurer_table(conn):
    """Crée la table si besoin (sans rien détruire). Idempotent."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS corrections_locuteur (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id         INTEGER NOT NULL,
            chapter_index   INTEGER NOT NULL,
            sentence_idx    INTEGER NOT NULL,
            texte           TEXT,
            avant           TEXT,
            apres           TEXT NOT NULL,
            source          TEXT NOT NULL DEFAULT 'humain',
            note            TEXT,
            date            TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_corrections_phrase
        ON corrections_locuteur (book_id, chapter_index, sentence_idx)
    """)
    conn.commit()


def enregistrer(conn, book_id, chapter_index, sentence_idx, apres,
                avant=None, texte=None, source='humain', note=None):
    """Ajoute une correction au journal et rend son identifiant.

    `apres` est obligatoire (un locuteur, ou « narration »). `avant` peut être
    vide quand la phrase n'avait aucun locuteur enregistré. `source` vaut
    `humain` par défaut : une correction vient d'une oreille, c'est le cas
    normal ; `ia` servira à la passe ciblée sur les cas tordus.
    """
    if not apres:
        raise ValueError('correction sans locuteur : rien à enregistrer')
    if source not in SOURCES:
        raise ValueError('source inconnue : %r (attendu %s)'
                         % (source, ', '.join(SOURCES)))
    assurer_table(conn)
    curseur = conn.execute(
        'INSERT INTO corrections_locuteur (book_id, chapter_index, sentence_idx,'
        ' texte, avant, apres, source, note, date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
        (int(book_id), int(chapter_index), int(sentence_idx), texte, avant,
         apres, source, note, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    return curseur.lastrowid


def corriger_phrase(conn, book_id, chapter_index, sentence_idx, apres,
                    texte=None, source='humain', note=None):
    """Le GESTE COMPLET : corriger la lecture ET garder la trace.

    Écrit dans `speaker_attribution` (ce que lit le lecteur), met à jour le
    nombre de répliques du personnage dans `voices`, puis ajoute la ligne au
    journal. Rend l'identifiant de la correction, ou `None` si la phrase était
    déjà lue par ce locuteur (il n'y a alors rien à corriger, et on n'écrit pas
    une ligne inutile dans le journal).
    """
    if not apres:
        raise ValueError('correction sans locuteur : rien à enregistrer')
    assurer_table(conn)
    ligne = conn.execute(
        'SELECT speaker FROM speaker_attribution WHERE book_id = ? '
        'AND chapter_index = ? AND sentence_idx = ?',
        (int(book_id), int(chapter_index), int(sentence_idx))).fetchone()
    avant = ligne[0] if ligne else None
    if avant == apres:
        return None
    if ligne:
        conn.execute('UPDATE speaker_attribution SET speaker = ? WHERE book_id = ? '
                     'AND chapter_index = ? AND sentence_idx = ?',
                     (apres, int(book_id), int(chapter_index), int(sentence_idx)))
    else:
        conn.execute('INSERT INTO speaker_attribution '
                     '(book_id, chapter_index, sentence_idx, speaker) '
                     'VALUES (?, ?, ?, ?)',
                     (int(book_id), int(chapter_index), int(sentence_idx), apres))
    conn.execute(
        'UPDATE voices SET line_count = (SELECT COUNT(*) FROM '
        'speaker_attribution WHERE book_id = voices.book_id AND '
        'speaker = voices.character_name) WHERE book_id = ?', (int(book_id),))
    conn.commit()
    return enregistrer(conn, book_id, chapter_index, sentence_idx, apres,
                       avant=avant, texte=texte, source=source, note=note)


def dernieres(conn, book_id):
    """{(chapitre, indice): ligne} — la DERNIÈRE décision de chaque phrase.

    Sert à savoir, sans refaire la lecture, quelles phrases du livre ont été
    corrigées, par qui et quand.
    """
    assurer_table(conn)
    resultat = {}
    for ligne in conn.execute(
            'SELECT chapter_index, sentence_idx, avant, apres, source, date, '
            'texte FROM corrections_locuteur WHERE book_id = ? ORDER BY id',
            (int(book_id),)):
        resultat[(ligne[0], ligne[1])] = {
            'avant': ligne[2], 'apres': ligne[3], 'source': ligne[4],
            'date': ligne[5], 'texte': ligne[6],
        }
    return resultat


def lister(conn, book_id=None, limite=300):
    """Les dernières corrections, du plus récent au plus ancien."""
    assurer_table(conn)
    if book_id is None:
        requete = ('SELECT book_id, chapter_index, sentence_idx, avant, apres, '
                   'source, date, texte FROM corrections_locuteur '
                   'ORDER BY id DESC LIMIT ?')
        return conn.execute(requete, (int(limite),)).fetchall()
    requete = ('SELECT book_id, chapter_index, sentence_idx, avant, apres, '
               'source, date, texte FROM corrections_locuteur WHERE book_id = ? '
               'ORDER BY id DESC LIMIT ?')
    return conn.execute(requete, (int(book_id), int(limite))).fetchall()


def compter(conn, book_id=None):
    """Combien de lignes au journal (au total, ou pour un livre)."""
    assurer_table(conn)
    if book_id is None:
        return conn.execute('SELECT COUNT(*) FROM corrections_locuteur'
                            ).fetchone()[0]
    return conn.execute('SELECT COUNT(*) FROM corrections_locuteur '
                        'WHERE book_id = ?', (int(book_id),)).fetchone()[0]


def statistiques(conn):
    """Par livre : le nombre de corrections et la dernière date."""
    assurer_table(conn)
    return conn.execute(
        'SELECT book_id, COUNT(*) AS n, MAX(date) AS derniere '
        'FROM corrections_locuteur GROUP BY book_id ORDER BY book_id').fetchall()
