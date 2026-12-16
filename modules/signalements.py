# -*- coding: utf-8 -*-
"""LES SIGNETS DE PRE-DEBUG (12/12/2026) : « ce passage m'a derange ».

POURQUOI CE MODULE. Demande de Laurent : « ce qui me manque, c'est de pouvoir,
quand je suis en train d'ecouter, tagger les phrases problematiques [...] un
systeme de signet avec le probleme decrit. » Et surtout sa precision, qui vaut
mieux que n'importe quel plan : **les signets ne corrigent RIEN**. Ils servent a
retrouver le souci a la maison, sans avoir a relancer le lecteur pour se rappeler
de quoi il s'agissait. « Pas de correction alors que le lecteur est en route. »

CE QUE CE MODULE NE FAIT DONC PAS : il n'ecrit jamais dans `speaker_attribution`,
`corrections_locuteur` ni `sentence_parts`. La lecture est inchangee, et le seul
effet d'un signet est une ligne dans SA table. Le jour ou Laurent corrigera, ce
sera une autre route, depuis la liste, a l'arret.

CE QUE LA TABLE GARDE :
  - OU : livre, chapitre, numero de phrase -- et surtout le **TEXTE** de la
    phrase au moment du signet. Sans lui, un signet mourrait au premier
    re-decoupage (lecon du 18/09/2026) et ne dirait plus rien a Laurent.
  - COMMENT C'ETAIT LU : **la voix employee** (`voix`). Un souffle, une syllabe
    repetee ou une voix trop aigue ne se reproduisent que si on sait quelle
    voix etait en service au moment du constat.
  - QUOI : le `motif` (vide = pas encore classe : c'est le geste du volant, un
    seul appui), le `mot` fautif et sa `graphie` souhaitee (prononciation), une
    `note` libre.
  - QUAND : `date`, et `modifie` quand le classement change.

MARQUER, PUIS CLASSER. Le bouton du lecteur cree un signet **sans motif** en un
seul appui (Laurent ecoute au volant : un seul geste, gros bouton). Le
classement se fait **a l'arret**, depuis la liste. Un motif vide n'est donc pas
une erreur, c'est l'etat normal d'un signet qui vient d'etre pose : `lister` les
rend en premier.

Pas de journal additif ici, volontairement : un signet est un ETAT (ouvert, vu,
traite), pas une decision de lecture. On le classe et on le supprime ; le
classement est trace par `modifie`.
"""

from datetime import datetime

TABLE = 'signalements'

# LES CATEGORIES. Chaque cle est stable (elle sert de valeur en base et dans les
# routes) ; le libelle porte l'emoji et se change sans migration. Deux familles :
#   - celles que Laurent a citees : locuteur, prononciation, parasite ;
#   - celles que le PROJET a deja rencontrees, avec leur date -- elles ne sont
#     pas imaginees, elles ont toutes un defaut reel derriere (voir BACKLOG).
MOTIFS = (
    ('locuteur',        '🎭 Mauvais locuteur'),
    ('fin_replique',    '✂️ Fin de réplique'),
    ('prononciation',   '🗣️ Mot mal prononcé'),
    ('nombre',          '🔢 Nombre, date, sigle'),
    ('parasite',        '🔊 Parasite, bruit, bafouille'),
    ('debit',           '📏 Débit, hauteur, volume'),
    ('couture',         '🩹 Couture entre deux phrases'),
    ('saut',            '🕳️ Phrase sautée ou doublée'),
    ('texte',           '👓 Texte affiché ≠ entendu'),
    ('voix_personnage', '🎙️ Voix qui ne colle pas'),
    ('autre',           '📝 Autre'),
)
MOTIFS_CLES = tuple(cle for cle, _ in MOTIFS)
STATUTS = ('ouvert', 'vu', 'traite')


def libelles():
    """Les categories, dans l'ordre, telles que la page doit les afficher.

    UNE SEULE DEFINITION (celle ci-dessus) : la page ne recopie pas la liste,
    elle la demande au serveur -- c'est ce qui evite qu'un libelle change d'un
    cote sans l'autre.
    """
    return [{'cle': cle, 'libelle': libelle} for cle, libelle in MOTIFS]


