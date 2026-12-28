__Table of Contents__
1. [About the Project](#about-the-project)
2. [Getting Started](#getting-started)
    1. [Prerequisites](#prerequisites)
    2. [Installation](#installation)
    3. [Environment Configuration](#environment-configuration)
    4. [Image Scraping Requirements](#image-scraping-requirements)
3. [Project Structure](#project-structure)
    1. [Running the Pipeline](#running-the-pipeline)
    2. [Preparing Data for Tableau](#preparing-data-for-tableau)
4. [Disclaimer & Credits](#disclaimer--credits)
    1. [Stardew Valley](#stardew-valley)
    2. [Stardew Valley Wiki](#stardew-valley-wiki)
    3. [Project Ownership](#project-ownership)

<br>


# About the Project

An end-to-end data analytics portfolio project exploring profitability in Stardew Valley, a farming simulation game where players manage their own farms. The game features a variety of activities and production systems, each with different mechanics and opportunities to earn in-game currency (gold).

Using game data extracted from the game's content files, I built a data pipeline with Python and PostgreSQL to clean, transform, and analyze different sources of in-game data.

The project focuses on three main areas:

- __Crops__: Comparing profitability across crops, seasons, and processing methods (kegs, preserves jars, and dehydrators).

- __Animals__: Simulating animal production and analyzing expected revenue, product quality, and investment payback.

- __Fishing__: Calculating expected fishing revenue across locations, seasons, weather conditions, and time of day, as well as evaluating fish pond profitability.

The analysis combines Python, SQL, PostgreSQL, and Tableau to transform raw game data into meaningful insights and interactive dashboards. You can interact with the dashboard [here](https://public.tableau.com/app/profile/oksana.atamanchuk/viz/stardew_valley_dashboard/CropDashboard).

__Tools & Technologies__: Python (Pandas), PostgreSQL, SQL, Jupyter Notebook, Tableau, Git.

<br>

# Getting Started

## Prerequisites

The following should be installed:
- Python (version: 3.14.0)
- PostgreSQL (version: 18.0)
- Tableau Desktop (version: 2026.2.3) - required only for dashboards

Also required:
- A copy of Stardew Valley
- The game's content files extracted from their XNB format using an [unpacking tool](https://github.com/Pathoschild/StardewXnbHack?tab=readme-ov-file)
- A PostgreSQL database created for the project with the following schemas: raw, clean, analysis
- Downloaded Wiki Pages and their directories in __.env__ (used in image scraping):
    - [Crops](https://stardewvalleywiki.com/Crops)
    - [Animals](https://stardewvalleywiki.com/Animals)
    - [Fish](https://stardewvalleywiki.com/Fish)
    - [Artisan Goods](https://stardewvalleywiki.com/Artisan_Goods)

The extracted game content  directory is required because the parsing scripts read the game's JSON content files directly.

## Installation

Clone the repository and navigate to its root directory.

Install the project and run the importer as a module:
```powershell
py -m pip install --editable .
```
This makes Python modules available for execution.

## Environment Configuration

The project uses environment variables to store configuration settings.

__example.env__ stores the examples of environment variables. Update the variables with your local configuration and rename the file to .env.

## Image Scraping Requirements

The cleaning pipeline includes an image-scraping step that collects image URLs from locally saves Stardew Valley Wiki pages.

The following pages must be downloaded:
- [Crops](https://stardewvalleywiki.com/Crops)
- [Animals](https://stardewvalleywiki.com/Animals)
- [Fish](https://stardewvalleywiki.com/Fish)
- [Artisan Goods](https://stardewvalleywiki.com/Artisan_Goods)

Save each page using Save Page As -> Web Page, HTML Complete (Firefox) and place the downloaded files in the __.scrape-cache/__ directory, organized into separate subdirectories:
```
.scrape-cache/
├── Animals/
├── Fish/
├── Crops/
└── Artisan/
```

The corresponding environment variables in __.env__ must point to these HTML files.

__Note!__
Although the project already includes the collected and cleaned images, image-scraping step is part of the parsing and cleaning pipelines.  

<br>

# Project Structure

The main project code is organized under __sv_analysis/__.

| Directory | Description |
|:----------|:------------|
| parsing/ | Extracts and imports raw data from the unpacked Stardew Valley game files. |
| cleaning/ | Cleans and transforms the imported data into structured datasets. |
| eda/ | Contains Jupyter Notebooks used for exploratory data analysis, data investigation, and visualizations. |
| analysis/ | Performs profitability calculations, simulations, and other analytical transformations. |
| sql_scripts/ | Contains SQL scripts for creating and transforming database tables and views. Intended for further usage in Tableau. |
| tableau_dashboard/ | Contains the Tableau dashboard file and related resources. |

__analysis_methodology.md__ contains a detailed description of how each part of analysis was done: assumptions, methodology and how metrics were calculated.


## Running the Pipeline

The pipeline should be executed in the following order:
1. Parsing
2. Cleaning
3. Analysis

Each section consist of separate Python scripts for individual tasks and a section __main.py__ file that executes those scripts in the required order.

Alternatively, use the main project entry point to execute each section separately or all sections in the correct order.

Run the commands from the repository root to execute sections separately:
```powershell
py -m sv_analysis.parsing.parsing_main
py -m sv_analysis.cleaning.clean_main
py -m sv_analysis.analysis.analysis_main
```

To run the complete pipeline, use the project-level main module:
```powershell
py -m sv_analysis.main
```

Unlike the other sections, EDA is performed in Jupyter Notebooks rather than standalone Python scripts. These notebooks are intended for interactive exploration and are not part of the automated pipeline.

## Preparing Data for Tableau

Some datasets need to be transformed into a long format before using them in Tableau to make them easier to use for building charts and filters. They are stored in __sql_scripts/__ and create views in PostreSQL.

Execute __animals_long_views__ and __crops_artisan_profit_long__ SQL scripts in PostgreSQL to create views in the database.

<br>

# Disclaimer & Credits

This is an unofficial, non-commercial fan-made project created for educational and portfolio purposes. It is not affiliated with, endorsed by, or associated with ConcernedApe.

## Stardew Valley

Stardew Valley is developed by ConcernedApe (Eric Barone). The game's name, characters, artwork, sprites, and other original assets are the intellectual property of ConcernedApe and/or their respective rights holders.

Official website: https://www.stardewvalley.net/

## Stardew Valley Wiki

Some information and reference data were collected using the community-maintained [Stardew Valley Wiki](https://stardewvalleywiki.com/).

Community-contributed wiki content is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported License (CC BY-NC-SA 3.0), except for content identified as belonging to ConcernedApe or other third-party rights holders.

All applicable sources are credited to the Stardew Valley Wiki.

## Project Ownership

All original code, data processing scripts, SQL queries, analytical models, simulations, and visualizations were created as part of this project.

The use of third-party game data and assets does not imply ownership of or rights to the original Stardew Valley intellectual property.

