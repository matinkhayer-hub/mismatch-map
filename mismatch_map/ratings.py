"""Work out the published ratings: two passes, then dated corrections."""
from mismatch_map.data import QUESTIONS, ROOT, read_yaml


def final_rating(first, second):
    """The lower score wins. If only the labels differ, publish 'mixed'."""
    if first["score"] != second["score"]:
        lower = min(first, second, key=lambda r: r["score"])
        return {"score": lower["score"], "state": lower["state"]}
    state = first["state"] if first["state"] == second["state"] else "mixed"
    return {"score": first["score"], "state": state}


def load_passes():
    return read_yaml(ROOT / "data" / "ratings_pass1.yaml"), read_yaml(ROOT / "data" / "ratings_pass2.yaml")


def load_corrections():
    return read_yaml(ROOT / "data" / "corrections.yaml") or []


def published_ratings():
    """Ratings by claim and question. A correction must start from the score that was published before it."""
    one, two = load_passes()
    result = {c: {q: final_rating(one[c][q], two[c][q]) for q in QUESTIONS} for c in one}
    for item in load_corrections():
        claim, question = item["claim"], item["question"]
        if result[claim][question] != item["from"]:
            raise ValueError(f"correction for {claim}/{question} does not start from the published score")
        result[claim][question] = item["to"]
    return result
