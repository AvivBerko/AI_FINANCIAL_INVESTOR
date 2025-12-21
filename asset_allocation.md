You are right. I apologize for not formatting it as a raw Markdown block for you to copy.

Here is the **Allocations Logic** documentation as a single, copy-pasteable Markdown code block.

```markdown
# 📘 Allocations Logic: The "Conflict Resolution" Pipeline

## 1. Executive Summary
This document details the logic within `allocations.py`, the engine responsible for generating synthetic investment portfolios. Unlike simple random selection, this system implements a **"Realistic Pipeline"** that enforces strictly defined financial constraints.

**Key Innovation:** The **Conflict Resolution Algorithm** (Implemented Dec 2025).
* **The Problem:** Previous versions allowed redundant holdings (e.g., holding both `VOO` and `SPY`, which are identical S&P 500 funds).
* **The Solution:** A "Pick One, Ban the Rest" logic that enforces mutual exclusivity among identical assets, ensuring no investor holds overlapping products.



---

## 2. The Logic Pipeline

The allocation process follows a linear path for each of the 5,000 synthetic investors:

### Phase 1: Risk Profiling
We map raw demographics to a probabilistic risk profile using a weighted scoring system.
* **Inputs:** Age, Income, Horizon, Risk Tolerance, Experience.
* **Logic:** Weighted probability distribution.
    * *Example:* A 25-year-old with High Income might be mapped as `[0.70 Aggressive, 0.20 Moderate, 0.10 Conservative]`.
* **Output:** A single label (e.g., `"Aggressive"`) selected stochastically.

### Phase 2: Continuous Allocation
Instead of fixed splits (e.g., exactly 80% Equity), we apply **Gaussian Noise** to create realistic variation.
* **Target:** Aggressive = 80% Equity.
* **Reality:** User A gets 78.4% Equity; User B gets 82.1% Equity.
* **Constraint:** All weights are normalized to sum strictly to 1.0.



### Phase 3: ETF Selection (The "Conflict" Logic)
This is where the system selects specific tickers (e.g., `VOO`, `GLD`) based on Assets Under Management (AUM) weighting ($AUM^{1.5}$) and Star Ratings, while enforcing the new exclusion rules.

---

## 3. The Conflict Resolution System

To prevent financial redundancy, we defined explicit "No-Fly Zones" for asset selection.

### A. Configuration: `CONFLICT_GROUPS`
We defined lists of mutually exclusive ETFs. If *any* ETF from a group is selected, all others in that group are immediately "banned" for that specific investor.

```python
CONFLICT_GROUPS = [
    ['VOO', 'SPY', 'IVV', 'SPLG'],         # S&P 500 Clones (Identical exposure)
    ['QQQ', 'QQQM', 'TQQQ'],               # Nasdaq 100 Clones
    ['VTI', 'ITOT', 'SCHB', 'VTV'],        # Total US Market
    ['BND', 'AGG', 'BNDX', 'BIV'],         # Broad Bond Funds
    ['GLD', 'IAU', 'GLDM', 'SLV'],         # Precious Metals
    ['VEA', 'IEFA', 'EFA', 'IDEV'],        # Developed Markets
    ['VWO', 'IEMG', 'EEM'],                # Emerging Markets
    ['VNQ', 'IYR', 'XLRE']                 # US Real Estate
]

```

### B. The "Nuke" Mechanism

Inside the `assign_portfolio_numeric_aum` function, the selection loop operates as follows:

1. **Copy the Pool:** Create a temporary copy of the available ETFs (`candidate_df`) for the current user to ensure bans don't affect other users.
2. **Select Winner:** Pick one ETF based on weighted probability (e.g., `VOO`).
3. **Self-Ban:** Remove `VOO` from the pool so it isn't picked twice.
4. **Group-Ban:** Check if `VOO` belongs to a `CONFLICT_GROUP`.
* *If Yes:* Identify siblings (`SPY`, `IVV`, `SPLG`).
* *Action:* **Delete** these siblings from `candidate_df` instantly.


5. **Iterate:** The next selection loop *cannot* see the banned ETFs.

---

## 4. Visualizing the Decision Flow

**Scenario:** An investor needs **2 Equity ETFs**.

| Step | State | Available Pool | Action |
| --- | --- | --- | --- |
| **Start** | `[]` | `[VOO, SPY, QQQ, IWM, VTI]` | Algorithm rolls dice based on AUM... |
| **Pick 1** | `[VOO]` | `[SPY, QQQ, IWM, VTI]` | **TRIGGER:** `VOO` is in Conflict Group 1. |
| **Ban** | `[VOO]` | `[QQQ, IWM, VTI]` | `SPY` is removed from the pool. |
| **Pick 2** | `[VOO, QQQ]` | `[IWM, VTI]` | Algorithm picks `QQQ`. |
| **End** | `[VOO, QQQ]` | — | Portfolio Finalized. |

**Result:** The investor holds S&P 500 (`VOO`) and Nasdaq (`QQQ`).
**Prevention:** The investor was *prevented* from holding S&P 500 (`VOO`) and S&P 500 (`SPY`).

---

## 5. Impact on Machine Learning Results

This logic directly influenced the final model leaderboard:

1. **Increased Difficulty:**
* **Before:** The model could easily predict `VOO` and `SPY` together because they often appeared together randomly.
* **After:** The model must guess *which specific* S&P 500 fund the user holds (`VOO` OR `SPY`). This introduced probabilistic noise, raising the **Hamming Loss** slightly (from ~0.07 to ~0.09).


2. **Validated "Simplicity Wins":**
* Despite this added complexity, **Logistic Regression** (Linear Model) remained the champion.
* **Neural Networks** failed significantly because they tried to find a pattern in the "coin flip" between `VOO` and `SPY`, where none exists (it's random chance driven by the allocation logic).



---

## 6. Code Reference (`allocations.py`)

```python
# The Critical Logic Block
for group in CONFLICT_GROUPS:
    if picked_symbol in group:
        # Identify siblings to ban (e.g. if VOO picked, ban SPY, IVV)
        siblings_to_ban = [s for s in group if s != picked_symbol]
        # Remove them from the candidate pool
        candidate_df = candidate_df[~candidate_df['symbol'].isin(siblings_to_ban)]

```

```

```