"""YAML config loader with inheritance: a mode config (quick/full) overrides config/default.yaml."""
import copy, pathlib, yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]

def _merge(a, b):
    out = copy.deepcopy(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out

def load_config(mode="quick", path=None):
    base = yaml.safe_load(open(ROOT / "config" / "default.yaml"))
    over = yaml.safe_load(open(path or ROOT / "config" / f"{mode}.yaml")) or {}
    cfg = _merge(base, over)
    cfg["mode"] = mode
    cfg["root"] = str(ROOT)
    return cfg
