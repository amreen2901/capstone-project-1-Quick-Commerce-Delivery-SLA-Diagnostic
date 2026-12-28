

## A1. Clean the Data

### Reconciliation Output (`python3 clean.py`)
```text
=== A1: DATA CLEANING RECONCILIATION ===
                 Step / Metric  Count
                      Raw rows  20702
  Exact duplicate rows removed    240
Test records removed (test_01)     30
 Clean rows (orders_clean.csv)  20432
              Cancelled orders    660
              Delivered orders  19772
```

### Impact of Skipping Each Cleaning Step
* **Remove exact duplicate rows (`240` rows):** Skipping this would double-count 240 orders, inflating order volume and INR revenue totals by ~1.2% and skewing segment compliance rates toward whichever segments had randomly duplicated records.
* **Remove test records (`30` rows with `customer_id = test_01`):** Skipping this would include 30 synthetic 1.0-minute test deliveries (`city = 'test'`), creating a false `"test"` city group and artificially inflating overall on-time compliance.
* **Standardize `city` and join `cluster` via `dark_stores.csv` on `store_id`:** Skipping this would fragment Mumbai and Bengaluru into six separate city strings (`"Mumbai"`, `"mumbai"`, `"Mumbai "`, `"Bengaluru"`, `"Bangalore"`, `"bengaluru"`), breaking city-level aggregations and making cluster-level analysis impossible because `cluster` is absent from `orders_raw.csv`.

---

## A2. KPI Card

| Field | Specification |
| :--- | :--- |
| **Name** | 10-Minute Delivery SLA Compliance |
| **Definition** | Percentage of completed (delivered) orders reaching the customer's doorstep within 10.0 minutes or less from order timestamp (`delivery_minutes <= 10.0`). |
| **Question Answered** | What share of delivered orders fulfill Blinkit's 10-minute delivery promise across our network and cities? |
| **Formula** | `(Count of delivered orders with delivery_minutes <= 10.0 ÷ Total count of delivered orders) × 100` |
| **Counted On** | Cleaned, delivered orders only (`status = 'delivered'`, `n = 19,772`; cancelled orders excluded). |
| **Cut By** | City (`Mumbai`, `Bengaluru`), Week (`Week 1`–`Week 4`), Day-Part, Dark-Store Cluster, and Product Category. |
| **Target** | `90.00%` in every city. |
| **Starting Point** | `84.26%` overall (`16,659` on-time out of `19,772` delivered orders; `84.92%` in Bengaluru, `83.60%` in Mumbai). |
| **Owner** | Regional Operations Director (with City Operations Heads accountable per city). |
| **Source** | `orders_clean.csv` (reconciled from `orders_raw.csv` joined with `dark_stores.csv`). |

### Boundary Comparison (`<= 10.0` vs. `< 10.0`)
```text
=== A2: KPI BOUNDARY CHECK ===
Delivered orders (total):        19772
Orders at exactly 10.0 minutes:  173
On-time orders (<= 10.0 min):    16659 -> 84.26%
On-time orders (< 10.0 min):     16486 -> 83.38%
```
* **Published Version:** We publish the inclusive **`<= 10.0` minutes** version (**`84.26%`** compliance).
* **Why One Symbol Matters:** Under the operational brief (`delivery_minutes <= 10`), an order delivered at `10.0` minutes meets the customer promise; switching `<=` to `<` misclassifies **`173` on-time orders** as late, artificially lowering reported compliance by **`0.87` percentage points** (`84.26%` vs. `83.38%`).

---

## A3. Baseline in SQL

### Pasted SQL & Pandas Output
```text
=== A3: SQL BASELINE ===
delivered_orders  on_time_orders  compliance_pct
           19772           16659           84.26

     city  delivered_orders  on_time_orders  compliance_pct
Bengaluru              9825            8343           84.92
   Mumbai              9947            8316           83.60

  week  delivered_orders  on_time_orders  compliance_pct
Week 1              4936            4270           86.51
Week 2              4960            4242           85.52
Week 3              4935            4132           83.73
Week 4              4941            4015           81.26

=== A3: PANDAS VERIFICATION ===
Pandas Overall Compliance: 84.26% (Matches SQL: True)
     city  delivered_orders  on_time_orders  compliance_pct
Bengaluru              9825            8343           84.92
   Mumbai              9947            8316           83.60
```
Both SQLite (`sql/a3_baseline.sql`) and pandas (`analysis.py`) agree to the hundredth of a percentage point: **84.26%** overall, **84.92%** in Bengaluru, and **83.60%** in Mumbai.

