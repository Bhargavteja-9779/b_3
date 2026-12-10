"""Deterministic seeding helpers. All randomness in the study is derived from the master seed declared in the config."""
import hashlib, random
import numpy as np

def stable_int(*parts, bits=32):
    """Hash arbitrary parts to a stable integer (independent of PYTHONHASHSEED)."""
    h = hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()
    return int(h, 16) % (2 ** bits)

def derive_seed(master, *parts):
    return stable_int(master, *parts)

def rng_for(master, *parts):
    return np.random.default_rng(derive_seed(master, *parts))

def set_global_seed(seed):
    random.seed(seed); np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
    except Exception:
        pass
