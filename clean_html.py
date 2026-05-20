import os
import re
from bs4 import BeautifulSoup, Comment
import base64
import uuid

def clean():
    input_file = "Landingsite _ Landingsite (4_21_2026 10_45_11 AM).html"
    
    print("Reading file...")
    with open(input_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    print("Parsing outer HTML...")
    soup = BeautifulSoup(html_content, 'html.parser')
    iframe = soup.find('iframe')
    if not iframe or not iframe.has_attr('srcdoc'):
        print("Could not find iframe with srcdoc")
        return
        
    srcdoc_content = iframe['srcdoc']
    
    print("Parsing inner HTML...")
    inner_soup = BeautifulSoup(srcdoc_content, 'html.parser')
    
    print("Removing comments...")
    # Remove HTML comments
    for comment in inner_soup.find_all(string=lambda text: isinstance(text, Comment)):
        comment.extract()
        
    os.makedirs('assets', exist_ok=True)
    
    print("Processing styles and images...")
    # Process CSS
    style_tags = inner_soup.find_all('style')
    merged_css = ""
    for style in style_tags:
        css = style.string
        if not css:
            continue
            
        def replace_base64_img(match):
            img_ext = match.group(1).replace('+xml', '') # e.g. svg+xml -> svg
            b64_data = match.group(2)
            filename = f"image_{uuid.uuid4().hex[:8]}.{img_ext}"
            filepath = os.path.join('assets', filename)
            try:
                with open(filepath, 'wb') as img_f:
                    img_f.write(base64.b64decode(b64_data))
                return f'url("assets/{filename}")'
            except Exception as e:
                print(f"Failed to decode image: {e}")
                return match.group(0)

        css = re.sub(r'url\(\s*["\']?data:image/([^;]+);base64,([^"\')\s]+)["\']?\s*\)', replace_base64_img, css)
        
        merged_css += css + "\n"
        style.extract()
        
    for img in inner_soup.find_all('img'):
        src = img.get('src', '')
        if src.startswith('data:image/'):
            match = re.match(r'data:image/([^;]+);base64,(.+)', src)
            if match:
                img_ext = match.group(1).replace('+xml', '')
                b64_data = match.group(2)
                filename = f"image_{uuid.uuid4().hex[:8]}.{img_ext}"
                filepath = os.path.join('assets', filename)
                try:
                    with open(filepath, 'wb') as img_f:
                        img_f.write(base64.b64decode(b64_data))
                    img['src'] = f"assets/{filename}"
                except:
                    pass

    print("Saving CSS...")
    with open('styles.css', 'w', encoding='utf-8') as f:
        f.write(merged_css)
        
    new_link = inner_soup.new_tag('link')
    new_link['rel'] = 'stylesheet'
    new_link['href'] = 'styles.css'
    if inner_soup.head:
        inner_soup.head.append(new_link)
    else:
        head = inner_soup.new_tag('head')
        inner_soup.insert(0, head)
        head.append(new_link)
        
    print("Saving HTML...")
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(str(inner_soup))
    print("Done!")

if __name__ == '__main__':
    clean()
