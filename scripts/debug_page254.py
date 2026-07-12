from reader import read_page

page = 253  # Page 254 (0-based index)

text = read_page(page)

for i, line in enumerate(text.splitlines()):
    print(f"{i:03}: {line}")