# -*- coding: utf-8 -*-
"""LES MORCEAUX DE PHRASE : une partie de phrase lue par quelqu'un d'autre.

Pourquoi ce module (08/12/2026). Une phrase de roman mélange souvent deux voix :

    – Aa arhh…, fit Virgil, bouche ouverte.
    └── Virgil ──┘ └ narrateur ┘ └── Virgil ───┘   (aujourd'hui, à tort)

`speaker_attribution` ne sait dire qu'UN locuteur par phrase. Pour le début et la
fin, ça suffit presque toujours ; c'est la QUEUE (« bouche ouverte ») que le
lecteur se trompe, et **aucune règle** ne peut la trancher (« pas ça » est
prononcé, « bouche ouverte » est du récit : même forme, sens opposé).

Cette table garde donc les **décisions par morceau** : un intervalle dans la
phrase, avec le locuteur qui doit le LIRE. Elles viennent d'une IA (passe ciblée
sur les cas tordus) ou d'une oreille humaine — la colonne `source` les distingue,
et c'est ce qui permettra de mesurer un jour qui a raison.

C'est un JOURNAL, comme `corrections_locuteur` : on ajoute, on n'écrase jamais,
et la lecture prend la **dernière** décision de chaque intervalle. `texte` garde
la **phrase entière** (les positions s'y rapportent : on peut donc toujours
recalculer le morceau, et le reconnaître après un re-découpage).

Le lecteur s'en sert déjà pour les incises (il découpe la phrase aux positions
reçues et confie le morceau au narrateur) : ces décisions-là passent par le même
chemin, donc AUCUNE mécanique de lecture nouvelle n'est nécessaire.
"""

from datetime import datetime

TABLE = 'sentence_parts'
SOURCES = ('ia', 'humain')
# Le locuteur special qui dit « ne tiens plus compte de cette decision ». Il n'est
# jamais lu : il sert a revenir en arriere SANS effacer l'essai du journal.
ANNULE = 'annule'


def assurer_table(conn):
    """Crée la table si besoin (sans rien détruire). Idempotent."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sentence_parts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id         INTEGER NOT NULL,
            chapter_index   INTEGER NOT NULL,
            sentence_idx    INTEGER NOT NULL,
            debut           INTEGER NOT NULL,
            fin             INTEGER NOT NULL,
            locuteur        TEXT NOT NULL,
            texte           TEXT,
            source          TEXT NOT NULL DEFAULT 'ia',
            note            TEXT,
            date            TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_morceaux_phrase
        ON sentence_parts (book_id, chapter_index, sentence_idx)
    """)
    conn.commit()