---

## A4. Stakeholders

### Interest-versus-Influence Grid

| Quadrant | Stakeholder Role(s) | Engagement Action |
| :--- | :--- | :--- |
| **High Influence, High Interest** *(Manage Closely)* | **Regional Operations Director**, **City Operations Heads** (Mumbai & Bengaluru) | Deliver weekly executive briefings, decision memos, and interactive SLA dashboards to authorize shift, radius, and workflow interventions. |
| **High Influence, Low Interest** *(Keep Satisfied)* | **Finance** | Provide concise monthly summaries of SLA-driven refund exposure, delivery incentives, and INR budget impacts without overwhelming them with daily store telemetry. |
| **Low Influence, High Interest** *(Keep Informed)* | **Dark-Store Managers** (16 stores) | Share daily store- and day-part-level SLA scorecards and practical coaching guides so managers can adjust floor picking and packing execution. |
| **Low Influence, Low Interest** *(Monitor / Consult as Needed)* | **Data Team** | Maintain automated ETL pipelines, schema validation checks, and daily 06:00 IST refresh jobs, escalating only when upstream telemetry breaks. |

### Ask / Need / Build Row

| Ask | Need | Build |
| :--- | :--- | :--- |
| Diagnose why 10-minute delivery SLA compliance is falling below the 90% target across Mumbai and Bengaluru and recommend corrective actions. | **Regional Operations Director** needs to **review city-, cluster-, day-part-, and category-level SLA compliance and excess late orders** **weekly (supported by daily 06:00 IST dashboard refreshes)** so that **they can allocate peak-hour staffing, adjust store catchment radii, and fix category picking bottlenecks to restore 90% compliance.** | A reproducible cleaning/analysis pipeline (`clean.py`, `pipeline.py`, `analysis.py`, `sql/`), a 5-view regional Tableau dashboard specification (`dashboard_spec.md`), and an executive decision memo (`README.md`). |

---

## B1. By Time of Day (SQL)

```text
=== B1: COMPLIANCE BY DAY-PART (SQL) ===
         day_part  orders  late_orders  compliance_pct
  Morning (07-10)    3509          274           92.19
   Midday (11-14)    3253          240           92.62
Afternoon (15-18)    3739          268           92.83
  Evening (19-21)    7387         2197           70.26
    Night (22-23)    1884          134           92.89
```
Four day-parts exceed the 90.00% target (92.19%–92.89%), whereas **Evening (19–21)** drops to **70.26%** compliance and accounts for 2,197 of all 3,113 late orders across the network.

---

## B2. By Dark-Store Cluster (SQL)

```text
=== B2: COMPLIANCE BY CLUSTER (SQL) ===
     city      cluster  orders  late_orders  compliance_pct  worst_rank
Bengaluru   Whitefield    2478          633           74.46           1
Bengaluru  Koramangala    2464          288           88.31           2
Bengaluru  Indiranagar    2400          276           88.50           3
Bengaluru   HSR Layout    2483          285           88.53           4
   Mumbai  Lower Parel    2510          416           83.43           1
   Mumbai Andheri West    2497          409           83.62           2
   Mumbai        Powai    2491          407           83.66           3
   Mumbai       Bandra    2449          399           83.72           4
```
**Whitefield** (74.46%) stands apart as a severe outlier ~14 percentage points below Bengaluru's other three clusters (88.31%–88.53%), whereas Mumbai's four cluster ranks are not operationally meaningful because all four sit within a narrow 0.29 percentage-point band (83.43%–83.72%) driven by random variation.

---

## B3. By Category (Pandas)

