# Exploratory Data Analysis Report

**Prepared by:** Siddhi

## 1. Dataset Overview
- Rows: 146000
- Columns: 24
- Products: 100
- Marketplaces: 4
- Categories: 5
- Date range: 2025-01-01 to 2025-12-31
- Analysis is descriptive and does not establish causality.
- Dataset is synthetic; results may not generalize to real marketplaces.

### Data quality
- Duplicate rows: 0
- Total missing values: 0

## 2. Marketplace Comparison
 marketplace  average_price  total_revenue  average_demand  average_units_sold
Amazon India    5106.971896   2.112339e+10      112.967836          112.967836
    Flipkart    4835.934139   2.286437e+10      130.093178          130.093178
      Meesho    4462.200087   2.146030e+10      131.388055          131.388055
      Myntra    5353.773427   1.855563e+10       94.687178           94.687178

## 3. Category Analysis
                  category  average_price  total_revenue  average_demand  average_units_sold
    Beauty & Personal Care    5826.492120   2.253265e+10      127.745514          127.745514
               Electronics    4460.327686   1.367950e+10      106.565685          106.565685
                   Fashion    4931.331078   1.701853e+10      123.410274          123.410274
Grocery & Daily Essentials    3992.279546   1.321193e+10      112.870308          112.870308
            Home & Kitchen    5488.169007   1.756109e+10      115.828527          115.828527

## 4. Pre/Post Descriptive Comparison
 post_treatment  average_price  average_demand  average_units_sold  total_revenue
              0    4945.237309      123.719393          123.719393   5.815460e+10
              1    4929.254302      105.077361          105.077361   2.584909e+10

## 5. Treated vs Control
treatment_group  average_price  average_demand  average_units_sold  total_revenue
        control    5364.026863      108.293476          108.293476   6.886340e+10
        treated    3242.491984      153.246404          153.246404   1.514030e+10

## 6. Flipkart Intervention Period
 post_treatment  average_price  average_untreated_price  average_demand  total_revenue
              0    4857.791652              4857.791652      135.487950   1.575854e+10
              1    4794.474255              4858.763390      119.860238   7.105830e+09

## 7. Correlation Analysis
Correlation matrix saved in reports/eda_tables.

## 8. Spillover Analysis
 marketplace  spillover_treatment  average_price  average_demand  average_units_sold  total_revenue
Amazon India                    0    5235.145859      112.012861          112.012861   1.999514e+10
Amazon India                    1    3378.657905      125.844841          125.844841   1.128252e+09
    Flipkart                    0    4835.934139      130.093178          130.093178   2.286437e+10
      Meesho                    0    4574.372121      130.286286          130.286286   2.031627e+10
      Meesho                    1    2949.658127      146.244444          146.244444   1.144027e+09
      Myntra                    0    5488.339098       93.913096           93.913096   1.756851e+10
      Myntra                    1    3539.272825      105.125000          105.125000   9.871212e+08
This is descriptive and does not prove causal spillover effects.

## 9. Promotion Analysis
 promotion  average_demand  average_units_sold  average_revenue
         0      115.396601          115.396601    565941.001032
         1      134.325663          134.325663    660480.843149

### Festival Analysis
 festival  average_demand  average_units_sold  average_revenue
        0      116.898329          116.898329    573490.951266
        1      140.363750          140.363750    687665.237675

## 10. Seasonality Analysis
 month  average_demand  average_revenue  average_seasonal_factor
     1      122.291371    601467.644409                 1.040310
     2      128.895089    633737.934138                 1.104807
     3      134.947984    663346.148350                 1.142468
     4      133.229833    654798.242533                 1.143897
     5      129.077984    634736.829329                 1.106381
     6      121.522667    598032.105539                 1.040343
     7      112.155000    551059.114806                 0.963384
     8      105.790242    519842.350650                 0.895413
     9      100.189583    488762.521517                 0.856743
    10      101.771855    496640.886102                 0.856848
    11      106.170333    518018.759348                 0.895343
    12      112.231613    548269.345923                 0.962152

### Weekday Summary
  weekday  average_demand  average_revenue
   Monday      114.817019    563069.398736
  Tuesday      115.398606    565797.985631
Wednesday      114.261557    560372.798560
 Thursday      114.144231    560241.404459
   Friday      115.338942    565999.782455
 Saturday      123.935048    608052.192760
   Sunday      123.151154    604329.324554

## 11. Inventory Analysis
 marketplace  average_starting_inventory  average_ending_inventory  average_units_sold  average_demand
Amazon India                      340.53                227.562164          112.967836      112.967836
    Flipkart                      340.53                210.436822          130.093178      130.093178
      Meesho                      340.53                209.141945          131.388055      131.388055
      Myntra                      340.53                245.842822           94.687178       94.687178

## Limitations
- The dataset is synthetic, not real marketplace data.
- Pre/post periods may have unequal durations.
- Treated and control groups may differ at baseline.
- All comparisons are descriptive, not causal estimates.
- Correlation does not imply causation.

## Output Files
- Figures: reports/eda_figures/
- Tables: reports/eda_tables/
- This report: reports/EDA_ANALYSIS_REPORT.md
