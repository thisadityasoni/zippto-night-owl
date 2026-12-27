from pathlib import Path

import markdown
from weasyprint import HTML


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "report"


def export(markdown_name: str, pdf_name: str, memo: bool = False) -> None:
    source = REPORT_DIR / markdown_name
    body = markdown.markdown(
        source.read_text(encoding="utf-8"),
        extensions=["tables", "fenced_code"],
    )
    page_css = (
        "@page { size: A4; margin: 14mm; }"
        if memo
        else "@page { size: A4; margin: 16mm; }"
    )
    document = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
{page_css}
body {{ font-family: Arial, sans-serif; color: #17202a; font-size: 11pt; line-height: 1.35; }}
h1 {{ color: #17365d; font-size: 24pt; margin-bottom: 8mm; }}
h2 {{ color: #17365d; font-size: 15pt; margin-top: 7mm; border-bottom: 1px solid #d5d8dc; }}
table {{ width: 100%; border-collapse: collapse; font-size: 9pt; }}
th {{ background: #17365d; color: white; }}
th, td {{ border: 1px solid #aab7b8; padding: 5px; vertical-align: top; }}
tr:nth-child(even) {{ background: #f4f6f7; }}
blockquote {{ border-left: 4px solid #17365d; padding-left: 10px; }}
</style>
</head>
<body>{body}</body>
</html>
"""
    html_path = REPORT_DIR / pdf_name.replace(".pdf", ".html")
    html_path.write_text(document, encoding="utf-8")
    HTML(string=document, base_url=str(REPORT_DIR)).write_pdf(
        REPORT_DIR / pdf_name
    )


if __name__ == "__main__":
    export("Zippto_Night_Owl_Report.md", "Zippto_Night_Owl_Report.pdf")
    export("CFO_Memo.md", "CFO_Memo.pdf", memo=True)
