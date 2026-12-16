// LE « LECTEUR UNIQUE » (16/12/2026, demande de Laurent).
// ---------------------------------------------------------------------------
// Demande de Laurent : un livre DEJA CASTE doit pouvoir s'ecouter d'UNE SEULE
// VOIX -- « ca me permettra de tester les qualites des voix sur du long terme ».
// La voix unique, c'est celle du NARRATEUR (le menu du bas), pour la narration
// COMME pour les repliques.
//
// Ce que ce test protege, en trois parties :
//   1. LA REGLE (`_estLecteurUnique`, extraite du FICHIER REEL comme les autres
//      tests du projet) : c'est le drapeau du livre qui decide, et rien d'autre ;
//   2. LA LECTURE : en lecteur unique, la playlist entiere porte la voix du menu
//      -- y compris quand « narrateur par chapitre » est allume et que le
//      personnage est reconnu (le reglage est NEUTRALISE, pas efface) ;
//   3. LE BOUTON de la barre du lecteur : « Voix multiples » [fleche] « Lecteur
//      unique », la fleche qui bascule (et n'ouvre JAMAIS le casting), le cote
//      grise quand le livre n'est pas caste, et le reglage du narrateur par
//      chapitre grise en lecteur unique.
//
// Usage : node test_voix/test_lecteur_unique.js
'use strict';

const fs = require('fs');
const path = require('path');

const RACINE = path.join(__dirname, '..');
const source = fs.readFileSync(path.join(RACINE, 'frontend', 'app.js'), 'utf8');
const html   = fs.readFileSync(path.join(RACINE, 'frontend', 'index.html'), 'utf8');
const css    = fs.readFileSync(path.join(RACINE, 'frontend', 'styles.css'), 'utf8');

let echecs = 0;
function verifier(nom, condition, detail) {
  if (condition) {
    console.log('  OK    ' + nom);
  } else {
    console.log('  ECHEC ' + nom + (detail !== undefined ? '  -> ' + detail : ''));
    echecs++;
  }
}
function egal(nom, obtenu, attendu) {
  verifier(nom, obtenu === attendu, JSON.stringify(obtenu)
                                    + ' au lieu de ' + JSON.stringify(attendu));
}

// --- Extraction des fonctions telles qu'elles sont dans le fichier ---------
function extraireFonction(nom) {
  const lignes = source.split(/\r?\n/);
  const debutFn = lignes.findIndex(l => l.startsWith('function ' + nom + '('));
  if (debutFn < 0) {
    console.error('ECHEC : fonction ' + nom + ' introuvable dans app.js');
    process.exit(1);
  }
  let finFn = -1;
  for (let i = debutFn + 1; i < lignes.length; i++) {
    if (lignes[i] === '}') { finFn = i; break; }
  }
  if (finFn < 0) {
    console.error('ECHEC : fin de ' + nom + ' introuvable dans app.js');
    process.exit(1);
  }
  return lignes.slice(debutFn, finFn + 1).join('\n');
}

// --- 1) La regle, seule et sans interface ---------------------------------
const apiRegle = new Function(
  'let _currentBookData = null;'
  + '\n' + extraireFonction('_estLecteurUnique')
  + '\nreturn { regle: _estLecteurUnique,'
  + ' regler: function (livre) { _currentBookData = livre; } };')();

console.log('');
console.log('1) la regle : c est le DRAPEAU du livre qui decide');
apiRegle.regler({ multi_voice_enabled: 1 });
egal('livre caste en voix multiples -> pas lecteur unique',
     apiRegle.regle(), false);
apiRegle.regler({ multi_voice_enabled: 0 });
egal('livre caste en lecteur unique -> lecteur unique',
     apiRegle.regle(), true);
apiRegle.regler({ cast_status: 'none' });
egal('livre JAMAIS caste (pas de drapeau) -> lecteur unique',
     apiRegle.regle(), true);
