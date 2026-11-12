@echo off
echo ========================================
echo Buscando imagens de debug no celular
echo ========================================
echo.

REM Tenta encontrar o pacote do app
set PACKAGE=com.example.brillecode

echo Tentando encontrar o diretorio de debug...
echo.

REM Tenta acessar via run-as (requer app em modo debug)
echo Tentativa 1: Via run-as (app em modo debug)...
adb shell run-as %PACKAGE% ls -la /data/data/%PACKAGE%/app_flutter/debug_images/ 2>nul
if %errorlevel% == 0 (
    echo.
    echo Encontrado! Copiando imagens...
    adb shell run-as %PACKAGE% cp -r /data/data/%PACKAGE%/app_flutter/debug_images /sdcard/brillecode_debug_images
    adb pull /sdcard/brillecode_debug_images ./debug_images
    echo.
    echo Imagens copiadas para: ./debug_images/
    goto :end
)

REM Tenta diretorio externo
echo.
echo Tentativa 2: Diretorio externo...
adb shell ls -la /storage/emulated/0/Android/data/%PACKAGE%/files/debug_images/ 2>nul
if %errorlevel% == 0 (
    echo.
    echo Encontrado! Copiando imagens...
    adb pull /storage/emulated/0/Android/data/%PACKAGE%/files/debug_images ./debug_images
    echo.
    echo Imagens copiadas para: ./debug_images/
    goto :end
)

REM Tenta diretorio temporario
echo.
echo Tentativa 3: Diretorio temporario...
adb shell run-as %PACKAGE% ls -la /data/data/%PACKAGE%/cache/debug_images/ 2>nul
if %errorlevel% == 0 (
    echo.
    echo Encontrado! Copiando imagens...
    adb shell run-as %PACKAGE% cp -r /data/data/%PACKAGE%/cache/debug_images /sdcard/brillecode_debug_images
    adb pull /sdcard/brillecode_debug_images ./debug_images
    echo.
    echo Imagens copiadas para: ./debug_images/
    goto :end
)

echo.
echo Nao foi possivel encontrar as imagens automaticamente.
echo.
echo Verifique os logs do aplicativo quando processar uma imagem.
echo Procure por mensagens que comecam com: ">>> DEBUG:"
echo.
echo Ou tente manualmente:
echo   adb shell run-as %PACKAGE% ls -la /data/data/%PACKAGE%/app_flutter/
echo   adb shell run-as %PACKAGE% ls -la /data/data/%PACKAGE%/cache/

:end
pause


