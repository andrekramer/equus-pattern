"""Compare learned, directed and control policies on identical new duet starts."""
import answer_value as value
import ask_value as ask
from evaluate_disagreement import run
from rank_disagreement import timing


if __name__ == '__main__':
    run(__doc__, ask.evaluate, ask.CSV, (ask.load(), timing(), value.load()), value.SEEDS)
