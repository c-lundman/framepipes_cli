# Example

Sample input CSV:

```bash
cat example/sample.csv
```

Basic rolling sum:

```bash
cat example/sample.csv | fprolling 60s sum -t Time -v Value
```

## Additional datasets

Sales metrics with categorical columns:

```bash
cat example/sales.csv | fpgroupby Category sum -v Revenue
```

Sensor readings (roll up all numeric columns):

```bash
cat example/sensors.csv | fprolling 2min mean -t Timestamp
```

API usage metrics (resample by day, max across numeric columns):

```bash
cat example/metrics.csv | fpresample 1D max -t DateTime
```

Filter rows with a query:

```bash
cat example/sales.csv | fpquery "Revenue >= 50 and Category == 'B'"
```

Sort by time descending:

```bash
cat example/sensors.csv | fpsort Timestamp --desc
```

Drop columns:

```bash
cat example/metrics.csv | fpdrop Errors,LatencyMs
```

Round float columns:

```bash
cat example/sales.csv | fpround 1
```

Read SQL Server results:

```bash
cat query.sql | fpsqlread --server HOST --database DB
```

Assign new columns:

```bash
cat example/sales.csv | fpassign Total="Revenue - Discount"
```
