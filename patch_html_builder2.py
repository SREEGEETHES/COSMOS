import os
with open("backend/report/html_builder.py", "r") as f:
    content = f.read()

content = content.replace("<p><i>Disclaimer: This is a reflective/educational tool; not medical, legal, or financial advice; astrology is a belief-based framework.</i></p>",
"<p><i>Disclaimer: This is a reflective and educational tool designed to help you understand traditional Vedic astrology concepts. It is not medical, legal, financial, or psychological advice. Astrology is a belief-based framework, and you should always use your own free will and judgment when making life decisions. The positions and interpretations herein are calculated based on the Lahiri ayanamsa and traditional South Indian charting methods.</i></p>")

with open("backend/report/html_builder.py", "w") as f:
    f.write(content)