apiRegle.regler({ multi_voice_enabled: true });
egal('un booleen vrai compte comme 1', apiRegle.regle(), false);
apiRegle.regler(null);
egal('aucun livre ouvert -> lecteur unique (le comportement d avant)',
     apiRegle.regle(), true);

// --- 2) La lecture : la playlist entiere d'une seule voix ------------------
const debut = source.indexOf('function _splitLongSentence');
const fin   = source.indexOf('async function _preparerMessageHorsLigne');
if (debut < 0 || fin <= debut) {
  console.error('ECHEC : la playlist est introuvable dans app.js');
  process.exit(1);
}
const codeAux = ['_voixDuNarrateur', '_povDuChapitre', '_fichePersonnage',
                 '_morceauxDeLaPhrase', '_vitesseDeFiche', '_estLecteurUnique']
  .map(extraireFonction).join('\n');
const entete = [
  'const SPLIT_SENTENCE_CHARS = 500;',
  'const SPLIT_SEGMENT_CHARS  = 450;',
  'const NARRATEUR_VOIX_DEFAUT = "fr-FR-DeniseNeural";',
  'let _sentences = [];',
  'let _chapterSpeakers = [];',
  'let _currentBookData = null;',
  'let _currentChapter = 0;',
  'let _incisesNarrateur = false;',
  'let _chapterIncises = {};',
  'let _narrateurParChapitre = false;',
  'let _povDuLivre = {};',
  'const document = { getElementById: () => ({ value: "fr-FR-DeniseNeural" }) };',
].join('\n');
const api = new Function(
  entete + '\n' + codeAux + '\n' + source.slice(debut, fin)
  + '\nreturn { _voiceForSentence: _voiceForSentence,'
  + ' _buildPlaylist: _buildPlaylist,'
  + ' phrases: function (s, sp) { _sentences = s; _chapterSpeakers = sp; },'
  + ' regler: function (livre, chapitre, pov, actif) {'
  + ' _currentBookData = livre; _currentChapter = chapitre;'
  + ' _povDuLivre = pov; _narrateurParChapitre = actif; } };')();

const MENU = 'fr-FR-DeniseNeural';
const LIVRE = {
  multi_voice_enabled: 1,
  voices: {
    'Bran_Stark': { voice_id: 'qwen:BRAN', pitch: '+0Hz', rate: '+0%' },
  },
};
api.phrases(
  [{ text: 'Il faisait sombre, dans le col.', paraIdx: 0 },
   { text: '\u00ab O\u00f9 vas-tu ? \u00bb dit Bran.', paraIdx: 0 },
   { text: 'Le vent soufflait sur les cr\u00eaneaux.', paraIdx: 1 }],
  { 0: 'narration', 1: 'Bran_Stark', 2: 'narration' });

console.log('');
console.log('2) la lecture : le livre entier d une seule voix');
const LIVRE_UNIQUE = Object.assign({}, LIVRE, { multi_voice_enabled: 0 });
api.regler(LIVRE_UNIQUE, 0, {}, false);
const unique = api._buildPlaylist(0);
egal('une unite par phrase', unique.length, 3);
verifier('TOUTES les unites portent la voix du menu (narration et repliques)',
         unique.every(u => u.voice === MENU),
         JSON.stringify(unique.map(u => u.voice)));
verifier('et la vitesse du menu (rate nul partout)',
         unique.every(u => u.rate === null),
         JSON.stringify(unique.map(u => u.rate)));

console.log('');
console.log('3) « narrateur par chapitre » est NEUTRALISE en lecteur unique');
// Le reglage est ALLUME et le chapitre 0 est raconte par Bran : en voix multiples
// la narration serait lue par Bran ; en lecteur unique, tout reste au menu.
api.regler(LIVRE_UNIQUE, 0, { 0: { nom: 'Bran_Stark', source: 'titre' } }, true);
egal('narration -> la voix du menu', api._voiceForSentence(0).voice, MENU);
egal('replique de Bran -> la MEME voix', api._voiceForSentence(1).voice, MENU);
const avecPov = api._buildPlaylist(0);
verifier('la playlist entiere est au menu, POV compris',
         avecPov.every(u => u.voice === MENU),
         JSON.stringify(avecPov.map(u => u.voice)));
