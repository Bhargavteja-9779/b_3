import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.data.download import download_all
if __name__ == "__main__":
    print(download_all(pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"))
