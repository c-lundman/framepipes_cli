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
