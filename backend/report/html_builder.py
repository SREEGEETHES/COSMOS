import os
from backend.engine.models import ChartData
from backend.engine.narrative import RuleEngine

def build_html_report(chart: ChartData, lang: str = "en") -> str:
    engine = RuleEngine()
    narratives = engine.get_narrative(chart, lang)
    
    # We must embed fonts for PDF to render correctly locally.
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    font_path = os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf")
    
    # Simple CSS with font-face for Noto Sans Tamil
    html = f"""
    <!DOCTYPE html>
    <html lang="{lang}">
    <head>
        <meta charset="UTF-8">
        <style>
            @font-face {{
                font-family: 'Noto Sans Tamil';
                src: url('file://{font_path}') format('truetype');
            }}
            body {{
                font-family: 'Noto Sans Tamil', 'Inter', sans-serif;
                margin: 0;
                padding: 0;
            }}
            h1 {{ text-align: center; }}
            .section {{ margin-bottom: 20px; }}
        </style>
    </head>
    <body>
        <h1>Jyotish Cosmos Report</h1>
        <div class="section">
            <h2>Narratives</h2>
    """
    
    for item in narratives:
        html += f"<p>{item['text']}</p>"
        
    html += """
        </div>
    </body>
    </html>
    """
    
    return html
