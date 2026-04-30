# Check OpenRouter account status
$env:OPENAI_API_KEY = Get-Content .env | Select-String "OPENAI_API_KEY" | ForEach-Object { $_.Line.Split('=')[1] }

Write-Host "`n=== OpenRouter Account Check ===" -ForegroundColor Cyan
Write-Host "API Key: sk-or...$($env:OPENAI_API_KEY.Substring($env:OPENAI_API_KEY.Length-10))"
Write-Host "`n1. Checking if key can access account..." -ForegroundColor Yellow

try {
    $response = Invoke-RestMethod -Method Get `
        -Uri "https://openrouter.ai/api/v1/auth/key" `
        -Headers @{ "Authorization" = "Bearer $env:OPENAI_API_KEY" }
    Write-Host "   Account status: $($response.account.status)" -ForegroundColor Green
    Write-Host "   Account ID: $($response.account.id)" -ForegroundColor Green
    Write-Host "   Credits remaining: $($response.account.credits)" -ForegroundColor Green
} catch {
    Write-Host "   [ERROR] $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "`n2. Try logging in manually:" -ForegroundColor Yellow
    Write-Host "   URL: https://openrouter.ai/login" -ForegroundColor Cyan
    Write-Host "   If you can't log in, the account was never created or was deleted." -ForegroundColor Yellow
}
