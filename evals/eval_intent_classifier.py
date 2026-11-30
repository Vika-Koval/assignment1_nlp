"""Evaluate intent_classifier on the fixed v1.1 dev split only."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evals.common import run

if __name__ == '__main__':
    result = run('intent_classifier')
    print({key: result[key] for key in ['component', 'status', 'N', 'N_attempted', 'metrics']})
