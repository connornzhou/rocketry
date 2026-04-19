import re

input_path = "/Users/leonzhou/Proj/rocketry/docs/index.html"
output_path = "/Users/leonzhou/Proj/rocketry/docs/index.html"

with open(input_path, "r", encoding="utf-8") as f:
    html = f.read()

# Remove all occurrences of white-space: pre-wrap (with or without spaces, semicolon optional)
pattern = r"white-space\s*:\s*pre-wrap;?"
html_new = re.sub(pattern, "", html, flags=re.IGNORECASE)

with open(output_path, "w", encoding="utf-8") as f:
    f.write(html_new)

print('All "white-space: pre-wrap" settings removed.')
