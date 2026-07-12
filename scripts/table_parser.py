import re


def parse_table(header_line, rank_line, percentile_line):
    """
    Parse one cutoff table into structured records.
    """

    # Remove the word Stage
    header_line = header_line.replace("Stage", "").strip()

    categories = header_line.split()

    # Remove the stage letter (I / II / VII ...)
    rank_line = rank_line.strip()

    rank_parts = rank_line.split()

    stage = rank_parts[0]

    ranks = rank_parts[1:]

    # Extract all percentile values
    percentiles = re.findall(r"\((.*?)\)", percentile_line)

    records = []

    count = min(len(categories), len(ranks), len(percentiles))

    for i in range(count):

        records.append({

            "stage": stage,

            "category": categories[i],

            "rank": ranks[i],

            "percentile": percentiles[i]

        })

    return records