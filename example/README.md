# Example

Sample input CSV:

```bash
cat example/sample.csv
```

Basic rolling sum:

```bash
cat example/sample.csv | cl-rollsum -t Time -v Value -f 60s
```

With resampling before rolling:

```bash
cat example/sample.csv | cl-rollsum -t Time -v Value -f 60s -r 30s
```
