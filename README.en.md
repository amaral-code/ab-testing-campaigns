# Email A/B Test · NovaTech

[![CI](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/ab-testing-campaigns)](https://github.com/amaral-code/ab-testing-campaigns/releases)

[Português](README.md)

Design and analysis of an email experiment for NovaTech, a fictional B2B SaaS. It covers sample size, the hypothesis test, the confidence interval and the decision in reais. It also measures, over 20,000 runs, the two mistakes that most often ruin A/B tests: **peeking** and **small samples**. This is project 13 of the series. It uses the leads from the [generator](https://github.com/amaral-code/novatech-data-generator) (01) and the LTV from [project 12](https://github.com/amaral-code/customer-cohorts-rfm).

## Explain it in 1 minute

1. **Problem:** marketing wants to change the email that invites leads to a demo. The usual approach doesn't say how many leads a test needs, when to stop, or what a win is worth. That approach is a few hundred leads, a daily look at the dashboard, and stopping at the first "significant" result.
2. **Decision:**
   - sample size fixed up front;
   - a z-test with an interval, deciding on the interval's lower bound;
   - an O'Brien-Fleming boundary for anyone who must look early.

   Alternatives and their costs are in [docs/decisoes.md](docs/decisoes.md).
3. **Engineering:**
   - the real base from the generator;
   - a simulated send with a declared true effect;
   - 20,000 runs to measure the mistakes;
   - statsmodels checked against the textbook formula and scipy.
4. **Proof:** peeking daily turns a 5% false-positive rate into 27.8%; the boundary brings it back to 5.1%. With 300 leads per arm, the "winner" overstates the effect 3.4 times.
5. **What went wrong:**
   - The demo value counted the lead's interest as an effect of the demo, and the raw gap overstated it by 26%.
   - It also used project 12's old LTV.
   - Now the effect is adjusted by regression and checked against the generator's ground truth. A demo is worth R$ 9,200, not R$ 12,906.

## Where it fits

```mermaid
flowchart LR
    G["01 generator<br/>6,347 leads"] --> B["base: demo rate<br/>and demo effect"]
    L["12 cohorts<br/>LTV R$ 109,634"] --> B
    B --> D["design: sample<br/>and plan"]
    D --> S["simulated send<br/>+25% effect"]
    S --> A["analysis: z, interval<br/>and decision in R$"]
    S --> E["20,000 runs<br/>peeking and small samples"]
```

## What ran where

| Piece | Tool | Where | Why |
| --- | --- | --- | --- |
| Base | project 01 generator and project 12 LTV | memory | the series' real population and value |
| Demo effect | logistic regression (statsmodels) | local and CI | removes the lead's interest |
| Design | statsmodels, checked against the textbook formula | local and CI | sample size and minimum detectable effect |
| Analysis | z-test and Newcombe interval | local and CI | decide on the interval |
| Simulations | vectorized numpy, 20,000 tests | local and CI | both mistakes measured |
| Demo ground truth | `experimentos/valor_da_demo.py` | local, about 5 min | raw and adjusted effect vs the generator, 5 seeds |

## Results

- **The base only detects large effects.** The whole base (3,173 per arm) detects lifts of **+22.8%** or more. Detecting +10% would need five times the base.
- **The experiment.** Version B scored 12.38% against 8.60% for A: **+3.78 points, 95% CI 2.27 to 5.29**. Decision: adopt B. That is worth R$ 209k to R$ 486k per 1,000 leads.
- **Peeking** daily: 27.8% false positives, against 5.1% when looking only at the end. With O'Brien-Fleming, the rate is 5.1% and power is 84.8%.
- **Small samples:** with 300 leads per arm, power is 15.7%, and significant results overstate the effect 3.4 times.

**The demo value against the ground truth** (5 seeds):

| Demo effect on conversion, seed 42 | Points | Error vs truth, 5 seeds |
| --- | ---: | ---: |
| raw gap (before) | 29.9 | +21% to +31% |
| logistic regression on recorded signals (now) | 24.7 | −5% to +10% |
| generator truth | 23.7 | — |

## Failures and findings

| What happened | How it showed | What changed |
| --- | --- | --- |
| The demo value counted the lead's interest as an effect of the demo | experiment against the generator's truth; xfail test before the fix | regression-adjusted effect; demo from R$ 12,906 to R$ 9,200 |
| The LTV was project 12's old one (infinite tail, 17% too high) | project 12 review | LTV R$ 109,634 |
| The plan was written after the simulations | v1.0.1 | the plan is a template for the next send, not a pre-registration |

## Limits

- **The send is simulated.** The +25% effect was declared, not observed.
- **The demo value is causal only inside the generator.** With real data, any interest that no recorded signal captures still inflates the value. Treat it as an upper bound.
- **The O'Brien-Fleming boundary was calibrated for 28 days of evenly paced sends.**

## How to use

```bash
pip install -r requirements.txt
python -m experimento relatorio      # charts and docs/resultados.md
pytest -q                            # 13 tests
python experimentos/valor_da_demo.py 42 1 2 3 4
```

Runbook: [docs/runbook.md](docs/runbook.md).

## License

MIT
