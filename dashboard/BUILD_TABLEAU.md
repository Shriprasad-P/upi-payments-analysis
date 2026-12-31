# Build the Tableau Public dashboard (about 60 minutes)

Tableau Public is free and runs on macOS and Windows. A published dashboard gets a public link.

1. **Connect (5 min).** Text file > `outputs/03_state_scorecard.csv`. Then Data > New Data Source > `outputs/01_growth_trend.csv` and `outputs/04_usage_gap.csv`.
2. **Set the map field (5 min).** Right-click `state` > Geographic Role > State/Province. Set the country to India. Fix any state it cannot match under Map > Edit Locations.
3. **Build four sheets (35 min).**

| Sheet | Source | Set up |
|---|---|---|
| Map | 03 | `state` on the map, `payments_per_user` on Color |
| Scatter | 03 | `merchants_per_1000_users` on Columns, `payments_per_user` on Rows, `state` on Label, `users_mn` on Size. Filter `users_mn` to 10 or more |
| Trend | 01 | `quarter` on Columns, `payments_bn` on Rows, as a line |
| Usage gap | 04 | `state` on Rows, `extra_payments_mn` on Columns, sorted, top 6 |

4. **Assemble (10 min).** One dashboard, 1200 x 800. Title: "Six states hold most of UPI's usage gap on PhonePe". Use the map as a filter for the other sheets.
5. **Check and publish (5 min).** Telangana should show 109.1 payments per user and Uttar Pradesh 40.4. Then File > Save to Tableau Public, and add the link to the README.
