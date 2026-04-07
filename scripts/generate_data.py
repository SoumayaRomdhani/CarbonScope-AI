from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.data_generation import save_synthetic_dataset

if __name__ == '__main__':
    paths = save_synthetic_dataset(n_rows=8000)
    for name, path in paths.items():
        print(f'{name}: {path}')
