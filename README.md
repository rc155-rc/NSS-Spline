# Nelson-Siegel and Nelson-Siegel-Svensson Yield Curve Modeling

## 1. Introduction 
In this project, I implement and calibrate the Nelson-Siegel (NS) and Nelson-Siegel-Svensson (NSS) mathematical splines to historical market prices of US Treasury bonds. The purpose is to extract a continuous zero-coupon yield curve and a continuous discount curve from discrete coupon-bearing bonds. By tracking the exact parameter calibrations for the yield curve across a historical time series, I analyze the term structure of interest rates and better understand market expectations, daily risk patterns, and parameter distributions.

## 2. What are NSS Splines
Zero-coupon yield curve modeling seeks to interpolate and extrapolate interest rates across various maturities continuously. The **Nelson-Siegel (NS)** model is a parsimonious three-component parametric model that defines the yield to maturity as a function of the time to maturity with four mathematical parameters. It captures the **level**, **slope**, and **curvature** components of the curve.

The **Nelson-Siegel-Svensson (NSS)** model is an extension of the NS model that adds two additional parameters (representing a second hump or variation in curvature) to allow for more flexibility. This 6-parameter model provides better fit when dealing with complex, non-monotonic curve characteristics common in real-world bond data. 
Their parametric form is given by:

**Nelson-Siegel:**
$$ y(t) = \beta_0 + \beta_1 \left( \frac{1 - e^{-t/\tau}}{t/\tau} \right) + \beta_2 \left( \frac{1 - e^{-t/\tau}}{t/\tau} - e^{-t/\tau} \right) $$

**Nelson-Siegel-Svensson:**
$$ y(t) = \beta_0 + \beta_1 \left(\frac{1 - e^{-t/\tau_1}}{t/\tau_1}\right) + \beta_2 \left(\frac{1 - e^{-t/\tau_1}}{t/\tau_1} - e^{-t/\tau_1}\right) + \beta_3 \left(\frac{1 - e^{-t/\tau_2}}{t/\tau_2} - e^{-t/\tau_2}\right) $$

Where:
- $\beta_0$: Long-term yield level.
- $\beta_1$: Short-term yield slope.
- $\beta_2$: Medium-term curvature (first hump).
- $\beta_3$: Additional curvature term (second hump, NSS only).
- $\tau_1, \tau_2$: Decay parameters determining the exact maturities where the humps are maximized.

## 3. Why are NSS Splines needed
Market bond prices are quoted continuously, but standard analytical pricing and risk management frameworks (like calculating PV distributions, duration, or matching cash flows) require a continuous series of discount rates (Zero-Coupon Yields). 
1. **Bond Pricing:** To price new off-the-run or illiquid instruments.
2. **Monetary Policy Analysis:** Central banks monitor yield curve shapes (especially slope and curvature) to track recession probabilities and inflation expectations.
3. **Risk Management:** Trading desks rely on these parameterized models to define hedge ratios (e.g., standard DV01 across key rate durations parameterized by $\beta$ shifts).

## 4. Advantages/Disadvantages of NSS Splines

**Advantages:**
- **Parsimonious:** They require calibrating only 4 (NS) or 6 (NSS) parameters vs a large number of piece-wise spline pivots.
- **Economic intuition:** The parameters ($\beta_0, \beta_1, \beta_2$) map directly to market behaviors (level, slope, curvature).
- **Smoothness:** Produces infinitely differentiable yield and forward rate curves, avoiding jagged artificial forward-rate steps caused by localized bootstrapping.
- **Good Extrapolation:** Because they approach a constant ($\beta_0$) at infinite maturity, they handle ultra-long maturities reasonably smoothly.

**Disadvantages:**
- **High Non-linearity:** Especially when freeing the $\tau$ terms, the optimization problem is highly non-convex, often leading to local minima.
- **Parameter Instability/Collinearity:** In the highly parameterized NSS model (especially the flexible $\tau$ model), $\beta_2$ and $\beta_3$ can trade off against each other excessively from day to day, creating noisy parameter paths, even if the fitted curve itself is stable.
- **Lack of Localized Fitting:** Cannot capture sharp localized idiosyncratic pricing anomalies on the curve (e.g., due to severe repo squeeze on a specific issue).

## 5. Data I Collected
The dataset comprises historical data on US Treasury Bonds, which I extracted using a Bloomberg Terminal:
- **Bond Information Data:** Static parameters for the pool of treasuries (CUSIP, Issue Date, Dated Date, Maturity Date, Coupon Rate). 
- **Time Series Price History:** Daily historical clean prices matrix matched to bond CUSIPs.
- This represents discrete bonds across a timeline. My models iterate sequentially day-by-day to snapshot the implied yield curve.

