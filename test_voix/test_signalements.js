// Verifie les SIGNETS DE PRE-DEBUG (demande de Laurent, 12/12/2026).
// ----------------------------------------------------------------------
// Ses mots : « ce qui me manque, c'est de pouvoir, quand je suis en train
// d'ecouter, tagger les phrases problematiques [...] un systeme de signet avec
// le probleme decrit ». Et sa regle : « Pas de correction alors que le lecteur
// est en route. »
//
// Ce que ce test protege :
//   1. LE BOUTON est dans la barre de LECTURE (a portee de pouce, pas dans le
//      tiroir du menu) : c'est le geste du volant ;
//   2. LA POSE envoie la position, la phrase et la VOIX -- et ne touche NI au
//      curseur, NI a la lecture, NI au casting ;
//   3. LA LISTE existe, et les CATEGORIES viennent du SERVEUR : la page ne
//      recopie pas la liste (un libelle change d'un cote, il change partout) ;
//   4. LES FONCTIONS PURES disent la verite (libelle, resume, texte raccourci).
//
// Tout est extrait du FICHIER REEL (frontend/app.js et index.html), jamais
// recopie : si un bloc est renomme ou deplace, le test echoue bruyamment.
//
// Usage : node test_voix/test_signalements.js
'use strict';

const fs = require('fs');
const path = require('path');

const RACINE = path.join(__dirname, '..');
const CHEMIN_APP = path.join(RACINE, 'frontend', 'app.js');
const CHEMIN_PAGE = path.join(RACINE, 'frontend', 'index.html');
const source = fs.readFileSync(CHEMIN_APP, 'utf8');
const page = fs.readFileSync(CHEMIN_PAGE, 'utf8');

let echecs = 0;
function verifier(nom, condition, detail) {
  if (condition) {
    console.log('  OK    ' + nom);
  } else {
    console.log('  ECHEC ' + nom + (detail !== undefined ? '  -> ' + detail : ''));
    echecs++;
  }
}

// --- 1. Le bouton du lecteur, et la liste ---
console.log('');
console.log('1) le bouton du lecteur et la liste');

const positionNav = page.indexOf('id="reader-nav"');
const positionReglages = page.indexOf('id="reader-settings"');
const positionBouton = page.indexOf('id="signaler-btn"');

verifier('le bouton signet existe dans la page', positionBouton >= 0);
verifier('il est dans la BARRE DE LECTURE (pas dans le tiroir)',
         positionNav >= 0 && positionBouton > positionNav
         && positionBouton < positionReglages,
         'nav=' + positionNav + ' bouton=' + positionBouton
         + ' reglages=' + positionReglages);

['signalements-panel', 'signalements-panel-inner', 'signalements-list',
 'signalements-vide', 'signalements-note', 'signalements-close-btn',
 'signalements-backdrop', 'signalements-open-btn', 'signalements-compte']
  .forEach(identifiant => {
    verifier('la page a #' + identifiant, page.indexOf('id="' + identifiant + '"') >= 0);
  });

// --- 2. La pose : ce qu'elle envoie, et ce qu'elle ne touche pas ---
console.log('');
console.log('2) la pose du signet');

const debutPose = source.indexOf('async function _signalerPhrase');
const finPose = debutPose < 0 ? -1 : source.indexOf('\nasync function _chargerSignalements', debutPose);
verifier('la fonction de pose existe', debutPose >= 0 && finPose > debutPose);
const corpsPose = (debutPose >= 0 && finPose > debutPose)
  ? source.slice(debutPose, finPose) : '';

verifier('elle poste sur /api/signalements/',
         corpsPose.indexOf("'/api/signalements/'") >= 0);
verifier('elle envoie le chapitre', corpsPose.indexOf('chapter_index: _currentChapter') >= 0);
verifier('elle envoie la phrase', corpsPose.indexOf('sentence_idx: _cursorIdx') >= 0);
verifier('elle envoie le TEXTE de la phrase', corpsPose.indexOf('texte: texte') >= 0);
verifier('elle envoie la VOIX employee', corpsPose.indexOf('voix: voix') >= 0);

