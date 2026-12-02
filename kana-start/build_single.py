"""Bundle Kana Start into one self-contained HTML body (CSS and JS inlined).

Used for publishing as a Claude artifact, which wants page content without
<html>/<head>/<body> tags and blocks scripts and styles from other files.

    python3 build_single.py OUTPUT.html
"""
import pathlib
import re
import sys

here = pathlib.Path(__file__).resolve().parent
index = (here / 'index.html').read_text(encoding='utf-8')
css = (here / 'styles.css').read_text(encoding='utf-8')
data = (here / 'data.js').read_text(encoding='utf-8')
app = (here / 'app.js').read_text(encoding='utf-8')

body = re.search(r'<body>(.*?)<script', index, re.S).group(1).strip()
fonts = re.search(r'<link href="https://fonts\.googleapis\.com[^>]+>', index).group(0)

page = f"""<title>Kana Start</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="Learn to read Japanese from zero: hiragana, katakana, first words and survival phrases.">
{fonts}
<style>
{css}
</style>
{body}
<script>
{data}
</script>
<script>
{app}
</script>
"""
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else here / 'kana-start-single.html'
out.write_text(page, encoding='utf-8')
print(f'wrote {out} ({len(page) // 1024} KB)')
