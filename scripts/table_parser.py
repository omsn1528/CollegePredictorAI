import re

def get_words(line):
    words = []
    for m in re.finditer(r'\S+', line):
        words.append({
            "text": m.group(0),
            "start": m.start(),
            "end": m.end(),
            "center": (m.start() + m.end()) / 2
        })
    return words

def parse_table(header_line, rank_line, percentile_line):
    """
    Parse one cutoff table into structured records using column boundaries.
    """
    header_words = get_words(header_line)
    rank_words = get_words(rank_line)
    pct_words = get_words(percentile_line)

    categories = [w for w in header_words if w['text'] != 'Stage']
    
    ranks = [w for w in rank_words if not re.match(r"^(I|II|III|IV|V|VI|VII)$", w['text'])]
    stage = "I"
    if rank_words and re.match(r"^(I|II|III|IV|V|VI|VII)$", rank_words[0]['text']):
        stage = rank_words[0]['text']

    # Calculate column boundaries (midpoints between categories)
    boundaries = [0]
    for i in range(len(categories) - 1):
        mid = (categories[i]["start"] + categories[i+1]["start"]) // 2
        boundaries.append(mid)
    boundaries.append(10000) # Infinity for the last column

    records = []

    for i, r in enumerate(ranks):
        if not categories:
            break
            
        # Find which column bucket the rank's center falls into
        matched_cat = categories[-1]['text'] # Default to last
        for j in range(len(categories)):
            if boundaries[j] <= r['center'] < boundaries[j+1]:
                matched_cat = categories[j]['text']
                break
        
        pct_val = ""
        if i < len(pct_words):
            pct_val = pct_words[i]['text'].replace("(", "").replace(")", "")
            
        records.append({
            "stage": stage,
            "category": matched_cat,
            "rank": r['text'],
            "percentile": pct_val
        })

    return records