import csv
from pathlib import Path
from tempfile import NamedTemporaryFile

COLUMNS = (
    "jobid state account user partition submit eligible start end timelimit "
    "elapsed allocmem maxrss alloccpus totalcpu allocgpus started "
    "maxdiskwrite nsteps el9 hostnames"
).split()

DATA_DIR = Path(__file__).resolve().parent.parent / "Data"


def main():
    input_dir = DATA_DIR / "Datasets"
    inputs = sorted(path for path in input_dir.glob("*.tsv") if path.is_file())
    if not inputs:
        raise SystemExit(f"No TSV files found in {input_dir}")

    output = DATA_DIR / "combined.tsv"
    temporary_path = None
    total_rows = 0

    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=DATA_DIR, delete=False
        ) as destination:
            temporary_path = Path(destination.name)
            writer = csv.writer(destination, delimiter="\t")
            writer.writerow(COLUMNS)

            for path in inputs:
                with path.open(encoding="utf-8-sig", newline="") as source:
                    reader = csv.reader(source, delimiter="\t", strict=True)
                    try:
                        header = next(reader, None)
                        if header is None or sorted(header) != sorted(COLUMNS):
                            raise ValueError(
                                f"{path.name}: expected the 21 job columns, got {header!r}"
                            )
                        positions = [header.index(column) for column in COLUMNS]

                        row_count = 0
                        for row in reader:
                            if not row:
                                continue
                            if len(row) != len(COLUMNS):
                                raise ValueError(
                                    f"{path.name}, line {reader.line_num}: "
                                    f"expected {len(COLUMNS)} fields, got {len(row)}"
                                )
                            writer.writerow([row[index] for index in positions])
                            row_count += 1
                    except csv.Error as error:
                        raise ValueError(
                            f"{path.name}, line {reader.line_num}: {error}"
                        ) from error

                total_rows += row_count
                print(f"{path.name}: {row_count:,} rows")

        temporary_path.replace(output)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Could not combine datasets: {error}") from None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    print(f"Saved {total_rows:,} rows from {len(inputs)} files to {output}")


if __name__ == "__main__":
    main()