## 6. Methodology
I implemented custom python classes representing both the Yield splines and the core US Treasury Bonds:
- `NelsonSiegelSvenssonSpline.py`: Defines analytical expressions for the NS and NSS models.
- `CalibrateNelsonSiegelBondSpline.py`: Maps market prices against model expected prices. 
The objective function minimizes the Sum of Squared Errors (**SSE**) of differences between market prices and theoretically priced bonds. Differences are scaled down proportionally to the bond's DV01:
$$ Error = \sum \left[ \frac{(PV_{Model} - PV_{Market})}{DV01} \right]^2 $$
I applied optimization algorithms (L-BFGS-B from Scipy) and ran three models daily:
1. **Nelson-Siegel (NS)**
2. **Nelson-Siegel-Svensson (Fixed)**: Optimizing $\beta$'s while strictly anchoring the decay factors $\tau_1=4.0$ and $\tau_2=10.75$ to prevent optimization instability.
3. **Nelson-Siegel-Svensson (Flexible)**: Freeing all 6 parameters under bounded constraints.

## 7. Results & Analysis

### Daily Parameter Paths by Model
Tracking the parameters allowed me to visualize the volatility of the curve across different models.
![Daily Parameter Paths 1](images/fig_1.png)
![Daily Parameter Paths 2](images/fig_2.png)
![Daily Parameter Paths 3](images/fig_3.png)

### Quality of Fit (SSE) & Optimizer Performance
I plotted the sum of squared errors alongside the convergence iterations across the tested timeframe. 
![Daily SSE and Optimization Iterations](images/fig_4.png)
![Average SSE and Iterations comparison](images/fig_21.png)

### Parameter Distributions and Correlation Structure
Analyzing parameter histograms, boxplots, and cross-correlations allows me to verify standard behavior (for instance negative correlations often seen between levels and curvature).
![Parameter Histogram/Boxplot 1](images/fig_5.png)
![Parameter Histogram/Boxplot 2](images/fig_6.png)
![Parameter Histogram/Boxplot 3](images/fig_7.png)
![Parameter Histogram/Boxplot 4](images/fig_8.png)
![Parameter Correlations 1](images/fig_9.png)
![Parameter Correlations 2](images/fig_10.png)

### Fitted Yield Overlays by Date
To visualize exactly how well the splines follow the actual prices over the data history, I overlay discrete bond yields to my continuous curves for selected dates.
![Fitted Yield Overlay 1](images/fig_11.png)
![Fitted Yield Overlay 2](images/fig_12.png)
![Fitted Yield Overlay 3](images/fig_13.png)
![Fitted Yield Overlay 4](images/fig_14.png)
![Fitted Yield Overlay 5](images/fig_15.png)
![Fitted Yield Overlay 6](images/fig_16.png)
![Fitted Yield Overlay 7](images/fig_17.png)
![Fitted Yield Overlay 8](images/fig_18.png)
![Fitted Yield Overlay 9](images/fig_19.png)

### Heatmaps & Rolling Volatility
![NSS Flex Surface-like Heatmap](images/fig_20.png)
I additionally tracked parameter volatility (20-day rolling standard deviations) to spot unstable regimes.
![Rolling Volatility](images/fig_22.png)
![Rolling Parameter Correlations](images/fig_23.png)

*Interactive Data:* I also generated HTML-embedded dashboards located in `reports/interactive_curve_animation.html` and `reports/interactive_parameter_paths.html` containing animated visual representations of these models.

## 8. Conclusions
- **Fit Quality Summary:** As expected mathematically, the 6-parameter **NSS Flexible model routinely achieves the lowest daily SSE** against raw market prices because it has more degrees of freedom. The 4-parameter NS model has the highest residual error.
- **Parameter Stability Limit:** However, dropping the constraints on $\tau_1$ and $\tau_2$ in the Flexible model severely increases parameter instability. The algorithm often jumps between vastly different local minima from day to day with highly shifting $\beta$'s that map to the same surface interpolation. 
- **The Ideal Compromise:** The **NSS Fixed** model represents an excellent middle ground. By firmly pinning $\tau_1, \tau_2$, the model prevents the optimizer from meandering into spurious local minima. It significantly mitigates the instability issues of the flexible model while vastly outperforming the original NS model in fitting curve irregularities.
- For most standard risk management systems tracking curve-deltas, the relatively static behavior of NSS Fixed makes it far superior to NSS Flexible because daily parameter shifts truly measure macro-economic moves rather than optimizer noise.