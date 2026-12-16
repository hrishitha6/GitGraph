
import json
from pathlib import Path


def load_merge_cases():
    file_path = Path("datasets/merge_cases.json")

    with open(file_path, "r") as file:
        cases = json.load(file)

    return cases


if __name__ == "__main__":
    cases = load_merge_cases()

    for case in cases:
        print("\nMerge case:", case["name"])
        print("Base:", case["base"])
        print("Ours:", case["ours"])
        print("Theirs:", case["theirs"])
        print("Expected:", case["expected"])
