"""Check every claim and source file: python -m mismatch_map.validate"""
import sys

from mismatch_map.data import DataError, load_all


def main():
    try:
        claims, sources = load_all()
    except DataError as error:
        print("Validation failed:\n" + str(error))
        return 1
    print(f"OK: {len(claims)} claims and {len(sources)} sources are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