// LA PROMESSE DE LAURENT : marquer ne change rien a ce qu'il entend.
['loadChapter', '_setCursor', '_stopTTS', '_startTTS', '/cast', '_runTTS']
  .forEach(interdit => {
    verifier('la pose ne touche pas a ' + interdit,
             corpsPose.indexOf(interdit) < 0);
  });

// --- 3. Les categories viennent du serveur ---
console.log('');
console.log('3) les categories viennent du serveur');

verifier('la page demande les categories',
         source.indexOf("fetch('/api/signalements/motifs')") >= 0);
verifier('elle ne recopie AUCUNE categorie en dur',
         source.indexOf('Mauvais locuteur') < 0
         && source.indexOf('Fin de r') < 0,
         'une categorie est ecrite en dur dans app.js');
verifier('le bouton Signets ouvre la liste',
         source.indexOf("getElementById('signalements-open-btn')") >= 0);
verifier('le compte est mis a jour a l ouverture du livre',
         source.indexOf('_majCompteSignets();') >= 0);

// --- 4. Les fonctions pures ---
console.log('');
console.log('4) les fonctions pures');

const debutBloc = source.indexOf('// --- DEBUT BLOC SIGNETS PUR');
const finBloc = source.indexOf('// --- FIN BLOC SIGNETS PUR ---');
if (debutBloc < 0 || finBloc < 0) {
  console.error('ECHEC : le bloc pur des signets est introuvable dans app.js');
  process.exit(1);
}
const code = source.slice(debutBloc, finBloc);

let _motifLisible, _resumeSignalement, _texteSignalement;
try {
  const fabrique = new Function(
    code + '\nreturn { _motifLisible, _resumeSignalement, _texteSignalement };');
  ({ _motifLisible, _resumeSignalement, _texteSignalement } = fabrique());
} catch (erreur) {
  console.error('ECHEC : le bloc extrait ne s\'evalue pas (' + erreur.message + ')');
  process.exit(1);
}

const MOTIFS = [{ cle: 'locuteur', libelle: 'Mauvais locuteur' },
                { cle: 'autre', libelle: 'Autre' }];

verifier('un signet sans categorie se dit non classe',
         String(_motifLisible('', MOTIFS)).indexOf('non class') >= 0,
         _motifLisible('', MOTIFS));
verifier('une categorie connue rend son libelle',
         _motifLisible('locuteur', MOTIFS) === 'Mauvais locuteur');
verifier('une categorie inconnue rend sa cle',
         _motifLisible('zzz', MOTIFS) === 'zzz');
verifier('sans liste chargee, la cle est rendue telle quelle',
         _motifLisible('locuteur') === 'locuteur');

const SEP = ' \u00B7 ';
verifier('le resume dit le chapitre et la phrase',
         _resumeSignalement({ chapter_index: 2, sentence_idx: 366 })
         === 'ch. 3' + SEP + 'phrase 367',
         _resumeSignalement({ chapter_index: 2, sentence_idx: 366 }));
verifier('le resume ajoute la voix quand elle est connue',
         _resumeSignalement({ chapter_index: 0, sentence_idx: 0, voix: 'qwen:abc' })
         === 'ch. 1' + SEP + 'phrase 1' + SEP + 'qwen:abc');
verifier('un signet vide ne fait pas planter le resume',
         _resumeSignalement(null) === 'ch. 1' + SEP + 'phrase 1');

verifier('un signet sans texte le dit',
         _texteSignalement({ texte: '' }).indexOf('non enregistr') >= 0);
verifier('les espaces multiples sont resserres',
         _texteSignalement({ texte: '  Bonjour   le   monde  ' }) === 'Bonjour le monde');
const long = _texteSignalement({ texte: 'a'.repeat(300) }, 100);
verifier('un texte long est raccourci',
         long.length === 101 && long.slice(-1) === '\u2026', long.length);
verifier('le texte court n est pas touche',
         _texteSignalement({ texte: 'Court.' }, 100) === 'Court.');

console.log('');
console.log(echecs === 0 ? 'TOUT EST OK' : echecs + ' VERIFICATION(S) EN ECHEC');
process.exit(echecs === 0 ? 0 : 1);
