import os
import re
import base64
import uuid
from html.parser import HTMLParser

class IframeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.srcdoc = None

    def handle_starttag(self, tag, attrs):
        if tag == 'iframe':
            for name, value in attrs:
                if name == 'srcdoc':
                    self.srcdoc = value

merged_css = ""

def extract():
    global merged_css
    input_file = "Landingsite _ Landingsite (4_21_2026 10_45_11 AM).html"
    with open(input_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    parser = IframeParser()
    parser.feed(html_content)

    if not parser.srcdoc:
        print("srcdoc not found")
        return

    srcdoc = parser.srcdoc
    
    # Remove HTML comments
    srcdoc = re.sub(r'<!--.*?-->', '', srcdoc, flags=re.DOTALL)
    
    os.makedirs('assets', exist_ok=True)
    
    # Process CSS
    def process_style(match):
        global merged_css
        css = match.group(1)
        
        def replace_base64_asset(m):
            asset_type = m.group(1)
            b64_data = m.group(2)
            
            if 'font' in asset_type:
                ext = asset_type.split('/')[-1] if '/' in asset_type else 'woff2'
                ext = ext.split(';')[0].replace('+xml', '') # Handle edge cases
                if ext == 'x-font-woff': ext = 'woff'
                if ext == 'truetype': ext = 'ttf'
            else:
                ext = asset_type.replace('+xml', '')
                
            filename = f"asset_{uuid.uuid4().hex[:8]}.{ext}"
            filepath = os.path.join('assets', filename)
            try:
                b64_data_clean = b64_data.replace("%0A", "").replace("%0D", "").replace("\\n", "").replace("\n", "")
                
                # Adding padding to avoid Incorrect padding error
                padding_needed = len(b64_data_clean) % 4
                if padding_needed:
                    b64_data_clean += '=' * (4 - padding_needed)

                with open(filepath, 'wb') as asset_f:
                    asset_f.write(base64.b64decode(b64_data_clean))
                return f'url("assets/{filename}")'
            except Exception as e:
                print(f"Failed to decode asset: {e}")
                return m.group(0)

        # Regex for both image and font
        css_clean = re.sub(r'url\(\s*["\']?data:(?:image|font)/([^;]+);base64,([^"\')\s]+)["\']?\s*\)', replace_base64_asset, css)
        css_clean = re.sub(r'url\(\s*["\']?data:application/(?:font|x-font)-([^;]+);base64,([^"\')\s]+)["\']?\s*\)', replace_base64_asset, css_clean)
        merged_css += css_clean + "\n"
        return "" # Remove the style tag

    srcdoc = re.sub(r'<style[^>]*>(.*?)</style>', process_style, srcdoc, flags=re.DOTALL|re.IGNORECASE)
    
    # Process inline img tags
    def process_img(match):
        img_tag = match.group(0)
        src_match = re.search(r'src=["\']?data:image/([^;]+);base64,([^"\'\s>]+)["\']?', img_tag)
        if src_match:
            img_ext = src_match.group(1).replace('+xml', '')
            b64_data = src_match.group(2)
            filename = f"asset_{uuid.uuid4().hex[:8]}.{img_ext}"
            filepath = os.path.join('assets', filename)
            try:
                # Add padding
                padding_needed = len(b64_data) % 4
                if padding_needed:
                    b64_data += '=' * (4 - padding_needed)

                with open(filepath, 'wb') as img_f:
                    img_f.write(base64.b64decode(b64_data))
                img_tag = img_tag.replace(src_match.group(0), f'src="assets/{filename}"')
            except Exception:
                pass
        return img_tag

    srcdoc = re.sub(r'<img[^>]+>', process_img, srcdoc, flags=re.IGNORECASE)
    
    with open('styles.css', 'w', encoding='utf-8') as f:
        f.write(merged_css)
        
    # Insert link to css 
    if '</head>' in srcdoc:
        srcdoc = srcdoc.replace('</head>', '<link rel="stylesheet" href="styles.css">\n</head>', 1)
    elif '<body' in srcdoc:
        srcdoc = re.sub(r'(<body[^>]*>)', r'<link rel="stylesheet" href="styles.css">\n\1', srcdoc, count=1, flags=re.IGNORECASE)
    else:
        srcdoc = '<link rel="stylesheet" href="styles.css">\n' + srcdoc

    # Process redwood/editor wrapper in srcdoc?
    srcdoc = re.sub(r'<script.*?</script>', '', srcdoc, flags=re.DOTALL|re.IGNORECASE)

    # Save HTML
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(srcdoc)
    print("Extraction successful.")

if __name__ == '__main__':
    extract()
