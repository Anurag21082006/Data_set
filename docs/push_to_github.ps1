param(
    [Parameter(Mandatory=$true)]
    [string]$RepoUrl
)

Write-Host "Linking remote origin -> $RepoUrl" -ForegroundColor Cyan
git remote remove origin 2>$null
git remote add origin $RepoUrl
git branch -M main
Write-Host "Pushing main branch with full commit history..." -ForegroundColor Cyan
git push -u origin main
if ($LASTEXITCODE -eq 0) {
    Write-Host "Success! Your Week 6 Capstone is live at $RepoUrl" -ForegroundColor Green
} else {
    Write-Host "Push failed. Ensure you are authenticated with GitHub (Credential Manager / PAT)." -ForegroundColor Red
}
