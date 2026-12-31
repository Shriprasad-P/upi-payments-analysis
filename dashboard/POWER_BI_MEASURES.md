# Power BI version

Power BI Desktop needs Windows. Load the four CSV files in `dashboard/data/`, link `quarter_id` and `state_id` from each dimension table to both fact tables, then add these measures. With 2026 Q3 selected you should see 40.37 billion payments, 55.3 payments per user and 22.3% growth.

```DAX
Payments = SUM ( fact_state_quarter[txn_count] )

Latest Quarter = MAX ( fact_state_quarter[quarter_id] )

-- Users and merchants are running totals, so never add them across quarters
Users =
VAR q = [Latest Quarter]
RETURN CALCULATE ( SUM ( fact_state_quarter[users] ), dim_quarter[quarter_id] = q )

Merchants =
VAR q = [Latest Quarter]
RETURN CALCULATE ( SUM ( fact_state_quarter[merchants] ), dim_quarter[quarter_id] = q )

Payments Latest Quarter =
VAR q = [Latest Quarter]
RETURN CALCULATE ( [Payments], dim_quarter[quarter_id] = q )

-- quarter_id 20263 minus 10 is 20253, the same quarter a year earlier
Payments YoY % =
VAR q = [Latest Quarter]
VAR prev = CALCULATE ( [Payments], REMOVEFILTERS ( dim_quarter ), dim_quarter[quarter_id] = q - 10 )
RETURN DIVIDE ( [Payments Latest Quarter] - prev, prev )

Payments per User = DIVIDE ( [Payments Latest Quarter], [Users] )

Merchants per 1000 Users = 1000 * DIVIDE ( [Merchants], [Users] )

Usage Gap =
VAR nat = CALCULATE ( [Payments per User], REMOVEFILTERS ( dim_state ) )
RETURN MAX ( 0, nat * [Users] - [Payments Latest Quarter] )
```
