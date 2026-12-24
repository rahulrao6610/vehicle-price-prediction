$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Invoke-CheckedCommand {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) {throw "$Program failed. Check the message above."}
}
if (!(Get-Command git -ErrorAction SilentlyContinue) -or !(Get-Command gh -ErrorAction SilentlyContinue)) {
    throw "Install Git and GitHub CLI, then restart VS Code."
}
if (!(Test-Path .git)) {
    Invoke-CheckedCommand git @("init","-b","main")
}
if ((git branch --show-current) -ne "main") {throw "Use a fresh extraction or switch to main."}
if ((git remote) -contains 'origin') {throw "Origin exists. Check git remote -v before pushing updates."}
gh auth status --hostname github.com
if ($LASTEXITCODE -ne 0) {
    Invoke-CheckedCommand gh @("auth","login","--hostname","github.com","--web","--git-protocol","https")
}
$account = gh api user --jq .login
if ($LASTEXITCODE -ne 0) {throw "GitHub sign-in failed."}
Invoke-CheckedCommand gh @("auth","setup-git","--hostname","github.com")
Invoke-CheckedCommand git @("add","--","app.py","features.py","train.py","test_app.py","requirements.txt","vehicle.joblib","README.md",".gitignore",".streamlit/config.toml","publish.ps1")
git diff --cached --quiet
if ($LASTEXITCODE -eq 1) {
    Invoke-CheckedCommand git @("-c","user.name=$account","-c","user.email=$account@users.noreply.github.com","commit","-m","Add vehicle price estimator and evaluation dashboard")
}
Invoke-CheckedCommand gh @("repo","create","$account/vehicle-price-prediction","--private","--source=.","--remote=origin","--push")
Write-Host "https://github.com/$account/vehicle-price-prediction"
Start-Process "https://share.streamlit.io/"
