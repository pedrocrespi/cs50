import csv
import sys


def main():
    # Check for command-line usage
    if len(sys.argv) != 3:
        print("Usage: python dna.py data.csv sequence.txt")
        sys.exit(1)

    # Read database file into a variable
    with open(sys.argv[1], "r") as database_file:
        reader = csv.DictReader(database_file)
        database = [row for row in reader]
        strs = reader.fieldnames[1:]  # ignora a coluna 'name'

    # Read DNA sequence file into a variable
    with open(sys.argv[2], "r") as sequence_file:
        sequence = sequence_file.read().strip()

    # Find longest match of each STR in DNA sequence
    str_counts = {s: longest_match(sequence, s) for s in strs}

    # Check database for matching profiles
    for row in database:
        # Todos os STRs precisam bater
        if all(int(row[s]) == str_counts[s] for s in strs):
            print(row["name"])
            return

    # Se ninguém bateu:
    print("No match")


def longest_match(sequence, subsequence):
    """Returns length of longest run of subsequence in sequence."""
    longest_run = 0
    sub_len = len(subsequence)
    seq_len = len(sequence)

    for i in range(seq_len):
        count = 0
        while True:
            start = i + count * sub_len
            end = start + sub_len
            if sequence[start:end] == subsequence:
                count += 1
            else:
                break
        longest_run = max(longest_run, count)

    return longest_run


if __name__ == "__main__":
    main()

