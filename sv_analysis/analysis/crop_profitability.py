from sv_analysis.shared import sql_utils
import pandas as pd
import math

#============================================================================================================================
# NOTE
# The analysis doesn't include exceptions such as:
# - crops that can grow in multiple seasons (Corn, Coffee Bean, Tea Leaves); here, their profit is within one season and is lower
# - crops that grow faster when irrigated (Unmilled Rice, Taro Root); here, their profit is for them being unirrigated, therefore is lower
# - plants that can only be grown indoors (Cactus Fruit); here their profit is within the planting season and is lower
# - plants that produce seeds at harvest (Coffee Bean, Sunflower); they are self-sustaining and have better uses than selling raw harvest

# Seed buy price of some crops can't be estimated correctly since they can either be found by chance, bought for currency other than gold or crafted.
# Such crops include: Taro Root, Pineapple, Coffee Bean*, Ancient Fruit, Carrot, Summer Squash, Broccoli, Powdermelon, Tea Leaves.
# Their seed buy price in this analysis is considered 0. However, it doesn't mean that their acquisition is free, it just cannot be estimated in gold.
# Therefore, their daily profit might seem higher.

# *Coffee Bean can be bought for 2500g in Traveling Cart with a 25% chance to appear in stock in fall and winter.
# *However, this analysis assumes that it was acquired from Dust Sprite drop (1%) in the Mines.

# Ancient Fruit profit is calculated within three seasons while other crops' within one season
#============================================================================================================================

