"""
Device detection and management for PyTorch.
Handles CUDA, MPS (Apple Silicon), and CPU backends.
"""
import torch
from loguru import logger
from typing import Literal


DeviceType = Literal["cuda", "mps", "cpu"]


def get_optimal_device(use_gpu: bool = True) -> tuple[torch.device, DeviceType]:
    """
    Detect and return the optimal PyTorch device.

    Priority:
    1. CUDA (NVIDIA GPUs)
    2. MPS (Apple Silicon M1/M2/M3)
    3. CPU (fallback)

    Args:
        use_gpu: Whether to attempt GPU acceleration

    Returns:
        Tuple of (torch.device, device_type_string)
    """
    if not use_gpu:
        logger.info("GPU disabled by configuration, using CPU")
        return torch.device("cpu"), "cpu"

    # Check for CUDA (NVIDIA)
    if torch.cuda.is_available():
        device = torch.device("cuda")
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        logger.info(f"🚀 CUDA GPU detected: {gpu_name} ({gpu_memory:.1f}GB)")
        return device, "cuda"

    # Check for MPS (Apple Silicon)
    if torch.backends.mps.is_available():
        try:
            device = torch.device("mps")
            # Test MPS functionality
            test_tensor = torch.zeros(1, device=device)
            logger.info("🍎 Apple Silicon MPS GPU detected and functional")
            return device, "mps"
        except Exception as e:
            logger.warning(f"MPS available but not functional: {e}")
            logger.info("Falling back to CPU")

    # Fallback to CPU
    logger.info("⚠️ No GPU acceleration available, using CPU (inference will be slower)")
    return torch.device("cpu"), "cpu"


def get_device_info() -> dict:
    """
    Get detailed information about available compute devices.

    Returns:
        Dictionary with device information
    """
    info = {
        "cuda_available": torch.cuda.is_available(),
        "mps_available": torch.backends.mps.is_available(),
        "cpu_count": torch.get_num_threads(),
    }

    if torch.cuda.is_available():
        info["cuda_device_count"] = torch.cuda.device_count()
        info["cuda_device_name"] = torch.cuda.get_device_name(0)
        info["cuda_memory_gb"] = torch.cuda.get_device_properties(0).total_memory / (1024**3)

    if torch.backends.mps.is_available():
        info["mps_functional"] = _test_mps_functional()

    return info


def _test_mps_functional() -> bool:
    """Test if MPS backend is functional."""
    try:
        device = torch.device("mps")
        test_tensor = torch.zeros(1, device=device)
        return True
    except Exception:
        return False


def optimize_for_device(device_type: DeviceType) -> dict:
    """
    Get optimization settings for specific device type.

    Args:
        device_type: Type of device (cuda, mps, cpu)

    Returns:
        Dictionary with optimization settings
    """
    optimizations = {
        "cuda": {
            "use_half_precision": False,  # XTTS-v2 doesn't support FP16 well
            "batch_size": 1,
            "num_workers": 4,
        },
        "mps": {
            "use_half_precision": False,  # MPS has issues with FP16
            "batch_size": 1,
            "num_workers": 2,
        },
        "cpu": {
            "use_half_precision": False,
            "batch_size": 1,
            "num_workers": 1,
        }
    }

    return optimizations.get(device_type, optimizations["cpu"])
