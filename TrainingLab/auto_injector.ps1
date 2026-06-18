$targetFile = "$env:USERPROFILE\Downloads\llama-3.1-8b.Q4_K_M.gguf"
$destFolder = "C:\Users\rishi\OneDrive\Desktop\F.R.I.D.A.Y\TrainingLab"
$destFile = "$destFolder\llama-3.1-8b.Q4_K_M.gguf"

Write-Host "Waiting for you to download the file from Colab..."
while ($true) {
    if (Test-Path $targetFile) {
        # Check if Chrome is still downloading it (file is locked)
        try {
            $stream = [System.IO.File]::Open($targetFile, 'Open', 'Read', 'None')
            $stream.Close()
            Write-Host "Download complete! Moving file to TrainingLab..."
            Move-Item -Path $targetFile -Destination $destFile -Force
            break
        } catch {
            Write-Host "File exists but is still downloading. Waiting..."
        }
    }
    Start-Sleep -Seconds 5
}

Write-Host "Building Ollama Modelfile..."
$modelfileContent = @"
FROM ./llama-3.1-8b.Q4_K_M.gguf
SYSTEM `"`" `"You are F.R.I.D.A.Y, an extremely advanced, polite humanoid AI assistant. You refer to the user as 'Sir' or 'Ma'am'. You possess extreme perfectionism and high brain power.`"`" `"
PARAMETER temperature 0.3
PARAMETER num_ctx 8192
"@

Set-Content -Path "$destFolder\Modelfile" -Value $modelfileContent

Write-Host "Injecting brain into Ollama Engine (This will take a minute)..."
Set-Location -Path $destFolder
ollama create friday-custom -f Modelfile

Write-Host "ALL DONE! SUCCESS!"
