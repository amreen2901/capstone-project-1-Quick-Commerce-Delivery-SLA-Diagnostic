##C1
'''Regional SLA Compliance Dashboard Specification (dashboard_spec.md)

Data Source: orders_clean.csv (or SQLite view v_delivered_orders)
Global Scope: Filtered to status = 'delivered' (n = 19,772 orders; 2–29 Nov 2026)
Target Reference Line: 90.0% SLA Compliance (delivery_minutes <= 10.0)

C1. Five Worksheets


Worksheet	Question Answered	Chart Type	Columns Shelf	Rows Shelf	Marks (Colour)	Filters	Values Displayed (All Cities)
1. Overall SLA KPI	How does overall 10-minute delivery compliance compare against the 90% target?	KPI Big Number (BAN) with Bullet / Target Variance	None (Text / Detail view)	None	Conditional Colour: Red (#E15759) if < 90.0%, Green (#59A14F) if >= 90.0%	status = 'delivered', City (Global)	84.26% compliance (16,659 on-time / 19,772 delivered); -5.74 pp variance vs. 90.0% target
2. Weekly Compliance Trend	Is delivery compliance improving or deteriorating across the four-week period?	Line Chart with 90.0% Constant Reference Line	Week (Week 1 to Week 4, discrete)	AGG(SLA Compliance %) (continuous, axis 70%–100%)	Blue line (#4E79A7) with circle markers; grey dashed reference line at 90.0%	status = 'delivered', City (Global)	W1: 86.51% (4,936)
W2: 85.52% (4,960)
W3: 83.73% (4,935)
W4: 81.26% (4,941)
3. Compliance by Day-Part	Which time-of-day windows drive SLA misses?	Vertical Bar Chart with 90.0% Reference Line	Day-Part (ordered chronologically: Morning to Night)	AGG(SLA Compliance %)	Conditional Colour: Green (>= 90.0%), Red (< 90.0%)	status = 'delivered', City (Global)	Morning (07–10): 92.19% (3,509)
Midday (11–14): 92.62% (3,253)
Afternoon (15–18): 92.83% (3,739)
Evening (19–21): 70.26% (7,387)
Night (22–23): 92.89% (1,884)
4. Compliance by Cluster	Which dark-store clusters miss the 90% SLA target and contribute the most excess late orders?	Horizontal Bar Chart (sorted descending by Excess Late Orders)	AGG(SLA Compliance %)	Cluster (filtered by Top-N parameter on Excess Late Orders)	Conditional Colour: Green (>= 90.0%), Red (< 90.0%)	status = 'delivered', City (Global), Cluster Top-N set filter	Whitefield: 74.46% (+242.9 excess)
Lower Parel: 83.43% (+21.0)
Andheri West: 83.62% (+15.7)
Powai: 83.66% (+14.7)
Bandra: 83.72% (+13.4)
Koramangala: 88.31% (-100.4)
Indiranagar: 88.50% (-101.7)
HSR Layout: 88.53% (-105.7)
5. Compliance by Category	Which product categories fall furthest below the 90% SLA target?	Horizontal Bar Chart (sorted ascending by SLA Compliance %)	AGG(SLA Compliance %)	Category	Conditional Colour: Green (>= 90.0%), Red (< 90.0%)	status = 'delivered', City (Global)'''
#C2 and C3
'''C2. Interactivity & Annotations


1. Global City Filter

• Field: city (All, Bengaluru, Mumbai)
• Control Type: Single-Value Dropdown (default: All)
• Scope: Applied to All Using This Data Source (updates all 5 worksheets simultaneously).

2. Top-N Cluster Parameter

• Parameter Name: Top N Bottleneck Clusters
• Data Type: Integer
• Current Value: 5 (shows Whitefield, Lower Parel, Andheri West, Powai, and Bandra when City = All)
• Allowable Values: Range — Minimum: 3, Maximum: 8, Step Size: 1
• Application: Applied to the Cluster Top-N filter on Worksheet 4 (Compliance by Cluster), ranking clusters by SUM(Excess Late Orders) descending (late_orders - delivered_orders * overall_late_rate).

3. Three Chart Annotations

• Mark Annotation (Worksheet 3 — Compliance by Day-Part):
	• Target Mark: Evening (19-21) bar (70.26% compliance, 2,197 late orders out of 7,387 delivered).
	• Exact Text: "Primary Bottleneck: Evening (19–21) drops to 70.26% compliance (+1,034.0 excess late orders), driving 70.6% of all network delays."
• Point Annotation (Worksheet 2 — Weekly Compliance Trend):
	• Target Point: Week 4 data point (81.26% compliance, 4,015 on-time out of 4,941 delivered).
	• Exact Text: "Week 4 Low: Compliance falls to 81.26% (-5.25 pp drop from Week 1's 86.51%) as peak-hour prep congestion compounds."
• Area Annotation (Worksheet 4 — Compliance by Cluster):
	• Target Area: Highlight box spanning the 70.0% to 90.0% shortfall zone alongside the Whitefield bar (74.46% compliance).
	• Exact Text: "Cluster Outlier: Whitefield (74.46%, +242.9 excess late orders) trails Bengaluru's other three clusters (88.31%–88.53%) by ~14 (Hypothesis: longer delivery distances in Whitefield).""

C3. Layout & Refresh Cadence


Canvas Dimensions & Placement Order (1200 × 768 pixels)

Components are arranged in a top-down, left-to-right executive reading flow (summary KPI and controls at the top, temporal trend and primary time bottleneck in the middle row, geographic and category breakdowns in the bottom row):
1. Header Banner (x: 0, y: 0, w: 1200, h: 60): Dashboard title ("Blinkit Regional SLA Compliance: Mumbai & Bengaluru (Nov 2–29, 2026)") and subtitle defining the <= 10.0 min promise — Reason: Establishes scope and metric definition immediately upon opening.
2. Global Control Strip (x: 0, y: 60, w: 1200, h: 50): Houses the City dropdown filter and Top N Bottleneck Clusters slider — Reason: Places interactive controls directly above the data views they govern.
3. Worksheet 1 — Overall SLA KPI Card (x: 0, y: 110, w: 360, h: 280): Top-left focal point displaying 84.26% vs. the 90.0% target — Reason: Anchors the reader with the headline network status before showing breakdowns.
4. Worksheet 2 — Weekly Compliance Trend (x: 360, y: 110, w: 420, h: 280): Top-center line chart (86.51% to 81.26%) — Reason: Immediately answers whether the SLA shortfall is a static issue or an accelerating trend.
5. Worksheet 3 — Compliance by Day-Part (x: 780, y: 110, w: 420, h: 280): Top-right bar chart highlighting the 70.26% Evening trough — Reason: Pairs the weekly deterioration with its primary intra-day driver on the upper tier.
6. Worksheet 4 — Compliance by Cluster (x: 0, y: 390, w: 600, h: 378): Bottom-left horizontal bar chart controlled by the Top-N parameter — Reason: Gives regional and city heads ample horizontal width to compare store clusters and read the Whitefield annotation.
7. Worksheet 5 — Compliance by Category (x: 600, y: 390, w: 600, h: 378): Bottom-right horizontal bar chart (80.07% to 86.06%) — Reason: Completes the diagnostic view by isolating category-level friction (such as Mumbai Fruits & Vegetables) alongside cluster performance.'''