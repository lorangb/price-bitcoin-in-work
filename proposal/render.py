import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere
import markdown, base64, re
s = open('post.md').read(); s = re.sub(r'^---\n.*?\n---\n', '', s, flags=re.S)
html = markdown.markdown(s, extensions=['tables'])
html = re.sub(r'src="([^"]+\.png)"', lambda m: 'src="data:image/png;base64,' + base64.b64encode(open(m.group(1), 'rb').read()).decode() + '"', html)
css = """body{max-width:780px;margin:2rem auto;padding:0 1.2rem;font:17px/1.65 Georgia,serif;color:#1a1a1a}h1,h2,h3{font-family:system-ui,sans-serif;line-height:1.25}
img{max-width:100%;display:block;margin:1.2rem auto}table{border-collapse:collapse;font:14px/1.4 system-ui,sans-serif}td,th{border:1px solid #ddd;padding:.35rem .55rem}
blockquote{border:1px solid #c9d3cc;border-left:4px solid #0b6e4f;background:#f6f8f6;margin:1.2rem 0;padding:.6rem 1rem;font-size:15px;page-break-inside:avoid}a{color:#0b6e4f}@media print{img{page-break-inside:avoid}h2{page-break-after:avoid}}"""
open('post.html', 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>Price Bitcoin in Work, Not Dollars</title><style>{css}</style></head><body>{html}</body></html>')
