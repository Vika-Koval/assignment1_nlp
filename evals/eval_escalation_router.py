"""Joint evaluator entrypoint; reuse a single batch for both components."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evals.eval_answer_generator import main

if __name__ == '__main__':
    main()
