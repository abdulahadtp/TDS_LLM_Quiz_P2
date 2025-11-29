# PowerShell script with curl commands for testing the API
# Run this script in PowerShell

$BASE_URL = "http://localhost:8000"
$EMAIL = "22f2000647@ds.study.iitm.ac.in"
$SECRET = "Procastination"
$DEMO_URL = "https://tds-llm-analysis.s-anand.net/demo"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "LLM Quiz Agent API - PowerShell Test Commands" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Test 1: Health Check
Write-Host "1. Health Check:" -ForegroundColor Yellow
Write-Host "Invoke-WebRequest -Uri $BASE_URL/health -Method GET" -ForegroundColor Gray
$response = Invoke-WebRequest -Uri "$BASE_URL/health" -Method GET -UseBasicParsing
Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
Write-Host "Response: $($response.Content)" -ForegroundColor White
Write-Host ""

# Test 2: Valid Request
Write-Host "2. Valid Request (200 expected):" -ForegroundColor Yellow
$body = @{
    email = $EMAIL
    secret = $SECRET
    url = "https://example.com"
} | ConvertTo-Json

Write-Host "Invoke-WebRequest -Uri $BASE_URL/ -Method POST -Body (JSON)" -ForegroundColor Gray
try {
    $response = Invoke-WebRequest -Uri "$BASE_URL/" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "Response: $($response.Content)" -ForegroundColor White
} catch {
    Write-Host "Error: $_" -ForegroundColor Red
}
Write-Host ""

# Test 3: Invalid Secret (403 expected)
Write-Host "3. Invalid Secret (403 expected):" -ForegroundColor Yellow
$body = @{
    email = $EMAIL
    secret = "wrong_secret"
    url = "https://example.com"
} | ConvertTo-Json

Write-Host "Invoke-WebRequest -Uri $BASE_URL/ -Method POST -Body (JSON with wrong secret)" -ForegroundColor Gray
try {
    $response = Invoke-WebRequest -Uri "$BASE_URL/" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor $(if ($response.StatusCode -eq 403) { "Green" } else { "Red" })
    Write-Host "Response: $($response.Content)" -ForegroundColor White
} catch {
    if ($_.Exception.Response.StatusCode -eq 403) {
        Write-Host "Status: 403 (Expected)" -ForegroundColor Green
    } else {
        Write-Host "Error: $_" -ForegroundColor Red
    }
}
Write-Host ""

# Test 4: Malformed JSON (400 expected)
Write-Host "4. Malformed JSON (400 expected):" -ForegroundColor Yellow
$body = '{"email": "' + $EMAIL + '", "secret": "' + $SECRET + '", "url":}'

Write-Host "Invoke-WebRequest -Uri $BASE_URL/ -Method POST -Body (malformed JSON)" -ForegroundColor Gray
try {
    $response = Invoke-WebRequest -Uri "$BASE_URL/" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor $(if ($response.StatusCode -eq 400) { "Green" } else { "Red" })
    Write-Host "Response: $($response.Content)" -ForegroundColor White
} catch {
    if ($_.Exception.Response.StatusCode -eq 400) {
        Write-Host "Status: 400 (Expected)" -ForegroundColor Green
    } else {
        Write-Host "Error: $_" -ForegroundColor Red
    }
}
Write-Host ""

# Test 5: Demo URL (Full functional test)
Write-Host "5. Demo URL Functional Test:" -ForegroundColor Yellow
Write-Host "⚠️  This will start background processing. Check server logs for progress." -ForegroundColor Magenta
$body = @{
    email = $EMAIL
    secret = $SECRET
    url = $DEMO_URL
} | ConvertTo-Json

$response = Read-Host "Run demo URL test? (y/n)"
if ($response -eq "y" -or $response -eq "Y") {
    Write-Host "Invoke-WebRequest -Uri $BASE_URL/ -Method POST -Body (demo URL)" -ForegroundColor Gray
    try {
        $response = Invoke-WebRequest -Uri "$BASE_URL/" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
        Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
        Write-Host "Response: $($response.Content)" -ForegroundColor White
        Write-Host "✅ Request sent. Monitor server logs to see background processing." -ForegroundColor Green
    } catch {
        Write-Host "Error: $_" -ForegroundColor Red
    }
} else {
    Write-Host "Skipping demo URL test" -ForegroundColor Gray
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Testing complete!" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan


