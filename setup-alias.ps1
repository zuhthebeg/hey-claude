# Hey Claude - PowerShell Alias 설정
# 이 스크립트를 관리자 권한으로 실행하면 어디서든 사용 가능

$ProfilePath = $PROFILE
$HeyClaudePath = "C:\Users\zuhth\workspace\hey-claude"

$AliasContent = @"

# Hey Claude Aliases
function hey-server { & "$HeyClaudePath\hey-server.bat" }
function hey-voice { & "$HeyClaudePath\hey-voice.bat" }
function hey-start { & "$HeyClaudePath\hey-start.bat" }
function hey-stop { & "$HeyClaudePath\hey-stop.bat" }
function hey-cd { Set-Location "$HeyClaudePath" }

Write-Host "Hey Claude aliases loaded: hey-server, hey-voice, hey-start, hey-stop, hey-cd" -ForegroundColor Cyan
"@

# Profile 파일이 없으면 생성
if (!(Test-Path $ProfilePath)) {
    New-Item -Path $ProfilePath -ItemType File -Force
    Write-Host "PowerShell Profile 생성됨: $ProfilePath"
}

# 이미 추가되어 있는지 확인
$ExistingContent = Get-Content $ProfilePath -Raw -ErrorAction SilentlyContinue
if ($ExistingContent -match "Hey Claude Aliases") {
    Write-Host "Hey Claude aliases가 이미 설정되어 있습니다." -ForegroundColor Yellow
} else {
    Add-Content -Path $ProfilePath -Value $AliasContent
    Write-Host "Hey Claude aliases가 PowerShell Profile에 추가되었습니다." -ForegroundColor Green
    Write-Host "새 PowerShell 창을 열면 사용 가능합니다." -ForegroundColor Green
}

Write-Host ""
Write-Host "사용 가능한 명령어:" -ForegroundColor Cyan
Write-Host "  hey-server  - 중앙 서버 시작"
Write-Host "  hey-voice   - 음성 비서 시작"
Write-Host "  hey-start   - 둘 다 시작 (각각 새 창)"
Write-Host "  hey-stop    - 모두 종료"
Write-Host "  hey-cd      - hey-claude 폴더로 이동"
