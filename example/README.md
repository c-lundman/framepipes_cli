# Example

Sample input CSV:

```bash
cat example/sample.csv
```

Basic rolling sum:

```bash
cat example/sample.csv | dprolling 60s sum -t Time -v Value
```
