# Run the hook tests
test:
    python3 -m unittest discover -s tests

# Rewrite the with/without skill eval cases from the current skills
evals-gen:
    python3 scripts/gen_evals.py plugins/xp-team/evals plugins/xp-team/skills

# Run the skill evals (costs API credits); results go to eval-results/
evals: evals-gen
    mkdir -p eval-results
    cd plugins/xp-team && claude plugin eval . --trust-plugin --ablation none -j 4 --judge-model opus --no-publish --threshold 0 --json ../../eval-results/latest.json
