@echo off
chcp 65001 >nul
rem ---------------------------------------------------------------------
rem  LA CONTINUITE ENTRE LES PHRASES -- banc d'ecoute Qwen
rem  NIMM ePub -- 25/10/2026 -- demande de Laurent :
rem  " je sens quelques ruptures entre les phrases [...] comme si la
rem    phrase etait lue avec une intention differente "
rem
rem  CE QU'IL FAIT : il fait dire TROIS phrases reelles et consecutives
rem  d'un livre (22/11/63) a la meme voix, de SIX facons differentes, et
rem  pose le lot d'ecoute dans test_voix\ecoute_continuite_<date>\.
rem
rem  A  aujourd'hui : trois requetes separees (2 prises)
rem  B  les trois phrases en UNE seule requete (2 prises)
rem  C  la phrase A sert de reference a B, puis B a C (" il s'ecoute ")
rem  D  trois requetes, mais graine figee et temperature 0,6
rem  E  l'audio de B, decoupe en trois : ou tomberaient les frontieres ?
rem  F  le contexte glissant de Kyutai (fin de la phrase + phrase)
rem
rem  IL PARLE AU MOTEUR DEJA ALLUME (port 8086) et ne le modifie pas.
rem  Mets la LECTURE EN PAUSE le temps du banc : le lecteur et le banc
rem  se partageraient le moteur.
rem
rem  RIEN N'EST MODIFIE : ni la base, ni les voix, ni le cache du lecteur.
rem  Compte quelques minutes. AUCUN caractere exotique.
rem ---------------------------------------------------------------------
setlocal
title NIMM ePub - LA CONTINUITE ENTRE LES PHRASES (Qwen)
cd /d "%~dp0.."

set BANC=test_voix\_banc_qwen_continuite.py
set SUIVI=test_voix\_dernier_lot_continuite.txt

if not exist "%BANC%" goto :pas_de_banc
if not exist "qwen_tts_service\voix\references.csv" goto :pas_de_voix

where python >nul 2>&1
if errorlevel 1 goto :pas_de_python

echo ======================================================
echo   NIMM ePub - LA CONTINUITE ENTRE LES PHRASES
echo ======================================================
echo.
echo   Trois phrases reelles de 22/11/63, la meme voix, six
echo   facons de les demander au moteur :
echo.
echo     A  aujourd'hui (trois requetes, deux prises)
echo     B  les trois phrases en UNE requete (deux prises)
echo     C  la phrase A sert de reference a B (" il s'ecoute ")
echo     D  graine figee et temperature 0,6
echo     E  l'audio de B decoupe en trois
echo     F  le contexte glissant de Kyutai
echo.
echo   Le moteur Qwen doit etre allume, et la LECTURE EN PAUSE
echo   (le banc et le lecteur se partageraient le moteur).
echo.
echo   Compte quelques minutes. Ferme cette fenetre pour interrompre.
echo.

python "%BANC%" %*
set CODE=%ERRORLEVEL%

echo.
if not "%CODE%"=="0" goto :avec_erreur

echo ======================================================
echo   C'EST PRET
echo ======================================================
echo.
echo   Le dossier d'ecoute va s'ouvrir, avec LISEZ-MOI.txt.
echo   Ecoute dans l'ordre A, A, B, B, C, D, E, F, puis
echo   ecris tes verdicts dans index_ecoute.txt.
echo.
if not exist "%SUIVI%" goto :pas_de_suivi
set /p LOT=<"%SUIVI%"
start "" explorer "%LOT%"
timeout /t 2 /nobreak >nul
if exist "%LOT%\LISEZ-MOI.txt" start "" notepad.exe "%LOT%\LISEZ-MOI.txt"
echo.
pause
exit /b 0

:pas_de_suivi
start "" explorer "test_voix"
echo.
pause
exit /b 0

:avec_erreur
echo   Le banc s'est arrete (code %CODE%).
echo.
echo   - " ne repond pas sur le port 8086 " : allume le moteur avec
echo     qwentts_service\DEMARRER_QWENTTS_CPP_GPU.bat, puis relance.
echo   - " PLUS ANCIEN que ce banc " : ferme la fenetre du moteur,
echo     puis relance-le avec le meme fichier .bat, et relance le banc.
echo.
pause
exit /b %CODE%

:pas_de_banc
echo   SCRIPT INTROUVABLE : %BANC%
echo.
pause
exit /b 1

:pas_de_voix
echo   LES VOIX SONT INTROUVABLES : qwen_tts_service\voix\references.csv
echo.
pause
exit /b 1

:pas_de_python
echo   PYTHON EST INTROUVABLE. Ouvre START.bat une fois : il verifie
echo   l'installation du lecteur, qui installe Python.
echo.
pause
exit /b 1
