import os
from datetime import datetime
from typing import Dict, List
from jinja2 import Environment, FileSystemLoader
from backend.config import settings

try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    HTML = None

JINJA_ENV = Environment(
    loader=FileSystemLoader(os.path.join(os.path.dirname(__file__), "templates")),
    autoescape=True,
)


class ReportGenerator:
    def generate_pdf(self, audit_data: Dict, output_path: str) -> str:
        html_out = self.generate_html_preview(audit_data)
        if WEASYPRINT_AVAILABLE and HTML:
            HTML(string=html_out).write_pdf(output_path)
        else:
            with open(output_path.replace(".pdf", ".html"), "w", encoding="utf-8") as f:
                f.write(html_out)
        return output_path

    def generate_html_preview(self, audit_data: Dict) -> str:
        template = JINJA_ENV.get_template("report.html")
        return template.render(
            audit=audit_data,
            generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        )
