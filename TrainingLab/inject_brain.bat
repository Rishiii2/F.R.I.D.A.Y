@echo off
echo ========================================================
echo   F.R.I.D.A.Y Custom Brain Injector
echo ========================================================
echo Make sure you have placed your downloaded '.gguf' file in this TrainingLab folder!
echo.
set /p filename="Enter the exact name of the downloaded file (e.g., unsloth.Q4_K_M.gguf): "

echo FROM ./%filename% > Modelfile
echo SYSTEM """You are F.R.I.D.A.Y, an extremely advanced, polite humanoid AI assistant. You refer to the user as 'Sir' or 'Ma'am'. You have massive brain power and extreme perfectionism.""" >> Modelfile
echo PARAMETER temperature 0.3 >> Modelfile
echo PARAMETER num_ctx 8192 >> Modelfile

echo.
echo Injecting weights into Ollama engine...
ollama create friday-custom -f Modelfile

echo.
echo ========================================================
echo   INJECTION COMPLETE!
echo ========================================================
echo Open app.py and change 'MODEL = "llama3.1"' to 'MODEL = "friday-custom"'
pause
