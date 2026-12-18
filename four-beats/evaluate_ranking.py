"""Run the four matched tests for the learned question rankings."""
import rank_disagreement as rank
from evaluate_disagreement import run


if __name__ == '__main__':
    run(__doc__, rank.evaluate, rank.CSV, (rank.load(), rank.timing()), rank.SEEDS)