def libelle_de(cle):
    """Le libelle d'une cle, ou la cle elle-meme si elle est inconnue."""
    for k, libelle in MOTIFS:
        if k == cle:
            return libelle
    return cle or ''


def assurer_table(conn):
    """Cree la table si besoin (sans rien detruire). Idempotent."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS signalements (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            book_id         INTEGER NOT NULL,
            chapter_index   INTEGER NOT NULL DEFAULT 0,
            sentence_idx    INTEGER NOT NULL DEFAULT 0,
            texte           TEXT DEFAULT '',
            voix            TEXT DEFAULT '',
            motif           TEXT DEFAULT '',
            mot             TEXT DEFAULT '',
            graphie         TEXT DEFAULT '',
            note            TEXT DEFAULT '',
            statut          TEXT NOT NULL DEFAULT 'ouvert',
            date            TEXT NOT NULL,
            modifie         TEXT
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_signalements_livre
        ON signalements (book_id, user_id, statut)
    """)
    conn.commit()


def _ligne_en_dict(ligne):
    """Une ligne de la table, lisible par la page (et par les tests)."""
    return {
        'id': ligne[0], 'user_id': ligne[1], 'book_id': ligne[2],
        'chapter_index': ligne[3], 'sentence_idx': ligne[4],
        'texte': ligne[5] or '', 'voix': ligne[6] or '',
        'motif': ligne[7] or '', 'motif_libelle': libelle_de(ligne[7]),
        'mot': ligne[8] or '', 'graphie': ligne[9] or '',
        'note': ligne[10] or '', 'statut': ligne[11] or 'ouvert',
        'date': ligne[12], 'modifie': ligne[13] or '',
    }


COLONNES = ('id, user_id, book_id, chapter_index, sentence_idx, texte, voix, '
            'motif, mot, graphie, note, statut, date, modifie')


def _deja_ouvert(conn, user_id, book_id, chapter_index, sentence_idx):
    """Le signet NON CLASSE deja pose sur cette phrase, s'il existe.

    Deux appuis sur le meme bouton (le pouce qui tremble, ou la phrase qu'on
    veut signaler deux fois) ne doivent pas remplir la liste de doublons : on
    rend celui qui est deja la.
    """
    ligne = conn.execute(
        'SELECT id FROM signalements WHERE user_id = ? AND book_id = ? '
        "AND chapter_index = ? AND sentence_idx = ? AND motif = '' "
        "AND statut = 'ouvert' ORDER BY id DESC LIMIT 1",
        (int(user_id), int(book_id), int(chapter_index),
         int(sentence_idx))).fetchone()
    return ligne[0] if ligne else None


