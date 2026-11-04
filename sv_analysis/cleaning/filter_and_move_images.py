import pandas as pd
from sv_analysis.shared import sql_utils
import sv_analysis.cleaning.cleaning_utils as cleaning
import os
from sv_analysis.shared.config import RAW_IMAGES_DIR, TARGET_IMAGES_DIR


def run_filter_and_move_images():
    #===================================
    #OBJECTS
    #===================================
    # Get the data from the raw database
    query_img = """
            SELECT *
            FROM raw.images
            """
    img_df = sql_utils.get_sql_to_df(query_img)
    img_df = cleaning.standardize_column_names(img_df)

    query_objects = """
            SELECT
                o.id,
                o."Name"
            FROM raw."objects" o 
            """
    objects_df = sql_utils.get_sql_to_df(query_objects)
    objects_df = cleaning.standardize_column_names(objects_df)

    # Clean names in img_df
    img_df["name"] = img_df["name"].str.replace("_", " ")

    # Replace Large Goat Milk with L. Goat Milk
    img_df["name"] = img_df["name"].replace({"Large Goat Milk": "L. Goat Milk"})

    # Join the images with the objects to filter out images that are not associated with any object
    img_filtered = img_df.merge(objects_df, how='inner', left_on='name', right_on='name')

    # Save the df for later (to generate image urls and add to objects_clean)
    sql_utils.send_df_to_sql(img_filtered, "img_filtered_map_objects")

    # Get the filtered file names (images that will be kept)
    img_file_names = list(img_filtered["image_filename"])

    def move_images_to_target_folder(img_files):
        """Move filtered images from raw_images to images"""
        
        # Create a folder if it doesn't exist
        os.makedirs(TARGET_IMAGES_DIR, exist_ok=True)

        for img in img_files:
            source_file = os.path.join(RAW_IMAGES_DIR, img)
            if not os.path.exists(source_file):
                print(f"Image not found: {img}")
                continue
        
            target_file = os.path.join(TARGET_IMAGES_DIR, img)
            if os.path.exists(target_file):
                print(f"Image already exists in target folder: {img}")
                continue

            # Move file to the img folder with correct path
            os.rename(source_file, target_file)

    #===================================
    #ANIMALS
    #===================================
    query_animals = """
            SELECT id
            FROM raw.farm_animals
            """
    animals_df = sql_utils.get_sql_to_df(query_animals)

    # Join the images with the animals to filter out images that are not associated with any animals
    animal_img_filtered = img_df.merge(animals_df, how='inner', left_on='name', right_on='id')

    # Save the df for later (to generate image urls and add to objects_clean)
    sql_utils.send_df_to_sql(animal_img_filtered, "img_filtered_map_animals")

    # Get the filtered file names (images that will be kept)
    animal_img_file_names = list(animal_img_filtered["image_filename"])

    # Move the images filtered by objects and animals 
    move_images_to_target_folder(img_file_names)
    move_images_to_target_folder(animal_img_file_names)

if __name__ == "__main__":
    run_filter_and_move_images()