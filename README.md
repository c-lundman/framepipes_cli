# cl-rollsum

Pipe-friendly CLI that reads CSV from stdin and outputs a rolling time-window sum.

## Example

```bash
cat somedata.csv | cl-rollsum -t Time -v ValueColumn -f 60min
```

With resampling before rolling:

```bash
cat somedata.csv | cl-rollsum -t Time -v ValueColumn -f 60min -r 1min
```

## Notes

- Input must be CSV with header.
- Output is CSV with two columns: the datetime column and the value column.
- Missing values in the value column are filled with 0.

## Sample data

See `example/README.md` for a runnable walkthrough using `example/sample.csv`.