def enregistrer(conn, book_id, chapter_index, sentence_idx, debut, fin,
                locuteur, texte=None, source='ia', note=None):
    """Ajoute une décision de morceau au journal et rend son identifiant.

    Refuse tout ce qui n'a pas de sens : un intervalle vide ou inversé, un
    locuteur vide, une source inconnue. Mieux vaut un refus net qu'une décision
    silencieusement fausse dans la lecture.
    """
    if not locuteur:
        raise ValueError('morceau sans locuteur : rien à enregistrer')
    if source not in SOURCES:
        raise ValueError('source inconnue : %r (attendu %s)'
                         % (source, ', '.join(SOURCES)))
    debut, fin = int(debut), int(fin)
    if debut < 0 or fin <= debut:
        raise ValueError('intervalle invalide : debut=%d fin=%d' % (debut, fin))
    if texte is not None and fin > len(texte):
        raise ValueError('intervalle hors de la phrase : fin=%d, longueur=%d'
                         % (fin, len(texte)))
    assurer_table(conn)
    curseur = conn.execute(
        'INSERT INTO sentence_parts (book_id, chapter_index, sentence_idx, debut,'
        ' fin, locuteur, texte, source, note, date) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        (int(book_id), int(chapter_index), int(sentence_idx), debut, fin,
         locuteur, texte, source, note,
         datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    return curseur.lastrowid


def decider(conn, book_id, chapter_index, sentence_idx, debut, fin, locuteur,
            texte=None, source='ia', note=None):
    """Décide un morceau -- et n'écrit RIEN si la décision ne change pas.

    C'est le geste normal (contrairement à `enregistrer`, qui est le journal
    brut) : on peut relancer une passe dix fois, le journal ne se remplit que
    quand la réponse change vraiment. Rend l'identifiant, ou `None`.
    """
    actuelle = None
    for d, f, nom in pour_phrase(conn, book_id, chapter_index, sentence_idx):
        if d == int(debut) and f == int(fin):
            actuelle = nom
            break
    if actuelle == locuteur:
        return None
    return enregistrer(conn, book_id, chapter_index, sentence_idx, debut, fin,
                       locuteur, texte=texte, source=source, note=note)


def oublier(conn, book_id, chapter_index, sentence_idx, debut, fin, note=None):
    """ANNULE une décision : le morceau revient au locuteur de la phrase.

    On n'efface rien : on écrit une décision « je ne décide plus », que la
    lecture ignore. C'est le seul moyen de revenir en arrière sans perdre la
    trace de l'essai (et donc de ce que l'IA avait proposé).
    """
    assurer_table(conn)
    conn.execute(
        'INSERT INTO sentence_parts (book_id, chapter_index, sentence_idx, debut,'
        ' fin, locuteur, texte, source, note, date) '
        'VALUES (?, ?, ?, ?, ?, ?, NULL, ?, ?, ?)',
        (int(book_id), int(chapter_index), int(sentence_idx), int(debut),
         int(fin), ANNULE, 'humain', note or 'decision annulee',
         datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()


def _dernieres(conn, book_id, chapter_index=None):
    """{(phrase, debut, fin): locuteur} — la dernière décision de chaque intervalle."""
    assurer_table(conn)
    if chapter_index is None:
        requete = ('SELECT sentence_idx, debut, fin, locuteur FROM sentence_parts '
                   'WHERE book_id = ? ORDER BY id')
        lignes = conn.execute(requete, (int(book_id),))
    else:
        requete = ('SELECT sentence_idx, debut, fin, locuteur FROM sentence_parts '
                   'WHERE book_id = ? AND chapter_index = ? ORDER BY id')
        lignes = conn.execute(requete, (int(book_id), int(chapter_index)))
    dernieres = {}
    for index, debut, fin, locuteur in lignes:
        dernieres[(index, debut, fin)] = locuteur
    return dernieres


def pour_phrase(conn, book_id, chapter_index, sentence_idx):
    """[(debut, fin, locuteur), …] pour une phrase — les décisions encore valables.

    Un intervalle annulé (`oublier`) n'apparaît pas : la lecture garde alors le
    locuteur de la phrase, exactement comme avant.
    """
    resultat = []
    for (index, debut, fin), locuteur in sorted(
            _dernieres(conn, book_id, chapter_index).items()):
        if index == int(sentence_idx) and locuteur != ANNULE:
            resultat.append((debut, fin, locuteur))
    return resultat


def pour_chapitre(conn, book_id, chapter_index):
    """{phrase: [(debut, fin, locuteur), …]} pour tout un chapitre.

    C'est ce que la lecture demande une fois par chapitre : une seule requête,
    et les positions dont elle a besoin.
    """
    resultat = {}
    for (index, debut, fin), locuteur in sorted(
            _dernieres(conn, book_id, chapter_index).items()):
        if locuteur == ANNULE:
            continue
        resultat.setdefault(index, []).append((debut, fin, locuteur))
    return resultat


def compter(conn, book_id=None):
    """Combien de décisions au journal (toutes sources confondues)."""
    assurer_table(conn)
    if book_id is None:
        return conn.execute('SELECT COUNT(*) FROM sentence_parts').fetchone()[0]
    return conn.execute('SELECT COUNT(*) FROM sentence_parts WHERE book_id = ?',
                        (int(book_id),)).fetchone()[0]


def lister(conn, book_id=None, limite=200):
    """Les dernières décisions, du plus récent au plus ancien."""
    assurer_table(conn)
    if book_id is None:
        return conn.execute(
            'SELECT book_id, chapter_index, sentence_idx, debut, fin, locuteur, '
            'source, date, texte FROM sentence_parts ORDER BY id DESC LIMIT ?',
            (int(limite),)).fetchall()
    return conn.execute(
        'SELECT book_id, chapter_index, sentence_idx, debut, fin, locuteur, '
        'source, date, texte FROM sentence_parts WHERE book_id = ? '
        'ORDER BY id DESC LIMIT ?', (int(book_id), int(limite))).fetchall()