def enregistrer(conn, user_id, book_id, chapter_index, sentence_idx,
                motif='', texte=None, voix=None, mot=None, graphie=None,
                note=None):
    """Pose un signet. Rend `(identifiant, nouveau)`.

    `nouveau` vaut False quand le meme signet non classe etait deja pose (voir
    `_deja_ouvert`). Un motif vide est ACCEPTE : c'est le geste du volant, le
    classement vient plus tard. Un motif inconnu est REFUSE (mieux vaut un refus
    net qu'une categorie fantome que la liste n'afficherait pas).
    """
    motif = (motif or '').strip()
    if motif and motif not in MOTIFS_CLES:
        raise ValueError('motif inconnu : %r (attendu vide ou %s)'
                         % (motif, ', '.join(MOTIFS_CLES)))
    assurer_table(conn)
    deja = _deja_ouvert(conn, user_id, book_id, chapter_index, sentence_idx)
    if deja is not None:
        return deja, False
    curseur = conn.execute(
        'INSERT INTO signalements (user_id, book_id, chapter_index,'
        ' sentence_idx, texte, voix, motif, mot, graphie, note, statut, date)'
        ' VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        (int(user_id), int(book_id), int(chapter_index), int(sentence_idx),
         texte or '', voix or '', motif, mot or '', graphie or '', note or '',
         'ouvert', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    return curseur.lastrowid, True


def lister(conn, book_id, user_id, motif=None):
    """Les signets d'un livre et d'un profil : **non classes d'abord**, puis les
    plus recents. `motif=''` ne rend que les non classes ; `motif=None` rend tout.
    """
    assurer_table(conn)
    requete = ('SELECT ' + COLONNES + ' FROM signalements '
               'WHERE book_id = ? AND user_id = ?')
    valeurs = [int(book_id), int(user_id)]
    if motif is not None:
        requete += ' AND motif = ?'
        valeurs.append(motif)
    requete += " ORDER BY CASE WHEN motif = '' THEN 0 ELSE 1 END, id DESC"
    return [_ligne_en_dict(ligne)
            for ligne in conn.execute(requete, valeurs)]


def classer(conn, identifiant, motif=None, mot=None, graphie=None, note=None,
            statut=None):
    """Donne (ou change) la categorie d'un signet. Rend True si la ligne existe.

    On ne touche QUE ce qui est fourni : classer une categorie ne doit pas
    effacer le mot note la veille. Un motif vide est accepte (on declasse).
    """
    if motif:
        if motif not in MOTIFS_CLES:
            raise ValueError('motif inconnu : %r' % (motif,))
    if statut is not None and statut not in STATUTS:
        raise ValueError('statut inconnu : %r (attendu %s)'
                         % (statut, ', '.join(STATUTS)))
    assurer_table(conn)
    updates = []
    valeurs = []
    for colonne, valeur in (('motif', motif), ('mot', mot),
                            ('graphie', graphie), ('note', note),
                            ('statut', statut)):
        if valeur is not None:
            updates.append(colonne + ' = ?')
            valeurs.append(valeur)
    if not updates:
        return conn.execute('SELECT 1 FROM signalements WHERE id = ?',
                            (int(identifiant),)).fetchone() is not None
    updates.append('modifie = ?')
    valeurs.append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    valeurs.append(int(identifiant))
    curseur = conn.execute(
        'UPDATE signalements SET ' + ', '.join(updates) + ' WHERE id = ?',
        valeurs)
    conn.commit()
    return curseur.rowcount > 0


def supprimer(conn, identifiant, user_id=None):
    """Retire un signet. Rend True s'il a bien ete supprime.

    `user_id` n'est pas obligatoire (l'outil d'atelier peut nettoyer), mais les
    routes le passent TOUJOURS : un profil ne doit pas effacer le signet d'un
    autre.
    """
    assurer_table(conn)
    if user_id is None:
        curseur = conn.execute('DELETE FROM signalements WHERE id = ?',
                               (int(identifiant),))
    else:
        curseur = conn.execute(
            'DELETE FROM signalements WHERE id = ? AND user_id = ?',
            (int(identifiant), int(user_id)))
    conn.commit()
    return curseur.rowcount > 0


def compter(conn, book_id=None, user_id=None):
    """Combien de signets (en tout, ou pour un livre / un profil)."""
    assurer_table(conn)
    requete = 'SELECT COUNT(*) FROM signalements WHERE 1 = 1'
    valeurs = []
    if book_id is not None:
        requete += ' AND book_id = ?'
        valeurs.append(int(book_id))
    if user_id is not None:
        requete += ' AND user_id = ?'
        valeurs.append(int(user_id))
    return conn.execute(requete, valeurs).fetchone()[0]


def statistiques(conn, book_id, user_id):
    """{cle de motif: nombre} pour un livre -- la cle '' pour les non classes."""
    assurer_table(conn)
    resultat = {}
    for motif, nombre in conn.execute(
            'SELECT motif, COUNT(*) FROM signalements WHERE book_id = ? '
            'AND user_id = ? GROUP BY motif',
            (int(book_id), int(user_id))):
        resultat[motif or ''] = nombre
    return resultat


def pour_chapitre(conn, book_id, chapter_index, user_id):
    """{numero de phrase: [motifs]} pour un chapitre -- la marque a l'ecran.

    L'etape 1 ne s'en sert pas encore ; c'est ce qui permettra, plus tard,
    d'afficher une pastille sur les phrases deja signalees au lieu de re-marquer
    deux fois le meme endroit.
    """
    assurer_table(conn)
    resultat = {}
    for index, motif in conn.execute(
            'SELECT sentence_idx, motif FROM signalements WHERE book_id = ? '
            'AND chapter_index = ? AND user_id = ? ORDER BY id',
            (int(book_id), int(chapter_index), int(user_id))):
        resultat.setdefault(int(index), []).append(motif or '')
    return resultat
