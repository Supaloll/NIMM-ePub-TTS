@echo off
chcp 65001 >nul
title NIMM ePub - qui raconte chaque chapitre (PAYANT)
cd /d "%~dp0"

rem ============================================================
rem  QUI RACONTE CHAQUE CHAPITRE ? (14/12/2026)
rem
rem  Pour les livres ou le TITRE des chapitres ne dit PAS qui raconte
rem  (Terrienne : Anne Collodi a la 1re personne, un narrateur externe
rem  a la 3e personne, et les chapitres s'appellent « Chapitre N »).
rem
rem  Ce lanceur fait DEUX choses, dans l'ordre :
rem    1. la verification GRATUITE (chapitres, cout estime) ;
rem    2. si tu reponds OUI : la passe IA (PAYANT).
rem
rem  ATTENTION : la passe interroge Gemini -- compte environ 2 centimes
rem  pour Terrienne (34 chapitres, un appel chacun). Sans reponse
rem  « OUI », rien n'est appele.
rem
rem  Elle N'ECRIT RIEN DANS LA BASE : elle laisse un fichier
rem  test_voix\narrateur_par_chapitre_<Titre>_<date>.json. C'est Cline
rem  qui l'applique ensuite (table pov_narrateurs), apres ta lecture.
rem
rem  Aucun moteur de voix ni serveur NIMM n'est necessaire.
rem ============================================================

echo.
echo  ============================================================
echo   QUI RACONTE CHAQUE CHAPITRE ? (passe IA, PAYANTE)
echo  ============================================================
echo.
echo   Rien a allumer : ce script interroge l'API d'IA directement.
echo.
set LIVRE=44
set /p LIVRE=Numero du livre a analyser [%LIVRE%] :
if "%LIVRE%"=="" set LIVRE=44

echo.
echo  ------------------------------------------------------------
echo   Verification GRATUITE : chapitres et cout estime
echo  ------------------------------------------------------------
echo.
python _PAYANT_narrateur_par_chapitre.py --livre %LIVRE% --verifier

echo.
choice /c ON /n /m "  Lancer la passe IA pour de vrai (donc payer) ? [O = oui, N = non] "
if errorlevel 2 goto fin

echo.
echo  C'est parti (quelques dizaines de secondes)...
echo.
python _PAYANT_narrateur_par_chapitre.py --livre %LIVRE% --je-paie

:fin
echo.
echo  ============================================================
echo   Rien n'a ete ecrit dans la base.
echo   Le resultat est dans test_voix\narrateur_par_chapitre_*.json
echo   (c'est Cline qui l'applique ensuite, apres ta lecture).
echo  ============================================================
echo.
pause