def run_crops_analysis():
    # Get the datasets connected to crops
    query_crops = """
        SELECT *
        FROM clean.crops_clean
        """
    crops = sql_utils.get_sql_to_df(query_crops)

    query_objects = """
        SELECT *
        FROM clean.objects_clean
        """
    objects = sql_utils.get_sql_to_df(query_objects)

    # Merge the datasets
    crops_seeds = (crops.merge(
        objects[["id", "price"]], 
        how="left", 
        on="id"))

    crops = (crops_seeds.merge(
        objects[["id", "name","price", "category_name"]],
        how="left", 
        left_on="harvest_item_id",
        right_on="id"))

    crops = crops.rename(columns={
        "price_x":"seed_sell_price",
        "id_y":"crop_id",
        "id_x":"seed_id", 
        "price_y":"crop_price",
        "name":"crop_name"})

    #==================
    #CROP DAILY PROFIT
    #==================

    # Calculate seed buy price - seed sell price * 2; but there are exceptions
    crops["seed_price"] = crops["seed_sell_price"] * 2

    # Change seed price to 0 for those seeds that cannot be estimated in gold
    zero_seed_price = ["Carrot", "Summer Squash", "Broccoli", "Powdermelon", 
                    "Ancient Fruit", "Pineapple", "Taro Root", "Tea Leaves", "Coffee Bean"]
    crops.loc[crops["crop_name"].isin(zero_seed_price), "seed_price"] = 0

    # Change other prices manually
    manual_seed_prices = {
        "Sweet Gem Berry": 1000,
        "Strawberry": 100,
        "Cactus Fruit": 150,
        "Sunflower": 200}
    crops["seed_price"] = crops["crop_name"].map(manual_seed_prices).fillna(crops["seed_price"])

    # Calculate max harvest of a crop per one tile
    def calculate_max_harvest(days_to_grow, regrow_days, season_length=28):
        """
        Calculate how many crops can be harvested from one tile within one season.

        For example:

            There are 28 days in a season. Melon grows 12 days. Melon max harvest is 2.
        """
        # Crop cannot mature within the season
        if days_to_grow > season_length:
            return 0

        # Non-regrowable crop
        if pd.isna(regrow_days) or regrow_days <= 0:
            return (season_length - 1) // days_to_grow

        # Regrowable crop
        initial_harvest = 1
        remaining_days = (season_length - 1) - days_to_grow

        additional_harvests = remaining_days // regrow_days

        return initial_harvest + additional_harvests

    crops["max_harvest"] = crops.apply(
        lambda row: calculate_max_harvest(
                days_to_grow=row["days_to_grow"],
                regrow_days=row["regrow_days"]),
            axis=1)

    # Ancient Fruit grows in three consecutive seasons and matures in 28 days
    # To calculate its profit per day, I'll need to extend its growing time and max harvest
    # All other crop profit is calculated per one season
    # Ancient Fruit profit is calculated per three seasons
    # I'll change the data for Ancient Fruit manually
    crops.loc[crops["crop_name"].isin(["Ancient Fruit"]), "max_harvest"] = 8

    # Calculate total crops per one tile in a season (some crops produce more than one crop per harvest)
    # Consider the extra harvest chance (geometric series)

    # It's better not to consider extra harvest chance since
    # artisan gold/day doesn't consider it
    # crops["extra_harvest_chance_total"] = (
    #     crops["extra_harvest_chance"].fillna(0)
    #     / (1 - crops["extra_harvest_chance"].fillna(0)))

    # crops["expected_total_harvest"] = (
    #     crops["max_harvest"] *
    #     (crops["num_harvest"] + crops["extra_harvest_chance_total"]))

    crops["total_harvest"] = crops["max_harvest"] * crops["num_harvest"]

    # Calculate total seed price for max harvest of one tile in a season
    def calculate_total_seed_price(max_harvest, seed_price, regrow_days):
        """
        Calculate total gold invested in seeds for a crop in one tile within one season. 
        """
        if pd.isna(regrow_days):
            return max_harvest * seed_price
        else:
            return seed_price

    crops["total_seed_price"] = crops.apply(
        lambda row: calculate_total_seed_price(
                row["max_harvest"],
                row["seed_price"],
                row["regrow_days"]),
            axis=1)

    # Calculate total growing days in a season for a crop
    def calculate_growing_days(days_to_mature, max_harvest, regrow_days):
        """
        Calculate how many days a crop is growing during one season,
        assuming that a crop seed is planted on the day a crop is harvested.
        """
        if pd.isna(regrow_days):
            return days_to_mature + ((max_harvest - 1) * days_to_mature)
        else:
            return days_to_mature + ((max_harvest - 1) * regrow_days)

    crops["growing_days"] = crops.apply(
        lambda row: calculate_growing_days(
                row["days_to_grow"],
                row["max_harvest"],
                row["regrow_days"]),
            axis=1)


    # Calculate raw crop min gold per day
    def calculate_crop_profit(expected_harvest, crop_price, total_seed_price, growing_days):
        """
        Calculate how much gold per day a crop is generating, 
        accounting for seed price, days to grow and the ability to regrow
        """
        return ((expected_harvest * crop_price) - total_seed_price)/growing_days

    crops["crop_gold_day"] = round(
        ((crops["total_harvest"] * crops["crop_price"]) - crops["total_seed_price"])
        / crops["growing_days"], 2)


    crops_raw_profit = crops[["crop_id", "seed_price", "total_seed_price", 
                            "max_harvest", "total_harvest", "growing_days", "crop_gold_day"]].copy()

    #====================
    #ARTISAN DAILY PROFIT
    #====================
    # Assign types of artisan products for crops per artisan machine (e.g. keg produces wine from fruits and juice from vegetables)
    # Keg
    crops["keg_type"] = crops["category_name"].map({
        "Fruit": "Wine",
        "Vegetable": "Juice"})

    exceptions = {
        "Wheat": "Beer",
        "Hops": "Pale Ale",
        "Tea Leaves": "Green Tea",
        "Coffee Bean": "Coffee"}

    crops["keg_type"] = crops["crop_name"].map(exceptions).fillna(crops["keg_type"])

    # Preserves Jar
    crops["jar_type"] = crops["category_name"].map({
        "Fruit":"Jelly", 
        "Vegetable":"Pickles"})

    # Dehydrator
    crops["dehydrator_type"] = crops["category_name"].map({"Fruit":"Dried Fruit"})
    crops["dehydrator_type"] = crops["crop_name"].map({"Grape":"Raisins"}).fillna(crops["dehydrator_type"])


    # Calculate artisan product price
    def calculate_artisan_price(crop_price, produce_type, machine=["keg", "jar", "dehydrator"]):
        """
        Calculate the cost of artisan goods based on the cost of a crop. 
        """
        if machine == "keg":
            if produce_type == "Wine":
                return crop_price * 3
            elif produce_type == "Juice":
                return math.floor(crop_price * 2.25)
            elif produce_type == "Pale Ale":
                return 300
            elif produce_type == "Green Tea":
                return 100
            elif produce_type == "Coffee":
                return 150
            elif produce_type == "Beer":
                return 200
            else:
                return None
        
        elif machine == "jar":
            if pd.notna(produce_type):
                return (2 * crop_price) + 50
            else:
                return None 

        elif machine == "dehydrator":
            if produce_type == "Dried Fruit":
                return (1.5 * crop_price) + 5
            elif produce_type == "Raisins":
                return 120
            else:
                return None


    crops["keg_price"] = crops.apply(
        lambda row: calculate_artisan_price(
            crop_price=row["crop_price"],
            produce_type=row["keg_type"],
            machine="keg"),
        axis=1)

    crops["jar_price"] = crops.apply(
        lambda row: calculate_artisan_price(
            crop_price=row["crop_price"], 
            produce_type=row["jar_type"], 
            machine="jar"),
        axis=1)

    crops["dehydrator_price"] = crops.apply(
        lambda row: calculate_artisan_price(
            crop_price=row["crop_price"], 
            produce_type=row["dehydrator_type"], 
            machine="dehydrator"),
        axis=1)

    #==============================================================================================
    # NOTE
    # Dehydrator takes 5 fruits per one processing. 
    # For the sake of simplicity, dehydrator prices in the analysis are represented for one fruit.
    #==============================================================================================

    # Calculate processing days - from a crop being planted on Day 1 to
    # finishing processing the last crop harvested in a season
    KEG_PROCESSING_DAYS = {
        "Wine": 7,
        "Juice": 4,
        "Beer": 2,
        "Pale Ale": 2,
        "Coffee": 1,
        "Green Tea": 1}

    KEG_BATCH_SIZE = {"Coffee": 5}

    JAR_PROCESSING_DAYS = {
        "Jelly": 3,
        "Pickles": 3}

    def calculate_processing_days(
            days_to_grow, 
            regrow_days, 
            growing_days, 
            num_harvest,  
            max_harvest,
            days_to_process, 
            batch_size = 1):
        """
            Estimate total elapsed days from planting to completion
            of the last artisan product.
        
            Assumptions:
            - One crop tile and one artisan machine.
            - Crop is planted on Day 1.
            - Harvested crops become available on harvest day.
            - Available crops are harvested in the morning.
            - Harvested crops are placed in the machine immediately.
            - Standard machines process items sequentially.
            - Arisan goods are collected in the morning. 
            - If the machine takes a few hours to process, artisan goods
            are still collected in the morning the next day.
            - Unprocessed ingredients can carry over.
            - Extra harvest chance is not considered.
            - Final elapsed days are rounded up.
        """

        if max_harvest <= 0:
            return 0

        process_time_per_harvest = days_to_process * (num_harvest/batch_size)

        if pd.isna(regrow_days):
            grow_days = days_to_grow
        else:
            grow_days = regrow_days

        if process_time_per_harvest <= grow_days:
            return math.ceil(growing_days + process_time_per_harvest)
        else:
            extra_process_days = (((process_time_per_harvest - grow_days) * (max_harvest - 1)) 
                                    + process_time_per_harvest)
            return math.ceil(growing_days + extra_process_days)


    crops["jar_processing_days"] = crops.apply(
        lambda row: calculate_processing_days(
            days_to_grow=row["days_to_grow"],
            regrow_days=row["regrow_days"],
            growing_days=row["growing_days"],
            num_harvest=row["num_harvest"],
            max_harvest=row["max_harvest"],
            days_to_process=JAR_PROCESSING_DAYS.get(row["jar_type"]),
            batch_size = 1) 
        if pd.notna(row["jar_type"]) else None,
        axis=1)

    crops["keg_processing_days"] = crops.apply(
        lambda row: calculate_processing_days(
            days_to_grow=row["days_to_grow"],
            regrow_days=row["regrow_days"],
            growing_days=row["growing_days"],
            num_harvest=row["num_harvest"],
            max_harvest=row["max_harvest"],
            days_to_process=KEG_PROCESSING_DAYS.get(
                row["keg_type"]),
            batch_size=KEG_BATCH_SIZE.get(row["keg_type"], 1)) 
        if pd.notna(row["keg_type"]) else None,
        axis=1)

    # Dehydrator will work under the assumption that it can 
    # process all fruit harvest at once in one day
    crops["dehydrator_processing_days"] = crops.apply(
        lambda row: 
            row["growing_days"] + 1
            if pd.notna(row["dehydrator_type"])
            else None,
            axis=1)

    # Calculate artisan gold/day
    def calculate_artisan_profit(
            artisan_price, 
            total_harvest, 
            total_seed_price, 
            processing_days, 
            artisan_type):
        """
        Calculate artisan gold/day including the period from
        a crop being planted to the machine finishing processing
        the last harvest.

        Assumptions:
                - One crop tile and one artisan machine.
                - Crop is planted on Day 1.
                - Harvested crops become available on harvest day.
                - Available crops are harvested in the morning.
                - Harvested crops are placed in the machine immediately.
                - Standard machines process items sequentially.
                - Arisan goods are collected in the morning. 
                - If the machine takes a few hours to process, artisan goods
                are still collected in the morning the next day.
                - Unprocessed ingredients can carry over.
                - Extra harvest chance is not considered.
                - Final elapsed days are rounded up.
        """
        if artisan_type == "Coffee":
            num_products = math.floor(total_harvest / 5)
        else:
            num_products = total_harvest

        return round(((artisan_price * num_products - total_seed_price)
                / processing_days), 2)

    crops["keg_gold_day"] = crops.apply(
        lambda row: calculate_artisan_profit(
            artisan_price=row["keg_price"], 
            total_harvest=row["total_harvest"],
            total_seed_price=row["total_seed_price"],
            processing_days=row["keg_processing_days"],
            artisan_type=row["keg_type"])
        if pd.notna(row["keg_type"]) else None,
        axis=1)

    crops["jar_gold_day"] = crops.apply(
        lambda row: calculate_artisan_profit(
            artisan_price=row["jar_price"], 
            total_harvest=row["total_harvest"],
            total_seed_price=row["total_seed_price"],
            processing_days=row["jar_processing_days"],
            artisan_type=row["jar_type"])
        if pd.notna(row["jar_type"]) else None,
        axis=1)

    crops["dehydrator_gold_day"] = crops.apply(
        lambda row: calculate_artisan_profit(
            artisan_price=row["dehydrator_price"], 
            total_harvest=row["total_harvest"],
            total_seed_price=row["total_seed_price"],
            processing_days=row["dehydrator_processing_days"],
            artisan_type=row["dehydrator_type"])
        if pd.notna(row["dehydrator_type"]) else None,
        axis=1)

    # Calculate profitability increase:
    # raw crops profit vs artisan goods profit
    def calculate_profitability_increase(
            artisan_gold_day, crop_gold_day):
        return round(((artisan_gold_day - crop_gold_day)/abs(crop_gold_day))*100, 2)

    crops["keg_increase"] = crops.apply(
        lambda row: calculate_profitability_increase(
            artisan_gold_day=row["keg_gold_day"], 
            crop_gold_day=row["crop_gold_day"])
        if pd.notna(row["keg_gold_day"]) else None,
        axis=1)

    crops["jar_increase"] = crops.apply(
        lambda row: calculate_profitability_increase(
            artisan_gold_day=row["jar_gold_day"], 
            crop_gold_day=row["crop_gold_day"])
        if pd.notna(row["jar_gold_day"]) else None,
        axis=1)

    crops["dehydrator_increase"] = crops.apply(
        lambda row: calculate_profitability_increase(
            artisan_gold_day=row["dehydrator_gold_day"], 
            crop_gold_day=row["crop_gold_day"])
        if pd.notna(row["dehydrator_gold_day"]) else None,
        axis=1)

    # Save the artisan info separately
    crops_artisan_profit = crops[["crop_id", "keg_type", "keg_price", "keg_processing_days", "keg_gold_day", "keg_increase",
                                "jar_type", "jar_price", "jar_processing_days", "jar_gold_day", "jar_increase",
                                "dehydrator_type", "dehydrator_price", "dehydrator_processing_days", 
                                "dehydrator_gold_day", "dehydrator_increase"]]


    #========================
    #        QUALITY
    #========================
    def calculate_quality_price(
            crop_price, 
            quality=["silver", "gold", "iridium"]):
        """
        Calculate raw crop selling price within different qualities.

        Silver multiplier = 1.25
        Gold multiplier = 1.5
        Iridium multipler = 2

        Tea Leaves don't have quality.
        """
        if quality == "silver":
            return math.floor(crop_price * 1.25)
        elif quality == "gold":
            return math.floor(crop_price * 1.5)
        elif quality == "iridium":
            return math.floor(crop_price * 2)
        else:
            return None

    # Make sure Tea Leaves don't get quality
    crops["silver_price"] = crops.apply(
        lambda row: calculate_quality_price(
            crop_price=row["crop_price"],
            quality="silver") 
        if pd.notna(row["crop_price"]) and row["crop_name"] != "Tea Leaves" 
        else None,
        axis=1)

    crops["gold_price"] = crops.apply(
        lambda row: calculate_quality_price(
            crop_price=row["crop_price"],
            quality="gold") 
        if pd.notna(row["crop_price"]) and row["crop_name"] != "Tea Leaves" 
        else None,
        axis=1)

    crops["iridium_price"] = crops.apply(
        lambda row: calculate_quality_price(
            crop_price=row["crop_price"],
            quality="iridium") 
        if pd.notna(row["crop_price"]) and row["crop_name"] != "Tea Leaves" 
        else None,
        axis=1)

    # Save qualities
    crops_qualities = crops[["crop_id", "silver_price", "gold_price", "iridium_price"]]

    #======================
    # SEND TO THE DATABASE
    #======================
    sql_utils.send_df_to_sql(crops_raw_profit, "crops_raw_profit", schema="analysis")
    sql_utils.send_df_to_sql(crops_artisan_profit, "crops_artisan_profit", schema="analysis")
    sql_utils.send_df_to_sql(crops_qualities, "crops_qualities", schema="analysis")

if __name__ == "__main__":
    run_crops_analysis()