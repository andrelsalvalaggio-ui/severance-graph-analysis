import os
import sys
import csv
from pathlib import Path

try:
    import rdata
except ImportError:
    print("rdata not yet installed. Please wait for pip installation.")
    sys.exit(1)

def export_rda_to_csv(rda_path, output_dir):
    print(f"Reading {rda_path}...")
    parsed = rdata.parser.parse_file(rda_path)
    converted = rdata.conversion.convert(parsed)
    
    for obj_name, data in converted.items():
        csv_filename = Path(output_dir) / f"{obj_name}.csv"
        print(f"Exporting object '{obj_name}' (type: {type(data)}) to {csv_filename}...")
        
        # If pandas DataFrame
        if hasattr(data, "to_csv"):
            data.to_csv(csv_filename, index=False, encoding="utf-8-sig")
            print(f"  -> Saved {len(data)} rows to {csv_filename}")
        elif isinstance(data, dict):
            # Check if dict of columns
            cols = list(data.keys())
            num_rows = len(data[cols[0]]) if cols else 0
            with open(csv_filename, mode="w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(cols)
                for i in range(num_rows):
                    writer.writerow([data[c][i] for c in cols])
            print(f"  -> Saved {num_rows} rows to {csv_filename}")
        else:
            print(f"  -> Unknown format for {obj_name}: {type(data)}")

def main():
    raw_dir = Path("data/raw/mdr")
    processed_dir = Path("data/processed")
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    for rda_file in raw_dir.glob("*.rda"):
        export_rda_to_csv(rda_file, processed_dir)

if __name__ == "__main__":
    main()