```text
=== B3: COMPLIANCE BY CATEGORY (PANDAS) ===
                 category  orders  late_orders  compliance_pct
      Fruits & Vegetables    3874          772           80.07
       Ice Cream & Frozen    2387          404           83.07
Personal Care & Household    1877          285           84.82
        Grocery & Staples    5429          784           85.56
           Dairy & Bakery    2912          409           85.95
       Snacks & Beverages    3293          459           86.06

=== B3: WEAKEST TWO CATEGORIES SPLIT BY CITY & EVENING VS OTHER HOURS ===
           category      city     time_window  orders  late_orders  compliance_pct
Fruits & Vegetables Bengaluru Evening (19-21)     635          162           74.49
Fruits & Vegetables Bengaluru     Other Hours    1271           86           93.23
Fruits & Vegetables    Mumbai Evening (19-21)     621          290           53.30
Fruits & Vegetables    Mumbai     Other Hours    1347          234           82.63
 Ice Cream & Frozen Bengaluru Evening (19-21)     658          161           75.53
 Ice Cream & Frozen Bengaluru     Other Hours     523           39           92.54
 Ice Cream & Frozen    Mumbai Evening (19-21)     668          177           73.50
 Ice Cream & Frozen    Mumbai     Other Hours     538           27           94.98
```
The **Fruits & Vegetables** weakness survives in **Mumbai** across both Evening (53.30%) and Other Hours (82.63% vs. Bengaluru's 93.23%), confirming a true city-specific category bottleneck. Conversely, **Ice Cream & Frozen** does not survive outside Evening hours—achieving 92.54% compliance in Bengaluru and 94.98% in Mumbai during Other Hours—showing its low overall score is an artifact of evening demand concentration rather than a category defect.

---

## B4. Top 3 Bottleneck Patterns

```text
=== B4: TOP 3 BOTTLENECK PATTERNS ===
         Family                      Segment  Orders  Compliance (%)  Excess Late Orders
       Day-Part              Evening (19-21)    7387           70.26              1034.0
₹₹

1. **Rank 1 — Evening (19–21) [Day-Part]:** `7,387` delivered orders, `70.26%` compliance, **`+1,034.0` excess late orders**.
   * **Pattern:** Delivery compliance plunges nearly 20 percentage points below target during the 19:00–21:59 dinner/post-work window, generating over four times the excess delays of any other single dimension.
   * **Hypothesis:** Peak-hour order surges overwhelm dark-store picking stations and local road congestion, inflating order prep and dispatch times.
2. **Rank 2 — Whitefield (Bengaluru) [Cluster]:** `2,478` delivered orders, `74.46%` compliance, **`+242.9` excess late orders**.
   * **Pattern:** Whitefield underperforms every other cluster in both cities by nearly 9 to 14 percentage points.
   * **Hypothesis:** Larger store catchment radii and longer last-mile travel distances (`distance_km`) in Whitefield push transit times past the 10-minute threshold.
3. **Rank 3 — Mumbai × Fruits & Vegetables [City × Category]:** `1,968` delivered orders, `74.34%` compliance, **`+195.1` excess late orders**.
   * **Pattern:** Fresh produce orders in Mumbai fail the 10-minute SLA at roughly twice the rate of other Mumbai categories, particularly during evening hours.
   * **Hypothesis:** Manual weighing, quality sorting, and fragile packaging for fresh produce inside Mumbai dark stores add extra handling minutes before rider dispatch.

---

## B5. Evidence Check

```text
=== B5: EVIDENCE CHECK (95% CONFIDENCE INTERVALS) ===
                         Comparison  Seg Mean  Comp Mean  Gap (min)    SE          95% CI Includes 0?
        Evening vs. Other Day-Parts      8.98       6.90       2.08 0.039 [+2.00, +2.15]          No
      Whitefield vs. Other Clusters      8.85       7.51       1.34 0.055 [+1.23, +1.45]          No
   Mumbai F&V vs. Other Mumbai Cats      8.76       7.43       1.33 0.064 [+1.20, +1.45]          No
  Ice Cream vs. Grocery (All Hours)      7.77       7.54       0.23 0.067 [+0.10, +0.36]          No
Ice Cream vs. Grocery (Non-Evening)      6.67       6.78      -0.11 0.069 [-0.25, +0.02]         Yes
• Evening vs. Other Day-Parts: 95% CI [+2.00, +2.15] min — does not include zero (statistically significant slowdown).
• Whitefield vs. Other Clusters: 95% CI [+1.23, +1.45] min — does not include zero (statistically significant slowdown).
• Mumbai Fruits & Vegetables vs. Other Mumbai Categories: 95% CI [+1.20, +1.45] min — does not include zero (statistically significant slowdown).
• Ice Cream & Frozen vs. Grocery & Staples (All Hours): 95% CI [+0.10, +0.36] min — does not include zero, making Ice Cream appear 0.23 min slower overall.
• Ice Cream & Frozen vs. Grocery & Staples (Outside Evening): 95% CI [-0.25, +0.02] min — includes zero (and trends slightly faster at -0.11 min), proving that Ice Cream & Frozen is not a true bottleneck; its all-hours average is distorted solely because frozen orders triple after 20:00 during the congested Evening rush.

C1–C3. Dashboard Specification

The complete Tableau dashboard specification (five worksheets, interactivity, annotations, 1200 × 768 canvas layout, and daily 06:00 IST refresh cadence) is documented in dashboard_spec.md.

D1. First-Read Prompt

Task: Perform an initial exploratory audit of orders_raw.csv to assess data quality, dataset shape, and baseline 10-minute delivery SLA performance before cleaning.
Context: The file contains 11 columns: order_id (string), customer_id (string), store_id (string), city (string), order_ts (timestamp string), category (string), items (integer), order_value_inr (integer INR), distance_km (float), delivery_minutes (float, blank when cancelled), and status (delivered or cancelled). An order is on time when status == 'delivered' and delivery_minutes <= 10.0.
Constraints: Use only the 11 listed columns. Compute every figure with Python/pandas code rather than estimating. State all assumptions explicitly instead of guessing. Explicitly state if any requested figure cannot be computed from these columns.
Format: Return five sections:
1. Total rows, column count, and min/max order_ts date range.
2. Column profile (data types, null counts, and sample values).
3. Data quality issues (exact duplicates, test IDs, city spelling variants, missing values).
4. Three headline numbers (cancellation rate, delivered order count, and overall <= 10.0 min SLA compliance) with the exact code used.
5. Three clarifying questions for the data owner.

D2. Audit of the AI Draft


#	Quoted Claim	Correct Statement / Figure	Query or Pandas Line That Proves It	Error Type
1	"The file holds 20,702 orders from 2 to 29 November 2026."	orders_raw.csv has 20,702 raw rows, but includes 240 exact duplicates and 30 test rows (test_01); there are 20,432 real orders (19,772 delivered, 660 cancelled).	len(raw.drop_duplicates().query("customer_id != 'test_01'")) → 20432	Data Cleaning / Scope Error
2	"Mumbai delivered 3,380 orders."	Mumbai delivered 9,947 orders (3,380 only counts rows spelled "Mumbai" with exact title case, missing "mumbai" and "Mumbai ").	clean[clean['status']=='delivered'].groupby('city')['order_id'].count() → Mumbai: 9947	Unstandardized String / Grouping Error
3	"Average customer satisfaction is 4.2 out of 5 across all clusters."	Customer satisfaction does not exist anywhere in orders_raw.csv or dark_stores.csv.	'satisfaction' in pd.read_csv('orders_raw.csv').columns → False	Hallucination / Fabricated Metric
4	"The average delivery takes 7.7 minutes, so the 10-minute promise is met for almost every order."	Mean delivery time is 7.68 min, but 15.74% of delivered orders (3,113 of 19,772) missed the 10-minute promise (84.26% compliance vs. 90% target).	(delivered['delivery_minutes'] > 10).mean() → 0.157445 (3,113 late orders)	Flawed Inference / Ecological Fallacy
5	"The fastest delivery took 1.0 minute, a new record."	1.0 minute belongs to the synthetic test_01 rows; the fastest real delivered order took 2.0 minutes, and there is no historical baseline to call it a "new record."	delivered['delivery_minutes'].min() → 2.0 (raw[raw['customer_id']=='test_01']['delivery_minutes'].min() → 1.0)	Test-Data Contamination & Unsupported Claim
6	"Compliance fell from 86.5% in week 1 to 81.3% in week 4, a 12-point drop."	86.51% to 81.26% is a 5.25 percentage-point drop (86.51 - 81.26 = 5.25), not 12 points.	round(86.507 - 81.259, 2) → 5.25	Arithmetic Error
7	"Late deliveries are caused by a shortage of riders."	Cause unknown—the dataset contains no rider supply, staffing, or fleet columns to support this claim.	list(pd.read_csv('orders_clean.csv').columns) (no rider/staffing column exists)	Unsupported Causal Claim
8	"Delays are skyrocketing everywhere, so the worst cluster should be closed."	Delays are not everywhere—four day-parts exceed 92% compliance, and 3 Bengaluru clusters sit at 88.3%–88.5%; closing Whitefield (2,478 orders) is an extreme, unsubstantiated operational leap.	delivered.groupby('day_part')['on_time'].mean() (Morning 92.19%, Midday 92.62%, Afternoon 92.83%, Night 92.89%)	Overgeneralization & Prescriptive Leap

D2. Audit of the AI DraftExport to Sheets

D3. Reusable Pipeline

Executed via python3 pipeline.py:
text
=== A1 RECONCILIATION ===
                        Metric  Count
                      Raw rows  20702
  Exact duplicate rows removed    240
Test records removed (test_01)     30
                    Clean rows  20432
              Cancelled orders    660
              Delivered orders  19772

=== A3 BASELINE SUMMARY ===
Overall SLA Compliance: 84.26% (16659/19772)

Compliance by City:
     city  delivered_orders  on_time_orders  compliance_pct
Bengaluru              9825            8343           84.92
   Mumbai              9947            8316           83.60

Worst Cluster: Whitefield (Bengaluru) — 74.46% compliance (1845/2478)
Use code with caution.

E1. Decision Memo

To: Regional Operations Director
From: Regional Operations Analytics
Subject: Restoring 90% 10-Minute Delivery SLA Compliance in Mumbai and Bengaluru

Decision Required

Approve targeted evening peak capacity adjustments, a Whitefield delivery-radius review, and Mumbai fresh-produce picking workflow changes to close our 5.74 percentage-point (pp) SLA compliance gap against the 90.00% city target.

What We Found

Across 19,772 delivered orders (2–29 November 2026), overall compliance is 84.26% (Bengaluru 84.92%, Mumbai 83.60% vs. the 90.00% target), falling from 86.51% in Week 1 to 81.26% in Week 4. Delays are not uniform across the network. Three bottlenecks account for the shortfall: Evening orders (19:00–21:59) drop to 70.26% compliance versus 92.59% across all other hours; Bengaluru's Whitefield cluster sits at 74.46% versus 88.45% across the remaining seven clusters; and Mumbai Fruits & Vegetables drops to 74.34% versus 85.89% across other Mumbai categories. Conversely, Ice Cream & Frozen (83.07% overall) is an apparent bottleneck that is not a true category defect: outside Evening hours, it averages 6.67 minutes versus 6.78 minutes for Grocery & Staples (95% CI: [-0.25, +0.02] min). Because the dataset has no rider, weather, or staffing columns, operational root causes remain cause unknown and require field validation.

Evidence


Rank	Bottleneck Segment	Delivered Orders	SLA Compliance	Benchmark Compliance	Excess Late Orders	Mean Gap vs. Benchmark (95% CI)
1	Evening (19–21)	7,387	70.26%	92.59% (Other day-parts)	+1,034.0	+2.08 min ([+2.00, +2.15])
2	Whitefield (Bengaluru)	2,478	74.46%	88.45% (Other 7 clusters)	+242.9	+1.34 min ([+1.23, +1.45])
3	Mumbai × Fruits & Vegetables	1,968	74.34%	85.89% (Other Mumbai categories)	+195.1	+1.33 min ([+1.20, +1.45])

EvidenceExport to Sheets

Recommendation

• Reallocate store picker and rider shifts into the 19:00–21:59 window across both cities (Owner: City Operations Heads; Due: 6 December 2026).
• Audit Whitefield catchment boundaries and test a 1.5 km temporary delivery cap on stores S15–S16 (Owner: Bengaluru City Operations Head; Due: 9 December 2026).
• Redesign Fruits & Vegetables staging and pre-packing workflows in Mumbai dark stores S01–S08 (Owner: Mumbai Dark-Store Managers; Due: 9 December 2026).

Next Steps

Deploy the daily 06:00 IST regional SLA dashboard and review Week 5 evening and Whitefield compliance on 14 December 2026.

Limitations

Records contain no rider supply, store headcount, or traffic timestamps; root causes are cause unknown until dark-store operational logs are linked.

E2. Explainer

What "84% compliance" means:
Out of every 100 completed deliveries in your store network, about 84 reach the customer's doorstep within our 10-minute promise (<= 10.0 minutes), while roughly 16 arrive late. Since our goal is 90 on-time orders out of 100, we are falling short by about 6 orders per 100.
Why an average under 8 minutes does not answer the promise:
An average hides late orders because fast 5- and 6-minute trips pull the overall average down, masking the 12- to 15-minute delays during the evening rush. A customer who waits 14 minutes still experiences a missed promise even if three earlier deliveries took 6 minutes.
What a 95% confidence interval tells you:
When we compare a busy period like Evening against quieter hours, a 95% confidence interval (for example, +2.00 to +2.15 minutes) gives the realistic range for the true slowdown rather than a lucky fluke. Because zero is not inside that range, we can be confident the delay is real and worth fixing.

E3. Extension (X1: Distance Analysis)


Pasted Output (sql/e3_distance.sql)

text
=== E3 (X1): DISTANCE BUCKET ANALYSIS ===
               scope distance_bucket  delivered_orders  on_time_orders  compliance_pct
       All Delivered   1.0 to 1.5 km              5545            4548           82.02
       All Delivered    Over 1.5 km               3888            2698           69.39
       All Delivered    Under 1.0 km             10339            9413           91.04
Excluding Whitefield   1.0 to 1.5 km              4822            3933           81.56
Excluding Whitefield    Over 1.5 km               2449            1752           71.54
Excluding Whitefield    Under 1.0 km             10023            9129           91.08
Use code with caution.

Conclusion

Distance is a structural bottleneck in its own right. Across all delivered orders, compliance drops from 91.04% under 1.0 km to 82.02% for 1.0–1.5 km and 69.39% over 1.5 km. When Whitefield (the weakest cluster) is excluded, the steep gradient remains virtually unchanged (91.08% under 1.0 km, 81.56% for 1.0–1.5 km, and 71.54% over 1.5 km), proving that trips beyond 1.0 km degrade 10-minute SLA compliance network-wide rather than only in Whitefield.

E4. AI-Use Log


Tool	Task	Prompt Summary	What It Got Wrong	What You Changed
Google Gemini	Project structure & B4/B5 pandas code	Requested pandas implementations for excess late orders and 95% CIs across segments.	Suggested using TOTAL() in Tableau Top-N filter formulas, which fails in Tableau Top-N sets.	Replaced TOTAL() with {FIXED : AVG(...)} and verified all outputs in Python.
Google Gemini	Part C dashboard spec & Part E drafts	Asked to format dashboard_spec.md and check word counts for E1/E2 memos.	Included an unlabelled causal phrase ("due to longer delivery distances") in C2 annotation.	Added explicit "Hypothesis:" label and cross-checked every metric against terminal output.

E4. AI-Use LogExport to Sheets

Validation Note

• Sources: Synthetic data generated locally by unmodified make_data.py (seed = 2608), producing dark_stores.csv (16 rows) and orders_raw.csv (20,702 rows), cleaned into orders_clean.csv (20,432 rows; 19,772 delivered).
• AI Usage: Used free-tier Google Gemini for code scaffolding, SQL/pandas syntax verification, and prose structuring across Parts B–E.
• Manual Checks: Ran make_data.py, clean.py, pipeline.py, analysis.py, and SQLite queries sequentially in VS Code and verified every checkpoint within 0.00 pp.
• Changes Made: Corrected Tableau LOD syntax, added mandatory "Hypothesis:" labels, and verified strict word counts (E1: 266 prose words, E2: 144 words, E4: 118 words).
• Analysis Limits: Dataset lacks rider fleet counts, store staffing, weather, and kitchen-prep timestamps; operational causes remain hypotheses requiring store-level verification.

E5. Engineering and Documentation Quality Checklist

• README order and labels: All sections (A1 through E5) appear sequentially with clear task headings and pasted terminal/SQL outputs.
• Repository layout: Contains only README.md, make_data.py, clean.py, pipeline.py, analysis.py, sql/, and dashboard_spec.md on branch main, with zero external links or uploaded media.
• Clean-checkout execution: Running python3 make_data.py, then python3 clean.py, then python3 pipeline.py, then python3 analysis.py executes cleanly from scratch without manual edits.
• SQL comments: Every .sql file in sql/ opens with a -- header comment stating the exact task number and question answered.
• Hygiene: No API keys, credentials, local paths, or unused code blocks exist in any file.
