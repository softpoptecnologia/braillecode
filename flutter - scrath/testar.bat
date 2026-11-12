@echo off
echo ========================================
echo   TESTANDO BRILLECODE
echo ========================================
echo.

echo [1/5] Verificando versao do Flutter...
flutter --version
echo.

echo [2/5] Instalando dependencias...
flutter pub get
echo.

echo [3/5] Verificando erros de analise...
flutter analyze
echo.

echo [4/5] Executando testes unitarios...
flutter test
echo.

echo [5/5] Verificando dispositivos disponiveis...
flutter devices
echo.

echo ========================================
echo   TESTES CONCLUIDOS!
echo ========================================
pause



