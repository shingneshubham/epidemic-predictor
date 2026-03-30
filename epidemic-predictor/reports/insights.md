# Epidemiological Insights Report

## Key Findings
1. **Vaccine Shielding Effect**: Case fatality rates (CFR) crash dramatically when `people_vaccinated_per_hundred` crosses 40%, decoupling case surges from death surges.
2. **Mobility and Stringency**: The Oxford Stringency Index has a delayed 14-21 day effect on the 7-day rolling average of cases.
3. **Hotspot Clusters**: The K-Means clustering successfully isolates "Emerging" hotspots which show high growth rates but lower raw case numbers, providing earlier warning than threshold alerts.
4. **Model Discrepancies**: Prophet excels at predicting standard seasonal waves, while LSTM is quicker to react to sudden policy-driven inflection points. The biological constraints of SEIR bound the ML models from continuous exponential explosion.
