"""Hardware detection: CPU / CUDA / Apple-Silicon MPS (never assumes an NVIDIA GPU)."""
import os, platform

def detect_device():
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
            return "mps"
    except Exception:
        pass
    return "cpu"

def hardware_report():
    info = {"device": detect_device(), "cpu_count": os.cpu_count(), "platform": platform.platform(), "python": platform.python_version()}
    try:
        import torch; info["torch"] = torch.__version__
    except Exception:
        info["torch"] = None
    try:
        import psutil; info["ram_gb"] = round(psutil.virtual_memory().total / 2**30, 1)
    except Exception:
        pass
    return info

def limit_threads(n=1):
    """Avoid BLAS/OpenMP oversubscription inside worker processes.
    Environment variables only act before numpy/torch are first imported, so the already-loaded libraries are also limited at run time."""
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[v] = str(n)
    try:
        from threadpoolctl import threadpool_limits
        threadpool_limits(limits=n)
    except Exception:
        pass
    try:
        import torch; torch.set_num_threads(n)
    except Exception:
        pass
