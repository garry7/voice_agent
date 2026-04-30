# Get API key from .env
$env:OPENAI_API_KEY = Get-Content .env | Select-String "OPENAI_API_KEY" | ForEach-Object { $_.Line.Split('=')[1] }

Write-Host "Testing OpenRouter API with curl..." -ForegroundColor Cyan
Write-Host "API Key: sk-or...$($env:OPENAI_API_KEY.Substring($env:OPENAI_API_KEY.Length-10))"

# Test 1: List models (should work)
Write-Host "`n[1] Testing models.list endpoint..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Method Get `
        -Uri "https://openrouter.ai/api/v1/models" `
        -Headers @{ "Authorization" = "Bearer $env:OPENAI_API_KEY" }
    Write-Host "Models count: $($response.data.Count)" -ForegroundColor Green
    Write-Host "First 3 models:" -ForegroundColor Green
    $response.data[0..2] | ForEach-Object { Write-Host "  - $($_.id)" }
} catch {
    Write-Host "Error: $_" -ForegroundColor Red
}

Write-Host "`n[2] Testing chat.completions endpoint..." -ForegroundColor Yellow
$body = @{
    model = "gpt-3.5-turbo"
    messages = @(@{role = "user"; content = "Say OK"})
    max_tokens = 10
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Method Post `
        -Uri "https://openrouter.ai/api/v1/chat/completions" `
        -Headers @{
            "Authorization" = "Bearer $env:OPENAI_API_KEY"
            "Content-Type" = "application/json"
            "HTTP-Referer" = "http://localhost:3000"
            "X-Title" = "Voice Agent Test"
        } `
        -Body $body
    Write-Host "Response: $($response.choices[0].message.content)" -ForegroundColor Green
    Write-Host "Usage: $($response.usage.total_tokens) tokens" -ForegroundColor Green
} catch {
    Write-Host "Error status: $($_.Exception.Response.StatusCode)" -ForegroundColor Red
    $err = $_.Exception.Response.GetResponseStream()
    $reader = New-Object System.IO.StreamReader($err)
    $errorBody = $reader.ReadToEnd()
    Write-Host "Error body: $errorBody" -ForegroundColor Yellow
}
