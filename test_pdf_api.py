import requests
import json

data = {
    "query_data": {
        "name": "Test",
        "gender": "male",
        "year": 1990,
        "month": 1,
        "day": 1,
        "hour": 12,
        "minute": 0,
        "lat": 13.0827,
        "lon": 80.2707,
        "timezone": "Asia/Kolkata"
    },
    "lang": "en"
}
res = requests.post("http://127.0.0.1:8000/api/report/pdf", json=data)
if res.status_code == 200:
    with open("test_report.pdf", "wb") as f:
        f.write(res.content)
    print("PDF saved as test_report.pdf")
else:
    print("Failed:", res.status_code, res.text)