// Le reglage n'est PAS efface : en revenant aux voix multiples, on le retrouve.
api.regler(LIVRE, 0, { 0: { nom: 'Bran_Stark', source: 'titre' } }, true);
egal('de retour en voix multiples : la narration redevient celle de Bran',
     api._voiceForSentence(0).voice, 'qwen:BRAN');
egal('et sa replique garde SA voix', api._voiceForSentence(1).voice, 'qwen:BRAN');
verifier('le lecteur integre dit « Narrateur » (plus le personnage) en lecteur unique',
         source.includes('const nom = _estLecteurUnique() ? null : _personnageDePhrase(idx);'));

console.log('');
console.log('4) le bouton : « Voix multiples » [fleche] « Lecteur unique »');
const posMulti  = html.indexOf('id="multivoice-libelle-multi"');
const posFleche = html.indexOf('id="multivoice-btn"');
const posUnique = html.indexOf('id="multivoice-libelle-unique"');
verifier('les trois elements existent dans la page',
         posMulti > 0 && posFleche > 0 && posUnique > 0,
         posMulti + ' / ' + posFleche + ' / ' + posUnique);
verifier('la fleche est ENTRE les deux libelles (l ordre de Laurent)',
         posMulti < posFleche && posFleche < posUnique,
         posMulti + ' / ' + posFleche + ' / ' + posUnique);
verifier('le groupe est dans la barre du lecteur (#reader-settings)',
         html.indexOf('id="reader-settings"') < posMulti);
verifier('le cote « Voix multiples » est grise quand le livre n est pas caste',
         source.includes("libelleMulti.classList.toggle('indisponible', !caste)"));
verifier('le cote actif est marque (classe actif)',
         source.includes("libelleMulti.classList.toggle('actif', multi)")
         && source.includes("libelleUnique.classList.toggle('actif', !multi)"));
verifier('la fleche pointe vers le cote ACTIF (gauche en multi, droite en unique)',
         source.includes("btn.textContent = multi ? '\\u2190' : '\\u2192';"));
verifier('en casting en cours ou en erreur, les libelles s effacent',
         source.includes("groupe.classList.toggle('seul', seul)")
         && css.includes('#multivoice-bascule.seul .bascule-libelle'));
for (const classe of ['.bascule-libelle {', '.bascule-libelle.actif {',
                      '.bascule-libelle.indisponible {', '#multivoice-bascule {']) {
  verifier('style ' + classe + ' declare', css.includes(classe));
}

console.log('');
console.log('5) le clic BASCOULE le mode de lecture (jamais le casting)');
const debutClic = source.indexOf('async function _onMultivoiceBtnClick');
const blocClic  = source.slice(debutClic, source.indexOf('\n}', debutClic));
verifier('un livre caste passe par _basculerModeLecture',
         blocClic.includes('await _basculerModeLecture();'));
verifier('il n ouvre PLUS la fenetre du casting',
         !blocClic.includes('_openCastModal'),
         blocClic.slice(0, 200));
verifier('un livre non caste garde le depart du casting (fenetre des moteurs)',
         blocClic.includes('_openProviderModal();'));
// La bascule elle-meme : UNE ecriture, le drapeau du livre.
const debutBascule = source.indexOf('async function _basculerModeLecture');
const blocBascule = source.slice(debutBascule,
                                 source.indexOf('\n}', debutBascule));
verifier('elle appelle la route du mode de lecture',
         blocBascule.includes("'/multi_voice?user_id='"));
