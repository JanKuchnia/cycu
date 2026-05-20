import re

with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# ── 1. Already converted? Reset if so ──────────────────────────────────────
already_lucide = html.count('data-lucide')
print(f"data-lucide occurrences before swap: {already_lucide}")

# ── 2. Add Lucide CDN + init script before </body> ─────────────────────────
lucide_block = (
    '<script src="https://cdn.jsdelivr.net/npm/lucide@latest/dist/umd/lucide.min.js"></script>\n'
    '<script>lucide.createIcons();</script>\n'
    '</body>'
)
if 'lucide.createIcons' not in html:
    html = html.replace('</body>', lucide_block, 1)
    print("Added Lucide CDN script")

# ── 3. Update CSP to allow cdn.jsdelivr.net for scripts ────────────────────
old_csp = "script-src 'unsafe-inline' data:;"
new_csp = "script-src 'self' 'unsafe-inline' data: https://cdn.jsdelivr.net;"
if old_csp in html:
    html = html.replace(old_csp, new_csp, 1)
    print("Updated CSP")

# ── 4. Icon mapping ─────────────────────────────────────────────────────────
fa_to_lucide = {
    'fa-arrow-right':     'arrow-right',
    'fa-atom':            'atom',
    'fa-cart-plus':       'shopping-cart',
    'fa-certificate':     'badge-check',
    'fa-chevron-down':    'chevron-down',
    'fa-clock':           'clock',
    'fa-dumbbell':        'dumbbell',
    'fa-envelope':        'mail',
    'fa-facebook-f':      'facebook',
    'fa-fire':            'flame',
    'fa-flask':           'flask-conical',
    'fa-headset':         'headphones',
    'fa-instagram':       'instagram',
    'fa-location-dot':    'map-pin',
    'fa-map-location-dot':'map',
    'fa-percent':         'percent',
    'fa-phone':           'phone',
    'fa-pills':           'pill',
    'fa-shield-check':    'shield-check',
    'fa-truck':           'truck',
    'fa-truck-fast':      'truck',
    'fa-user-tie':        'user',
    'fa-weight-scale':    'scale',
    'fa-youtube':         'youtube',
}

SKIP = {'fa-solid', 'fa-brands', 'fa-regular', 'fa-light', 'fa-thin', 'fa-duotone'}

def replace_icon_tag(m):
    full_class = m.group(1)
    attrs_after = m.group(2)   # e.g.  aria-hidden=true

    lucide_name = None
    extra_classes = []

    for cls in full_class.split():
        if cls in SKIP:
            continue
        elif cls in fa_to_lucide:
            lucide_name = fa_to_lucide[cls]
        else:
            extra_classes.append(cls)

    if lucide_name is None:
        return m.group(0)   # leave unchanged

    extra = ' '.join(extra_classes)
    cls_attr = f' class="{extra}"' if extra else ''
    return f'<i data-lucide="{lucide_name}"{cls_attr}{attrs_after}>'

# Match  <i class="fa-... [extra]" ...>
html = re.sub(
    r'<i\s+class="((?:(?:fa|fab|fas|far|fal)-[a-z0-9-]+\s*)+[^"]*)"([^>]*)>',
    replace_icon_tag,
    html
)

# ── 5. Save ─────────────────────────────────────────────────────────────────
with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

lucide_count = html.count('data-lucide')
fa_remaining = len(re.findall(r'class="[^"]*fa-solid[^"]*"', html))
print(f"data-lucide icons placed : {lucide_count}")
print(f"Old fa-solid remaining   : {fa_remaining}")
print("Done!")
