import os
from dotenv import load_dotenv

load_dotenv()

def get_required_env_var(name: str):
    value = os.getenv(name)
    if value is None:
        raise ValueError(f"Environment variable '{name}' is required but not set.")
    return value

SQL_CONNECTION_STRING = get_required_env_var('SQL_CONNECTION_STRING')
STARDEW_VALLEY_UNPACKED_CONTENT_DIR = get_required_env_var('STARDEW_VALLEY_UNPACKED_CONTENT_DIR')
ANIMALS_HTML_DIR = get_required_env_var('ANIMALS_HTML_DIR')
FISH_HTML_DIR = get_required_env_var('FISH_HTML_DIR')
CROPS_HTML_DIR = get_required_env_var('CROPS_HTML_DIR')
ARTISAN_HTML_DIR = get_required_env_var('ARTISAN_HTML_DIR')
TARGET_IMAGES_DIR = get_required_env_var('TARGET_IMAGES_DIR')
RAW_IMAGES_DIR = get_required_env_var('RAW_IMAGES_DIR')