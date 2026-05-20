with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Remove misplaced scripts from inside the nav
html = html.replace(
    '                                <script src="assets/lucide.min.js"></script>\n'
    '                                <script>lucide.createIcons();</script>\n\n',
    ''
)

# Append at the very end
if 'lucide.createIcons' not in html:
    html += '\n<script src="assets/lucide.min.js"></script>\n<script>lucide.createIcons();</script>\n'

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

import subprocess
r = subprocess.run(['grep', '-n', 'lucide.min\|createIcons', 'index.html'], capture_output=True, text=True)
print(r.stdout)
print("Total lines:", html.count('\n'))
