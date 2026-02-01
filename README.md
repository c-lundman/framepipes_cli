# datapipes-cli

Pipe-friendly CLI collection for quick data transformations on CSV streams.

## Example

```bash
cat somedata.csv | dprolling 60min sum -t Time -v ValueColumn
```

Groupby aggregation:

```bash
cat somedata.csv | dpgroupby Category sum -v ValueColumn
```

Resample aggregation:

```bash
cat somedata.csv | dpresample 1D max -t Time -v ValueColumn
```

Filter rows with a query:

```bash
cat somedata.csv | dpquery "ValueColumn > 10"
```

Sort rows:

```bash
cat somedata.csv | dpsort Time
```

Drop columns:

```bash
cat somedata.csv | dpdrop ColA,ColB
```

Round float columns:

```bash
cat somedata.csv | dpround 2
```

Read SQL Server results:

```bash
cat query.sql | dpsqlread --server HOST --database DB --user USER --password PASS
```

## Notes

- Input must be CSV with header.
- Output is CSV with the datetime column plus all aggregated numeric columns.
- Missing values in aggregated columns are filled with 0.

## Sample data

See `example/README.md` for a runnable walkthrough using `example/sample.csv`.
