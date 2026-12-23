
import csv

file_path = "library_dataset.csv"

with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    print("\nDATASET COLUMNS:")
    print(reader.fieldnames)

    print("\nFIRST 3 RECORDS:")
    for i, row in enumerate(reader):
        print(row)
        if i == 2:
            break
