Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  TESTANDO BRILLECODE" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/5] Verificando versao do Flutter..." -ForegroundColor Yellow
flutter --version
Write-Host ""

Write-Host "[2/5] Instalando dependencias..." -ForegroundColor Yellow
flutter pub get
Write-Host ""

Write-Host "[3/5] Verificando erros de analise..." -ForegroundColor Yellow
flutter analyze
Write-Host ""

Write-Host "[4/5] Executando testes unitarios..." -ForegroundColor Yellow
flutter test
Write-Host ""

Write-Host "[5/5] Verificando dispositivos disponiveis..." -ForegroundColor Yellow
flutter devices
Write-Host ""

Write-Host "========================================" -ForegroundColor Green
Write-Host "  TESTES CONCLUIDOS!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Pressione qualquer tecla para continuar..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")



