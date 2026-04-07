from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.training import save_training_artifacts

if __name__ == '__main__':
    metrics = save_training_artifacts()
    print(metrics)
