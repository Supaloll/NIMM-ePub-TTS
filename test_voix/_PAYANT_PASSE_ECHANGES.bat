@echo off
chcp 65001 >nul
title NIMM ePub - passer les dialogues en revue (PAYANT)
cd /d "%~dp0"

rem ============================================================
rem  LA PASSE ECHANGES (15/12/2026, demande de Laurent)
rem
rem  Relire chaque ECHANGE DE DIALOGUE comme une conversation
rem  (le modele voit tout l'echange, plus des phrases isolees).
rem  On ne renvoie que les echanges SUSPECTS : deux repliques de
rem  suite au meme personnage, ou un paragraphe a deux voix.
rem
rem  Ce lanceur fait DEUX choses, dans l'ordre :
rem    1. la verification GRATUITE (echanges retenus, cout estime) ;
rem    2. si tu reponds OUI : la passe IA (PAYANT).
rem
rem  ATTENTION : la passe interroge Gemini -- environ 1 centime pour
rem  un chapitre, 10 centimes pour tout Terrienne. Sans reponse
rem  « OUI », rien n'est appele.
rem
rem  Elle N'ECRIT RIEN DANS LA BASE : elle laisse un fichier
rem  test_voix\passe_echanges_<Titre>_<date>.json. C'est Cline qui
rem  l'applique ensuite, apres ta lecture.
rem
rem  Aucun moteur de voix ni serveur NIMM n'est necessaire.
rem ============================================================

echo.
echo  ============================================================
echo   LA PASSE ECHANGES - les dialogues relus comme des conversations
echo  ============================================================
echo.
echo   Rien a allumer : ce script interroge l'API d'IA directement.
echo.
set LIVRE=44
set /p LIVRE=Numero du livre a analyser [%LIVRE%] :
if "%LIVRE%"=="" set LIVRE=44
set CHAPITRE=
set /p CHAPITRE=Un seul chapitre ? (numero, ou Entree pour tout le livre) :
if "%CHAPITRE%"=="" goto tout

echo.
echo  ------------------------------------------------------------
echo   Verification GRATUITE : chapitre %CHAPITRE% seulement
echo  ------------------------------------------------------------
echo.
python _PAYANT_passe_echanges.py --livre %LIVRE% --chapitre %CHAPITRE% --verifier
echo.
choice /c ON /n /m "  Lancer la passe IA pour de vrai (donc payer) ? [O = oui, N = non] "
if errorlevel 2 goto fin
echo.
echo  C'est parti (quelques secondes)...
echo.
python _PAYANT_passe_echanges.py --livre %LIVRE% --chapitre %CHAPITRE% --je-paie
goto fin

:tout
echo.
echo  ------------------------------------------------------------
echo   Verification GRATUITE : tout le livre
echo  ------------------------------------------------------------
echo.
python _PAYANT_passe_echanges.py --livre %LIVRE% --verifier
echo.
choice /c ON /n /m "  Lancer la passe IA pour de vrai (donc payer) ? [O = oui, N = non] "
if errorlevel 2 goto fin
echo.
echo  C'est parti (quelques minutes : un appel par echange)...
echo.
python _PAYANT_passe_echanges.py --livre %LIVRE% --je-paie

:fin
echo.
echo  ============================================================
echo   Rien n'a ete ecrit dans la base.
echo   Le resultat est dans test_voix\passe_echanges_*.json
echo   (c'est Cline qui l'applique ensuite, apres ta lecture).
echo  ============================================================
echo.
pause
