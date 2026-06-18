@echo off
echo ========================================================
echo   F.R.I.D.A.Y Machine Learning Environment Setup
echo ========================================================

echo 1/3: Creating a new isolated virtual environment for Machine Learning...
python -m venv ml_venv
call ml_venv\Scripts\activate.bat

echo 2/3: Installing PyTorch with CUDA 12.1 support (This is a ~2.5GB download!)...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

echo 3/3: Installing Unsloth (Advanced Finetuning) and HuggingFace libraries...
pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
pip install --no-deps trl peft accelerate bitsandbytes
pip install datasets transformers

echo ========================================================
echo   SETUP COMPLETE!
echo ========================================================
echo To start training your model, open your terminal and run:
echo 1. cd TrainingLab
echo 2. ml_venv\Scripts\activate
echo 3. python train.py
echo.
pause
