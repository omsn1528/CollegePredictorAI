from reader import read_page

text = read_page(0)

lines = text.splitlines()

for i, line in enumerate(lines):
    print(f"{i:03d}: {line}")