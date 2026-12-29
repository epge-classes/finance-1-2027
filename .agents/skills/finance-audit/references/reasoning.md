# Mathematical and economic review

Start with the definitions and the exact claim. Derive it independently, including any skipped equalities. Record the smallest missing hypothesis or counterexample. Check notation, timing, units, conditioning and whether assumptions or conclusions change across slides. Verify cited results against the original paper and the edition used.

## Asset pricing

- Distinguish payoffs, prices, gross returns, net returns and zero-cost positions. Check for zero before dividing and account for signs in inequalities. Distinguish conditional and unconditional expectations from sample averages.
- For consumption pricing, derive the Euler equation under the stated preferences and feasible trades. Check interiority and integrability. For nominal payoffs multiply the real kernel by the current price level divided by the future price level. Separate restrictions from utility, equilibrium and no arbitrage.
- For a finite market, write the payoff matrix with assets as rows. Verify that the law of one price means prices annihilate the kernel of the transpose. For no arbitrage check strict positivity of state prices, the sign conventions for today's cash flow and the ability to short. Test binding cases where exactly one state price is zero.
- Check completeness by rank. Under no arbitrage, perturb a positive solution along the null space to test uniqueness. For each unspanned payoff, check whether some pair of kernels disagrees. An unlisted payoff may be replicable.
- Normalize state prices to a full-support probability and retain their sum as the discount factor. Identify it with the price of a sure unit only when that payoff trades or is replicable. A one-period proof does not establish the continuous-time theorem.

## Restrictions on the SDF

- For two unit-cost returns use `X = R − R₀` and `E[mX] = 0`. Check `|E[X]| E[m] ≤ σ(m) σ(X)` before dividing. A rolling investment need not be sure. Distinguish an absolute Sharpe bound on the coefficient of variation from a bound on the standard deviation.
- Require positive excess-return SD and positive kernel mean. Constant kernels imply zero excess means and undefined correlation. For nonconstant kernels check equality by affine dependence. Test the zero-premium case before identifying the maximizing portfolio.
- Check the projection onto the span of a constant and returns. Distinguish signed minimizers from positive pricing kernels. Check the covariance rank and whether the portfolios are nested. Adding restrictions can only raise the frontier or leave it unchanged at a fixed feasible mean. An estimated lower bound does not establish pricing or positivity.
- Compare the sample inverse-covariance calculation with a direct least-squares solution. Examine the divisor, sample size relative to the number of assets and sensitivity to endpoint choices.

## Examples and inference

Solve state-price systems independently and substitute back into every price. For sliders check defaults, endpoints, the points where classifications change and the displayed rounding. Test how the chart labels change when an inequality becomes an equality.

For empirical conclusions distinguish a population restriction, a sample estimate and the uncertainty in that estimate. Check whether a signed confidence interval crosses zero before taking absolute values. Examine serial dependence, overlapping horizons, selection, multiple testing, data revisions and out-of-sample claims. A correlation alone cannot identify a mechanism. Verify that any approximation is accurate at the actual parameter values.
