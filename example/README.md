# Example

Sample input CSV:

```bash
cat example/sample.csv
```

Basic rolling sum:

```bash
cat example/sample.csv | dprolling 60s sum -t Time -v Value
```

## Additional datasets

Sales metrics with categorical columns:

```bash
cat example/sales.csv | dpgroupby Category sum -v Revenue
```

Sensor readings (roll up all numeric columns):

```bash
cat example/sensors.csv | dprolling 2min mean -t Timestamp
```

API usage metrics (resample by day, max across numeric columns):

```bash
cat example/metrics.csv | dpresample 1D max -t DateTime
```

Filter rows with a query:

```bash
cat example/sales.csv | dpquery "Revenue >= 50 and Category == 'B'"
```

Sort by time descending:

```bash
cat example/sensors.csv | dpsort Timestamp --desc
```

Drop columns:

```bash
cat example/metrics.csv | dpdrop Errors,LatencyMs
```

Round float columns:

```bash
cat example/sales.csv | dpround 1
```

Read SQL Server results:

```bash
cat query.sql | dpsqlread --server HOST --database DB
```

Assign new columns:

```bash
cat example/sales.csv | dpassign Total="Revenue - Discount"
```
