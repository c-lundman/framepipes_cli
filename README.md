# framepipes-cli

Pipe-friendly CLI collection for quick data transformations on CSV streams.

## Install

```bash
pip install framepipes-cli
```

To install from a local checkout:

```bash
pip install -e .[dev]
```

## Example

```bash
cat somedata.csv | fprolling 60min sum -t Time -v ValueColumn
```

Groupby aggregation:

```bash
cat somedata.csv | fpgroupby Category sum -v ValueColumn
```

Resample aggregation:

```bash
cat somedata.csv | fpresample 1D max -t Time -v ValueColumn
```

Filter rows with a query:

```bash
cat somedata.csv | fpquery "ValueColumn > 10"
```

Sort rows:

```bash
cat somedata.csv | fpsort Time
```

Drop columns:

```bash
cat somedata.csv | fpdrop ColA,ColB
```

Round float columns:

```bash
cat somedata.csv | fpround 2
```

Read SQL Server results:

```bash
cat query.sql | fpsqlread --server HOST --database DB --user USER --password PASS
```

Assign new columns:

```bash
cat somedata.csv | fpassign Total="Revenue - Discount" Ratio="Errors / Requests"
```

SQL Server notes:
- Requires `sqlalchemy` and `pyodbc` plus a system ODBC driver (e.g., ODBC Driver 18 for SQL Server).
- You can also pass a full SQLAlchemy URL via `--url`, for example:
  `mssql+pyodbc:///?odbc_connect=DRIVER%3D%7BODBC+Driver+18+for+SQL+Server%7D%3BSERVER%3DHOST%3BDATABASE%3DDB%3BTrusted_Connection%3Dyes`

## Notes

- Input must be CSV with header.
- Output is CSV with the datetime column plus all aggregated numeric columns.
- Missing values in aggregated columns are filled with 0.

## Sample data

See `example/README.md` for a runnable walkthrough using `example/sample.csv`.
