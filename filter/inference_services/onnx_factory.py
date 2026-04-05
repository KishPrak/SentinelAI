"""
PyTorch model factory for inference.

Replaces the ONNX factory to load the unquantized .pt weights directly.
"""

import os
import sys
from pathlib import Path

import torch
from dotenv import load_dotenv
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

# Ensure internal imports work regardless of execution context
sys.path.append(str(Path(__file__).parent.parent))

load_dotenv()

import config

# Import your PyTorch architecture
# Adjust this import path if your class is named differently in dual_head_classifier.py
from filter.models.dual_head_classifier import DualHeadClassifier


def load_model_and_tokenizer(repo_id: str = None, use_gpu: bool = False):
    """
    Download and load PyTorch model and tokenizer from HF Space for inference.
    
    Args:
        repo_id: HuggingFace model repo ID (uses HF_MODEL env var if None)
        use_gpu: Whether to use GPU for inference
    
    Returns:
        Tuple of (PyTorch Model, tokenizer dict)
    """
    print("[INIT] Starting load_model_and_tokenizer (PyTorch)...")
    
    if repo_id is None:
        repo_id = os.environ.get("HF_MODEL", "OguzhanKOG/sentinelai-bert-filter")
        print(f"[INIT] Using HF_MODEL from env: {repo_id}")
    else:
        print(f"[INIT] Using provided repo_id: {repo_id}")
    
    print(f"[DOWNLOAD] Downloading PyTorch model from {repo_id}...")
    local_dir = config.MODELS_DIR / "pt_cache"
    local_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Download the PyTorch weights
    print(f"[DOWNLOAD] Fetching dual_head_classifier.pt...")
    model_path = hf_hub_download(
        repo_id=repo_id,
        filename="dual_head_classifier.pt",
        repo_type="model",
        local_dir=str(local_dir),
    )
    print(f"[DOWNLOAD] ✓ PyTorch model downloaded to: {model_path}")
    
    # 2. Download tokenizer files
    print(f"[DOWNLOAD] Fetching tokenizer from {repo_id}...")
    tokenizer_path = hf_hub_download(
        repo_id=repo_id,
        filename="tokenizer/tokenizer.json",
        repo_type="model",
        local_dir=str(local_dir),
    )
    
    print(f"[LOAD] Loading tokenizer from file...")
    tokenizer = Tokenizer.from_file(tokenizer_path)
    print(f"[LOAD] ✓ Tokenizer loaded successfully")
    
    # 3. Initialize PyTorch Model
    print(f"[LOAD] Initializing PyTorch model architecture...")
    device = torch.device("cuda" if use_gpu and torch.cuda.is_available() else "cpu")
    print(f"[LOAD] Using device: {device}")
    
    # Initialize the architecture (you may need to pass your config values here
    # depending on how your DualHeadClassifier.__init__ is set up)
    model = DualHeadClassifier() 
    
    print(f"[LOAD] Loading weights into model...")
    # Load the state dictionary safely to the correct device
    state_dict = torch.load(model_path, map_location=device)
    model.load_state_dict(state_dict)
    
    # CRITICAL: Set to evaluation mode so dropout layers behave correctly
    model.eval()
    model.to(device)
    
    print(f"[LOAD] ✓ PyTorch Model created successfully")
    print(f"[LOAD] ✓ Model and tokenizer ready for inference")
    
    return model, tokenizer