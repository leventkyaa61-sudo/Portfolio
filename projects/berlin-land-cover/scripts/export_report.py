from pathlib import Path
import markdown

source = Path("reports/research_report.md")
content = source.read_text(encoding="utf-8")

body = markdown.markdown(
    content,
    extensions=["tables", "extra"]
)

html = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Berlin Land Cover Research Report</title>
<style>
@page {
    size: A4;
    margin: 18mm;
}
body {
    font-family: Georgia, serif;
    max-width: 850px;
    margin: 40px auto;
    color: #243447;
    font-size: 12pt;
    line-height: 1.6;
}
h1 {
    font-size: 25pt;
    color: #17354a;
}
h2 {
    font-size: 18pt;
    border-bottom: 1px solid #cccccc;
    padding-bottom: 8px;
}
h3 {
    font-size: 14pt;
}
img {
    display: block;
    max-width: 100%;
    max-height: 210mm;
    object-fit: contain;
    margin: 20px auto;
    break-inside: avoid;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 20px 0;
    break-inside: avoid;
}
th, td {
    border: 1px solid #cccccc;
    padding: 8px;
}
th {
    background: #e6edf3;
}
h1, h2, h3 {
    break-after: avoid;
}
.cover {
    text-align: center;
    padding-top: 100px;
    break-after: page;
}
@media print {
    body {
        margin: 0;
    }
}
</style>
</head>
<body>

<div class="cover">
<h1>BERLIN LAND COVER CLASSIFICATION</h1>
<h2>Remote Sensing & Machine Learning</h2>

<p>Sentinel-2 | Random Forest | SVM</p>

<img src="../maps/berlin_final_comparison.png">

<h3>Academic Research Portfolio</h3>

<p>Geomatics Engineering<br>
Earth Observation & Geospatial Data Science</p>
</div>

""" + body + """
</body>
</html>
"""

Path("reports/research_report.html").write_text(
    html, encoding="utf-8"
)

print("Academic report created successfully.")
