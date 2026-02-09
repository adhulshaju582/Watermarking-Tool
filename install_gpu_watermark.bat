@echo off
echo ============================================================================
echo   GPU-Accelerated Watermarking System - Installation Script (Windows)
echo ============================================================================
echo.

REM Check Python
echo Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)
echo Python found!
echo.

REM Check GPU
echo Checking GPU availability...
nvidia-smi >nul 2>&1
if errorlevel 1 (
    echo WARNING: NVIDIA GPU not detected. Will use CPU mode.
    set GPU_AVAILABLE=false
) else (
    echo NVIDIA GPU detected!
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
    set GPU_AVAILABLE=true
)
echo.

REM Create virtual environment
echo Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created!
) else (
    echo Virtual environment already exists!
)
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install PyTorch
echo Installing PyTorch...
if "%GPU_AVAILABLE%"=="true" (
    echo Installing PyTorch with CUDA support...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
) else (
    echo Installing PyTorch CPU version...
    pip install torch torchvision torchaudio
)
echo.

REM Install other dependencies
echo Installing other dependencies...
pip install transformers accelerate flask flask-cors
echo.

REM Test installation
echo Testing GPU setup...
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.cuda.is_available()}'); print(f'Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
echo.

REM Download models
echo Pre-downloading models (may take a few minutes)...
python -c "from transformers import AutoTokenizer, AutoModelForSeq2SeqLM; print('Downloading Flan-T5-Base...'); t1 = AutoTokenizer.from_pretrained('google/flan-t5-base'); m1 = AutoModelForSeq2SeqLM.from_pretrained('google/flan-t5-base'); print('Downloading T5-Small...'); t2 = AutoTokenizer.from_pretrained('t5-small'); m2 = AutoModelForSeq2SeqLM.from_pretrained('t5-small'); print('All models downloaded!')"
echo.

echo ============================================================================
echo   Installation Complete!
echo ============================================================================
echo.
echo Next Steps:
echo.
echo 1. Keep this terminal open (virtual environment is active)
echo.
echo 2. Run the backend:
echo    python xsir_backend.py
echo.
echo 3. Open interface.html in your browser
echo.
echo ============================================================================
echo.

if "%GPU_AVAILABLE%"=="true" (
    echo GPU ENABLED - Attacks will be 10-20x faster!
) else (
    echo CPU MODE - Attacks will be slower but functional
)
echo.
pause