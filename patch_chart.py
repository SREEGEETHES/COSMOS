import os
with open("backend/report/html_builder.py", "r") as f:
    content = f.read()

content = content.replace("def build_html_report(chart: ChartData, lang: str = \"en\") -> str:", "def build_html_report(chart: ChartData, lang: str = \"en\", bd=None) -> str:")
content = content.replace("{chart.name}", "{bd.name if bd else 'Unknown'}")
content = content.replace("{chart.gender}", "{bd.gender.value if bd else 'Unknown'}")
content = content.replace("{chart.date_str}", "{f'{bd.year}-{bd.month:02d}-{bd.day:02d}' if bd else 'Unknown'}")
content = content.replace("{chart.time_str}", "{f'{bd.hour:02d}:{bd.minute:02d}' if bd else 'Unknown'}")
content = content.replace("{chart.place}", "{getattr(bd, 'place', 'Unknown') if bd else 'Unknown'}")
content = content.replace("{chart.lat}", "{bd.lat if bd else 0}")
content = content.replace("{chart.lon}", "{bd.lon if bd else 0}")
content = content.replace("chart.tz_str", "chart.tz_str") # already in ChartData

with open("backend/report/html_builder.py", "w") as f:
    f.write(content)
