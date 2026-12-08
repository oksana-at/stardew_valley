# stardew_valley

### About the Project

An end-to-end data analytics portfolio project exploring profitability in Stardew Valley.

Using game data extracted from the game's content files, I built a data pipeline with Python and PostgreSQL to clean, transform, and analyze different sources of in-game data.

The project focuses on three main areas:

- __Crops__: Comparing profitability across crops, seasons, and processing methods (kegs, preserves jars, and dehydrators).

- __Animals__: Simulating animal production and analyzing expected revenue, product quality, and investment payback.

- __Fishing__: Calculating expected fishing revenue across locations, seasons, weather conditions, and time of day, as well as evaluating fish pond profitability.

The analysis combines Python, SQL, PostgreSQL, and Tableau to transform raw game data into meaningful insights and interactive dashboards.

__Tools & Technologies__: Python (Pandas), PostgreSQL, SQL, Tableau, Git.


### Disclaimer & Credits

This is an unofficial, non-commercial fan-made project created for educational and portfolio purposes. It is not affiliated with, endorsed by, or associated with ConcernedApe.

#### Stardew Valley

Stardew Valley is developed by ConcernedApe (Eric Barone). The game's name, characters, artwork, sprites, and other original assets are the intellectual property of ConcernedApe and/or their respective rights holders.

Official website: https://www.stardewvalley.net/

#### Stardew Valley Wiki

Some information and reference data were collected using the community-maintained Stardew Valley Wiki.

Community-contributed wiki content is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported License (CC BY-NC-SA 3.0), except for content identified as belonging to ConcernedApe or other third-party rights holders.

All applicable sources are credited to the Stardew Valley Wiki.

#### Project Ownership

All original code, data processing scripts, SQL queries, analytical models, simulations, and visualizations were created as part of this project.

The use of third-party game data and assets does not imply ownership of or rights to the original Stardew Valley intellectual property.

### Unpacking Stardew Valley
To unpack, download the [utility](https://test) and run it over your installation.
Set the correct path in `.env`, for example:
```
STARDEW_VALLEY_UNPACKED_CONTENT_DIR=D:\Games\Stardew Valley\Content (unpacked)
```

From the repository root, install the project and run the importer as a module:

```powershell
py -m pip install --editable .
```
