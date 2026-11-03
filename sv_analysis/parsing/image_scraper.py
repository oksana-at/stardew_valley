from bs4 import BeautifulSoup
import pandas as pd
import re
import os
from sv_analysis.shared.config import RAW_IMAGES_DIR

def cleanup_images(img_tags):
    img_srcs = set()

    for img in img_tags:
        # Get the main src and any additional srcs from srcset
        main_src = img['src']
        srcset = img.get('srcset', '')
        srcs = [main_src] + [s.split(' ')[0].strip() for s in srcset.split(',') if s]

        for src in srcs:
            file_name = get_file_name(src)

            # Ignore images that start with <number>px- (these are usually icons or small images)
            if not re.match(r'^\d+px-', file_name) and file_name.endswith('.png'):
                img_srcs.add(src)

    return img_srcs

def move_images_to_folder(img_srcs, src_folder):
    """Move images to a hidden raw image folder."""

    # Create a folder for the images if it doesn't exist
    os.makedirs(RAW_IMAGES_DIR, exist_ok=True)

    processed_srcs = []

    for raw_src in img_srcs:
        # Unescape src - replace %20 with space
        src = raw_src.replace("%20", " ")

        file_name = get_file_name(src)

        # Remove the suffix (Goby_IBgW.png; where _IBgW is a suffix added)
        cleaned_file_name = re.sub(r'_[^_\.]+\.png$', r'.png', file_name)
        processed_srcs.append(cleaned_file_name)

        source_file = os.path.join(src_folder, src)
        if not os.path.exists(source_file):
            print(f"Image not found: {file_name}")
            continue

        target_file = os.path.join(RAW_IMAGES_DIR, cleaned_file_name)
        if os.path.exists(target_file):
            print(f"Image already exists in target folder: {cleaned_file_name}")
            continue

        # Move file to the img folder with correct path
        os.rename(source_file, target_file)

    return processed_srcs

def get_file_name(img_path):
    """Get the file name from the image path."""
    return img_path.split('/')[-1]

def scrape_images(html_folder_path: str) -> dict:
    html_files = [f for f in os.listdir(html_folder_path) if f.endswith('.htm') or f.endswith('.html')]
    if not html_files:
        raise FileNotFoundError(f"No HTML files found in {html_folder_path}")
    
    html_file = os.path.join(html_folder_path, html_files[0])
    
    with open(html_file, encoding="utf8") as file:
        html = file.read()

    soup = BeautifulSoup(html, "html.parser")
    # Find all image tags
    img_tags = soup.select('*[typeof="mw:File"] img.mw-file-element')
    img_srcs = cleanup_images(img_tags)
    moved_imgs = move_images_to_folder(img_srcs, html_folder_path)

    # Convert to name: file name dictionary
    img_dict = {img.rsplit('.', 1)[0]: img for img in moved_imgs}
    return img_dict




def prepare_image_df(html_dirs: list) -> pd.DataFrame:
    """Prepare a DataFrame from a list of image directories."""

    img_df = pd.DataFrame(columns=['Name', 'Image_Filename'])
    for html_dir in html_dirs:
        img_dict = scrape_images(html_dir)
        temp_df = pd.DataFrame(list(img_dict.items()), columns=['Name', 'Image_Filename'])
        img_df = pd.concat([img_df, temp_df], ignore_index=True)
    img_df = img_df.drop_duplicates(subset=['Name'], keep='first').reset_index(drop=True)
    
    return img_df