verifier('en PUT, avec { actif }',
         blocBascule.includes("method:  'PUT'")
         && blocBascule.includes('JSON.stringify({ actif: actif })'));
verifier('elle met a jour le livre ouvert (drapeau)',
         blocBascule.includes('_currentBookData.multi_voice_enabled ='));
verifier('elle redessine le bouton et le reglage du narrateur',
         blocBascule.includes('_updateMultivoiceBtn();')
         && blocBascule.includes('_majBoutonNarrateurChapitre();'));
verifier('elle relance la lecture en cours (le changement s entend tout de suite)',
         blocBascule.includes('_stopTTS();') && blocBascule.includes('_startTTS();'));
verifier('elle ne touche a AUCUNE donnee du casting (aucune route de voix)',
         !blocBascule.includes('/cast')
         && !blocBascule.includes('speaker_attribution'));

console.log('');
console.log('6) le chemin vers le casting reste ouvert (bouton dedie)');
verifier('un bouton « Casting » existe dans la page',
         html.includes('id="cast-open-btn"'));
verifier('il est cache tant que le livre n est pas caste',
         source.includes("btnCasting.classList.toggle('hidden', !caste)"));
verifier('son clic ouvre la fenetre du casting',
         /getElementById\('cast-open-btn'\)\.addEventListener\('click',[\s\S]{0,220}_openCastModal\(true\)/
           .test(source));

console.log('');
console.log('7) le reglage « narrateur par chapitre » est GRISE en lecteur unique');
const debutConst = source.indexOf('const LIBELLE_NARRATEUR_UNIQUE');
const debutFnBouton = source.indexOf('function _majBoutonNarrateurChapitre');
if (debutConst < 0 || debutFnBouton <= debutConst) {
  console.error('ECHEC : le bouton du narrateur par chapitre est introuvable');
  process.exit(1);
}
const codeBouton = source.slice(debutConst, debutFnBouton)
                 + extraireFonction('_majBoutonNarrateurChapitre');
function etatBoutonNarrateur(reglage, uniqueMode) {
  const fauxBouton = {
    textContent: '', title: '', disabled: false, attributs: {},
    setAttribute(nom, valeur) { this.attributs[nom] = valeur; },
  };
  const fabrique = new Function('_narrateurParChapitre', '_estLecteurUnique',
                                'document',
    codeBouton + '\nreturn _majBoutonNarrateurChapitre;');
  fabrique(reglage, () => uniqueMode, { getElementById: () => fauxBouton })();
  return fauxBouton;
}
const enMulti = etatBoutonNarrateur(true, false);
egal('voix multiples, reglage allume : « Narrateur : par chapitre »',
     enMulti.textContent, '\uD83C\uDFAD Narrateur : par chapitre');
egal('... et le bouton reste cliquable', enMulti.disabled, false);
egal('... et annonce son etat (aria-pressed)', enMulti.attributs['aria-pressed'], 'true');
const enUnique = etatBoutonNarrateur(true, true);
egal('lecteur unique : le bouton affiche « Narrateur : unique »',
     enUnique.textContent, '\uD83D\uDCD6 Narrateur : unique');
egal('... il est GRISE', enUnique.disabled, true);
egal('... et n est plus annonce comme allume', enUnique.attributs['aria-pressed'], 'false');
verifier('son explication dit que le reglage est conserve',
         enUnique.title.includes('lecteur unique')
         && enUnique.title.includes('conserv'), enUnique.title);
const sansReglage = etatBoutonNarrateur(false, false);
egal('reglage eteint en voix multiples : le bouton reste actif',
     sansReglage.disabled, false);
verifier('le clic du reglage est ignore en lecteur unique',
         /if \(_estLecteurUnique\(\)\) return;/.test(source));

console.log('');
console.log(echecs === 0 ? 'TOUT EST OK' : echecs + ' VERIFICATION(S) EN ECHEC');
process.exit(echecs === 0 ? 0 : 1);
