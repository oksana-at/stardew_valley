# Stardew Valley Profitability Analysis

__Table of Contents__
1. [Introduction](#1-introduction)
    1. [Purpose of This Document](#11-purpose-of-this-document)
2. [Crop Analysis](#2-crop-analysis)
    1. [Assumptions and Exceptions](#21-assumptions-and-exceptions)
        1. [General Assumptions](#211-general-assumptions)
        2. [Special Growing Conditions and Exceptions](#212-special-growing-conditions-and-exceptions)
        3. [Seed Costs](#213-seed-costs)
    2. [Raw Crop Profitability](#22-raw-crop-profitability)
        1. [Raw Crop Gold/Day Calculation Method](#221-raw-crop-goldday-calculation-method)
    3. [Artisan Profitability](#23-artisan-profitability)
        1. [Artisan Profitability Assumptions](#231-artisan-profitability-assumptions)
        2. [Total Elapsed Days](#232-total-elapsed-days)
        3. [Artisan Gold/Day Calculation Method](#233-artisan-goldday-calculation-method)
        4. [Raw vs Artisan Percentage Change](#234-raw-vs-artisan-goldday-percentage-change)
3. [Animal Analysis](#3-animal-analysis)
    1. [Assumptions and Simulation Methodology](#31-assumptions-and-simulation-methodology)
        1. [General Assumptions](#311-general-assumptions)
        2. [Production Simulation](#312-production-simulation)
    2. [Raw Animal Produce Profitability](#32-raw-animal-produce-profitability)
        1. [Animal Gold/Day Calculation Method](#321-animal-goldday-calculation-method)
        2. [Animal Payback Period Calculation Method](#322-animal-payback-period-calculation-method)
    3. [Artisan Animal Produce](#33-artisan-animal-produce)
        1. [Expected Artisan Price and Exceptions](#331-expected-artisan-price-and-exceptions)
        2. [Raw vs Artisan Percentage Change](#332-raw-vs-artisan-percentage-change)
4. [Fish Analysis](#4-fish-analysis)
    1. [Rod Fishing Profitability](#41-rod-fishing-profitability)
        1. [Assumptions](#411-assumptions)
        2. [Fish Spawn Probabilities Calculation Method](#412-fish-spawn-probabilities-calculation-method)
        3. [Expected Gold/Bite Calculation Method](#413-expected-goldbite-calculation-method)
        4. [Expected Gold/Hour Calculation Method](#414-expected-goldhour-calculation-method)
        5. [Expected Gold/Day Calculation Method](#415-expected-goldday-calculation-method)
    2. [Fish Pond Profitability](#42-fish-pond-profitability)
        1. [Assumptions](#421-assumptions)
        2. [Expected Fish Pond Gold/Day Calculation Method](#422-expected-fish-pond-goldday-calculation-method)
        3. [Fish Pond Population and Payback Simulation](#423-fish-pond-population-and-payback-simulation)
5. [References](#references)
    
<br>

# 1. Introduction

This project explores the profitability of different activities in _Stardew Valley_, with the goal of comparing ways to earn gold throughout the game.

The analysis focuses on three main areas:
- __Crops__: Evaluating crop profitability across different seasons and comparing the profitability of selling crops raw with processing them into artisan goods.
- __Animals__: Estimating animal produce profitability and comparing the profitability of selling animal produce raw with processing it into artisan goods.
- __Fish__: Estimating fishing profitability across different locations, seasons, weather conditions, and time periods; evaluating fish pond profitability.

The project combines data extraction, data cleaning, Python-based simulations and SQL analysis to translate the game's mechanics into measurable profitability metrics. 


## 1.1. Purpose of This Document

This document provides supporting documentation for the analysis and dashboards. It describes methodology, assumptions, limitations and the calculations behind metrics used throughout the project.

In order to make the analysis manageable, certain simplifications and assumptions were necessary. These are documented explicitly to provide transparency and context when interpreting the results.

<br>

# 2. Crop Analysis

## 2.1. Assumptions and Exceptions

### 2.1.1. General Assumptions

The crop analysis evaluates the profitability of growing different crops and processing their harvests into artisan goods.

The analysis uses the following general assumptions:
- All calculations use base-quality crops (normal quality).
- Extra harvest chances are deliberately excluded.
- Fertilizers are excluded.
- Crops are planted on Day 1, watered on the day of planting as well as every subsequent day after.
- For most crops, the analysis considers a 28-day season (see exceptions below).
- Crops are evaluated based on their estimated gold revenue and the time required to generate it (see detailed description in [2.2.1. Raw Crop Gold/Day Calculation Method](#221-raw-crop-goldday-calculation-method)).
- Artisan profitability is calculated using estimated gold revenue and the required time to complete the final batch of artisan goods (see detailed description in [2.3. Artisan Profitability](#23-artisan-profitability)).

<br>

### 2.1.2. Special Growing Conditions and Exceptions

Some crops have growing mechanics that are not fully represented in the calculations. For simplicity and consistency, the assumptions for such crops are:

| Crops | In-game Mechanic | Analysis Assumption |
|:-----:|:-----------------|:--------------------|
| Corn, Coffee Bean, Tea Leaves | Are regrowable and can grow across multiple seasons | Profitability is calculated within one season, resulting in lower estimates |
| Unmilled Rice, Taro Tuber | Grow faster when planted near water (irrigated) | Calculations use the unirrigated growing time, resulting in lower estimates |
| Cactus Fruit | Can only grow indoors, which means across multiple seasons | Profitability is calculated within one season, resulting in lower estimates |
| Coffee Bean, Sunflower | Can produce additional seeds when harvested | Self-sustaining seed production is not included, resulting in lower estimates |

These simplifications mean that the calculated profitability doesn not necessarily represent the maximum potential of each crop.

<br>

### 2.1.3. Seed Costs

Some seeds cannot be assigned a reliable gold purchase price because they may be:
- Obtained randomly through monster drops, digging spots, fishing, etc.
- Purchased using currencies other than gold.
- Obtained through crafting.

For such crops, the seed cost is set to zero in the analysis, resulting in higher profitability estimates.

Such crops include: Carrot, Summer Squash, Broccoli, Powdermelon, Ancient Fruit, Pineapple, Taro Root, Tea Leaves, Coffee Bean.

__Coffee Bean exception__: Although Coffee Bean can occasionally be purchased from the Travelling Cart for 2500g, the analysis assumes it was acquired from Dust Sprite drops.

__A seed price cost of 0g does not mean the seed is free. It means that its acquisition cannot be reliably represented in gold.__

<br>

## 2.2. Raw Crop Profitability

Raw crop profitability measures the gold generated by selling harvested crops without processing them. The main metric is __Gold per Day (Gold/Day)__, which represents the estimated daily profit from growing a crop.

The analysis represent Gold/Day for one individual crop.

Crop Gold/Day is used in the following charts in Tableau Crop Profitability Dashboard:
- _What crop is the most profitable?_
- _Do slower-growing crops generate more profit?_
- _Raw vs Artisan Comparison_ > _Raw_ section
- As a part of calculations in _Which processing method is more profitable for a crop?_ 

<br>

### 2.2.1 Raw Crop Gold/Day Calculation Method 

Gold/Day is calculated using a formula taken from [Stardew Valley Wiki](https://stardewvalleywiki.com/Crops):

> $$
> \text{Min Gold/Day} = \frac{(\text{Max Harvests} \times \text{Sell Price per Harvest}) - \text{Seed Price}}{\text{Growing Days}}
> $$

> $$
> \text{Growing Days} = \text{Days to Maturity} + ((\text{Max Harvests} - 1) \times \text{Days to Regrow})
> $$

Where:
- __Max Harvests__ - The number of harvests within the evaluation period.
- __Sell Price per Harvest__ - Crop selling price * number of crops per harvest.
- __Seed Price__ - Total seed price (one seed price in case of regrowable crops; seed price * max harvests in case of single-harvest crops).
- __Growing Days__ - Total time from planting until the final harvest.
- __Days to Maturity__ - Days for a crop to be available for harvest.
- __Days to Regrow__ - Days in which a regrowable crop is able to produce again; Days to Maturity in case of single-harvest crops.

All raw crop Gold/Day, apart from Ancient Fruit, is calculated within one in-game season (28 days). 

Ancient Fruit takes 28 days to mature and then produces fruit every 7 days. It can grow in Spring, Summer, and Fall. Calculating its profitability over one season would not represent accurate daily profit, therefore, its growing period is extended to 3 seasons (84 days).

<br>

## 2.3. Artisan Profitability

Artisan processing allows harvested crops to be converted into higher-value artisan goods using machines such as Kegs, Preserves Jars, and Dehydrators. These machines can produce different goods based on a crop with different processing time.

The analysis compares the profitability of selling crops raw against processing them into artisan goods.


### 2.3.1. Artisan Profitability Assumptions

In order to simplify and standardize the results, the following assumptions were used:
- One crop tile and one artisan machine.
- Crops are planted on Day 1.
- Extra harvest chances and fertilizers are excluded.
- Available crops are harvested in the morning and placed in the machines immediately.
- Artisan machines process items sequentially (e.g. If a crop gives two items per harvest, they are processed one by one; if more items are harvested in the meantime, they are placed in the machine as soon as it finishes processing previous items; basically, a processing queue is formed).
- Artisan goods, if available, are collected once per day in the morning (if a machine finishes processing after a few hours, the product is still collected the following morning).
- Dehydrator can process all available fruit at once within one day and artisan prices are represented on a per-fruit basis instead of five-fruit batch. This prevents from ending up with unprocessed crops.

<br>

### 2.3.2. Total Elapsed Days

Total Elapsed Days represents the time from planting a crop until the final artisan product is completed. It is used in calculating Artisan Gold/Day.

The analysis treats growing crops and artisan processing as overlapping processes: while newly planted crops are growing, previously harvested crops are being processed in the artisan machine. Therefore, processing begins as soon as the first harvest becomes available. 

As a result, Total Elapsed Days consists of the crop-growing period and any additional time required to finish processing the remaining harvested crops after the final harvest.

This approach reflects a production cycle in which growing crops and artisan processing run in parallel.

<br>

### 2.3.3. Artisan Gold/Day Calculation Method

Unlike raw crop profitability, artisan profitability must account for additional time required to process harvested crops.

The metric estimates the profit generated per day from planting a crop until the last artisan product is completed:

> $$
> \text{Artisan Gold/Day} = \frac{\text{Total Artisan Revenue} - \text{Seed Price}}{\text{Total Elapsed Days}}
> $$

Where:
- __Total Artisan Revenue__ - Artisan Price * Total Artisan Goods
- __Seed Price__ - Total seed price (one seed price in case of regrowable crops; seed price * max harvests in case of single-harvest crops)
- __Total Elapsed Days__ - Time from planting a crop until completion of the final artisan product (see [here](#232-total-elapsed-days) for more details)

Artisan Gold/Day is used in the following charts in Tableau Crop Profitability Dashboard:
- _Raw vs Artisan Comparison_ > _Keg_, _Jar_, _Dehydrator_ sections
- As a part of calculations in _Which processing method is more profitable for a crop?_

<br>

### 2.3.4. Raw vs Artisan Gold/Day Percentage Change

Tableau Crop Profitability Dashboard includes _"Which processing method is more profitable for a crop?"_ chart which compares the percentage change in profitability when crops are processed into artisan goods instead of being sold raw.

The percentage change is calculated as:

> $$
> \text{Profit Increase (\%)} = \frac{\text{Artisan Gold/Day} - \text{Raw Gold/Day}}{\text{Raw Gold/Day}} \times 100
> $$

Positive values indicate that artisan processing increases daily profitability while negative values indicate that selling a crop raw is more profitable under the assumptions used.

<br>


# 3. Animal Analysis

## 3.1. Assumptions and Simulation Methodology

The animal analysis estimates the profitability of raising different farm animals based on their production frequency, produce quantity and quality, as well as selling prices.

Unlike crop profitability, animal production involves random outcomes and changing conditions such as daily luck, weather, friendship, and produce quality. Therefore, a simulation approach is used to estimate expected revenue.


### 3.1.1. General Assumptions

The simulation uses the following assumptions:
- Animals are fed and petted every day.
- Animals are never left outside overnight.
- Animal mood is fixed at its maximum value of 255 throughout the simulation.
- All animals start with 0 friendship points.
- Animals receive 15 friendship points daily (for petting).
- Cows, sheep, and goats receive additional 5 friendship points on days when they produce (for milking or shearing)
- Friendship points are added after production.
- Friendship is capped at 1000 points.
- Coopmaster profession and Golden Animal Crackers are excluded.
- Daily luck is randomly generated from -0.1 (unlucky) to 0.1 (lucky). Is used in calculations involving Duck Feather and Rabbit's Foot. 
- Weather is generated according to the game's seasonal probabilities. Is used in calculations involving Truffle.
- Since Truffle is considered a foraged item rather than an animal produce, Foraging level 10 and no Botanist profession is assumed.

These assumptions represent a consistently maintained farm where animals receive optimal daily care.

<br>

### 3.1.2. Production Simulation

Animal production is simulated over 112 in-game days, representing one in-game year. To account for random production outcomes, the simulation is repeated 1000 times.

The simulation accounts for:
- Animal maturity, production schedules, and specific mechanics.
- Regular and conditional production.
- Random production outcomes.
- Produce quantity and quality.
- Daily luck and weather where applicable.

<br>

__Produce Quality__:

Animals can produce items of different quality: normal, silver, gold, and iridium. 
Animal produce quality is determined using the animal's friendship and mood (see [Stardew Valley Wiki](https://stardewvalleywiki.com/Animals)).

First, the animal produce quality score is calculated:

> $$
> \text{Produce Quality Score} = (\frac{\text{Friendhip}}{1000}) - (1 - \frac{\text{Mood}}{225})
> $$

- If the score > 0.95, then (score / 2) is tested against a random number between 0-1. If successful, then iridium quality.
- If unsuccessful, (score / 2) is tested against a random number between 0-1. If successful, then gold quality.
- If unsuccessful, score is tested against a random number between 0-1. If successful, then silver quality.
- If unsuccessful, then normal quality.


Truffle quality score is calculated as (see [Stardew Valley Wiki](https://stardewvalleywiki.com/Foraging)):
- First, tests for gold quality: Foraging level / 30
- If fails, tests for silver quality: Foraging level / 15
- If fails, then normal quality.

The selling price of produce is then adjusted to its quality and rounded down to the nearest whole number:

| Quality | Price Multiplier |
|:-------:|:----------------:|
| Normal | 1.0 |
| Silver | 1.25 |
| Gold | 1.5 |
| Iridium | 2.0 |

<br>

__Large Products__:

Chickens, Cows, and Goats can produce Large versions of their produce if their friendship is 200 or higher.

Large product score is calculated as (see [Stardew Valley Wiki](https://stardewvalleywiki.com/Animals)):

> $$
> \text{Large Product Score} = \frac{\text{Friendship} + (\text{Mood} \times \text{Mood Modifier})}{1200}
> $$

- The large product score is tested aganst a random number between 0-1.
- If successful, a large product is produced.

In the analysis, Mood Modifier is fixed at 1.5 since Mood is fixed at 255.

<br>

__Deluxe Products__:

Ducks and Rabbits can produce deluxe products: Duck Feather and Rabbit's Foot. The production of these items is based on daily luck.

Deluxe product score is calculated as (see [Stardew Valley Wiki](https://stardewvalleywiki.com/Animals)):

> $$
> \text{Rabbit Deluxe Score} = \frac{\text{Friendship} + (\text{Mood} \times \text{Mood Modifier})}{5000} + \text{Daily Luck}
> $$

> $$
> \text{Duck Deluxe Score} = \frac{\text{Friendship} + (\text{Mood} \times \text{Mood Modifier})}{4750} + \text{Daily Luck}
> $$

- The deluxe product score is tested aganst a random number between 0-1.
- If successful, a deluxe product is produced.

In the analysis, Mood Modifier is fixed at 1.5 since Mood is fixed at 255.

<br>

__Simulation Results and Data Aggregation__:

One simulation returns a daily revenue for each animal over one in-game year.

Once the simulation is repeated 1000 times, the results are aggregated to calculate average daily production revenue over an in-game year for each animal. Such aggregation of 1000 simulations helps account for random variation in animal production, daily luck, and weather conditions.

The simulation output is used in two ways: to calculate average animal profitability and days to recoup animal purchase cost.

<br>

## 3.2. Raw Animal Produce Profitability

### 3.2.1. Animal Gold/Day Calculation Method

The metric used to estimate raw animal produce profitability is __Animal Gold/Day__ which represents the expected daily profit from an animal if its produce is sold raw. It is important to note that this metric represents __gross revenue per day__, not net profit since animal purchase costs and other expenses are not deduced from this calculation. 

__Animal Gold/Day__ is based on the simulated production over one in-game year so it accounts for animal maturity time, production frequency, friendship and random variations. For each animal, daily revenue is averaged separately for every day of the year across 1000 simulations which results in 112 average daily revenue values per animal. These daily averages then are summed for each animal and divided by 112 days to find __Animal Gold/Day__. 

The results are statistical estimates and may not reproduce every individual in-game outcome. In particular:
- The simulation represents a 112-day period, from an animal being purchased with 0 friendship, so further profit in the following years is expected to be higher.
- The simulation doesn't include animal purchase cost, the cost of special tools needed to receive produce from some animals (e.g. Milk Pail for cows) or other expenses.
- Mood is fixed at its maximum which leads to producing better quality items and, consequently, increasing __Animal Gold/Day__.

Animal Gold/Day is used in the following charts in Tableau Farm Animal Profitability Dashboard:
- _What animal is the most profitable?_
- As a part of calculations in _How many days to recoup animal cost?_

<br>

### 3.2.2. Animal Payback Period Calculation Method

The payback period estimates how long it takes for an animal to generate enough revenue to recover its initial purchase cost.

Unlike Animal Gold/Day, which uses average yearly revenue, the payback calculation uses average daily revenue from the simulations. This allows the analysis to account for the timing of production rather than assuming that revenue is generated evenly throughout the year.

First, daily revenue is accumulated from the day an animal is purchased:

> $$
> \text{Cumulative Revenue}_{d} = \sum_{i=1}^{d}\text{Daily Revenue}_{i}
> $$

Next, the cumulative revenue is compared with animal purchase cost. The payback day is the first day on which cumulative revenue equals or exceeds that cost:

> $$
> \text{Payback Day} = \min\{d: \text{Cumulative Revenue}_d \geq \text{Animal Cost}\}
> $$

This metric represents the time required to recover the animal's purchase price through raw produce sales. Building costs, feed expenses, and other farm investments, except for animal purchase price, are not incuded.

Payback Period is used in the following charts in Tableu Farm Animal Profitability Dasjboard:
- _How many days to recoup animal cost?_

<br>

## 3.3. Artisan Animal Produce 

The analysis compares the selling value of raw animal produce with the estimated value of the artisan goods made from it.

The analysis does not consider it useful to calculate artisan Gold/Day since animal artisan machines complete their work within in-game hours. Instead, it compares the value of individual produce items and their resulting artisan goods at different quality levels. 

<br>

### 3.3.1. Expected Artisan Price and Exceptions

Each animal artisan product has its own price and some can be of different qualities. Some animal produce can produce the same artisan product (e.g. Egg, Large Egg, Ostrich Egg, Golden Egg produce Mayonnaise). 

However, there are some exceptions in terms of quantity and quality (see [Stardew Valley Wiki](https://stardewvalleywiki.com/Animal_Products_Profitability)):

| Raw Produce | Artisan Product | Special Rule |
|:-----------:|:---------------:|:-------------|
|Egg| Mayonnaise | Normal-quality mayonnaise regardless of egg quality |
|Large Egg| Mayonnaise | Gold-quality mayonnaise regardless of egg quality |
| Golden Egg | Mayonnaise | One egg produces three gold-quality mayonnaise |
| Ostrich Egg | Mayonnaise | One egg produces ten mayonnaise of the same quality as the egg |
| Milk/Goat Milk | Cheese | Normal-quality cheese regardless of milk quality |
| Large Milk/Large Goat Milk | Cheese | Gold-quality cheese regardless of milk quality |
| Wool | Cloth | Has a quality-dependent chance of producing two pieces of cloth instead of one |

The probability of obtaining two pieces of Cloth:
| Wool Quality | Chance of Producing 2 Cloth |
|:------------:|:---------------------------:|
| Normal | 0% |
| Silver | 10% |
| Gold | 50% |
| Iridium | 100% |

Expected Artisan Price accounts for the resulting product quality and quantity. The resulting values are estimated based on the conditions described above.

The results are statistical estimates and may not reproduce every individual in-game outcome.

Expected Artisan Price is used in the following charts in Tableau Farm Animal Profitability Dashboard:
- _Raw vs Artisan Comparison_ > _Expected Artisan Price_ section
- As a part of calculations in _When is processing worth it?_

<br>

### 3.3.2. Raw vs Artisan Percentage Change

The percentage change measures how much the selling value changes when raw produce is processed into artisan goods.

> $$
> \text{Percentage Change} = \frac{\text{Artisan Goods Value}-\text{Raw Produce Value}}{\text{Raw Produce Value}}\times 100
> $$

Where:
- __Raw Produce Value__ - Selling price of one raw produce item at the specified quality.
- __Artisan Goods Value__ - Total estimated selling value of the artisan product obtained from processing that item

Positive values indicate that processing increases the selling value. Negative values indicate that selling the raw produce is more profitable.

The percentage change is used in the following charts in Tableau Farm Animal Profitability Dashbaoard:
- _When is processing worth it?_

The use of profession and bonuses filters are especially helpful to see how the percentage change differs.

<br>

# 4. Fish Analysis

The Fish analysis evaluates two different ways of generating revenue through fishing:
- __Rod Fishing Profitability__ - estimates the expected value of catching fish under different fishing conditions including location, season, weather, and time of day.
- __Fish Pond Profitability__ - estimates the expected daily value of fish pond produce across different populations and the time required to recover the pond construction cost.

The analysis uses expected values based on fish spawn probabilities and fish pond production probabilities.

<br>

## 4.1. Rod Fishing Profitability

### 4.1.1 Assumptions

The analysis uses the following assumptions:
- Fishing level 10.
- Iridium Rod is used for fishing.
- The casting distance is always 5 tiles from land, excluding the depth penalty.
- No bait, tackle, food buffs or other items that could affect fishing results.
- Every fish that bites is successfully caught.
- All fish are valued at their normal quality.
- Legendary, quest, crab pot fish are excluded from this analysis.

<br>

### 4.1.2. Fish Spawn Probabilities Calculation Method

Different fish can spawn under different conditions. Such conditions include:
- Fishing location and area type (e.g. lake or pond)
- Season
- Weather (sunny or rainy)
- Time of day

These conditions determine the eligible group of fish.

The fish spawn mechanics used in the analysis are taken from this [Reddit post](https://www.reddit.com/r/StardewValley/comments/113yce7/is_there_a_formula_to_calculate_fish_spawning/) and confirmed by debugging fish chance calculations in the game with dnSpy.

When a fishing rod is cast, the game creates a spawning queue containing fish eligible under the current conditions. Fish are considered in an order determined by their precedence. When multiple fish have the same precedence, their order is randomized.

The game checks fish in queue order. If a fish successfully passes its spawn check, it bites. If it fails, the game checks the next fish in the queue. If all eligible fish fail, a trash item is caught instead.

The spawn probability of an individual fish is based on its spawn multiplier, fishing level, and casting depth.

This probability is calculated as:

> $$
> \text{Base Spawn Probability} =
> \min(0.9,\ \text{Spawn Multiplier} - max(0,\ \text{Minimum Depth} - \text{Actual Depth}) \times \text{Depth Multiplier} \times \text{Spawn Multiplier} + \frac{\text{Fishing Level}}{50})
> $$

Under the assumptions used in this analysis, the probability is simplified to:

> $$
> \text{Base Spawn Probability} = \min(0.9,\ \text{Spawn Multiplier} + \frac{\text{Fishing Level}}{50})
> $$

Because cast distance (Actual Depth) is assumed to be 5 (max casting distance), no depth penalty is applied. No additional modifiers from bait, tackle, or other items are included.

The probability of catching a particular fish is not necessarily equal to base spawn probability. Since fish with the same precedence are ordered randomly in a fish spawn queue, the analysis considers every possible order of fish with equal precedence. The spawn probabilities for each fish in each possible order are averaged.

The resulting probabilities represent the likelihood of catching each fish per bite under the current conditions. However, it is not a guaranteed outcome in an individial fishing attempt. 

<br>

### 4.1.3. Expected Gold/Bite Calculation Method

Once the spawn probability has been calculated for each eligible fish, it is multiplied by that fish's base-quality selling price. The expected Gold/Bite is the sum of the expected values of all possible fish catches.

> $$
> \text{Expected Gold/Bite} = \sum_{i=1}^n P_{i} \times V_{i}
> $$

Where:
- $n$ - number of eligible fish
- $P_i$ - probability of catching a fish
- $V_i$ - base quality selling price of fish

This calculation provides the expected selling value of one fishing bite, taking into account the probability of catching each eligible fish.

<br>

### 4.1.4. Expected Gold/Hour Calculation Method

To compare fishing locations by hourly profitability, the expected Gold/Bite is converted into expected Gold/Hour.

The analysis assumes that two fish can successfully be caught per in-game hour using an Iridium Rod with no additional bonuses.

> $$
> \text{Expected Gold/Hour} = \text{Expected Gold/Bite} \times 2
> $$

This is a productivity assumption used to standardize fishing results. Actual speed may differ.

Expected Gold/Hour is used in the following charts in Tableau Fish Profitability Dashboard:
- _How does expected profit change by hour?_

### 4.1.5. Expected Gold/Day Calculation Method

To make fishing profitability comparable with crop and animal profitability, the expected hourly revenue is converted into an estimated daily revenue.

> $$
> \text{Expected Gold/Day} = \text{Expected Gold/Hour} \times \text{Hours/Day}
> $$

This is a theoretical daily estimate: it assumes fishing all day and does not account for travel time, energy limitations or interruptions.

Expected Gold/Day is used in the following charts in Tableau Fish Profitability Dashboard:
- _What fishing location is the most profitable?_

<br>

## 4.2. Fish Pond Profitability

A fish can be placed in a fish pond and generate produce over time. Only one type of fish can be placed in a pond at a time, although the analysis discovered that there are pond types. Fish belonging to the same pond type share the same production rules and probabilities. 

Fish ponds have population - the number of fish currently in a pond, with maximum population of 10, except for legendary fish that has the fixed population value of 1. All fish ponds start with population 1.

Fish in fish ponds can reproduce and spawn additional fish over time (individual to fish) or a player can add new fish manually to a pond. This analysis assumes fish reproducing. 

Although the maximum population for most ponds is 10, the initial capacity is lower and can be increased over time. At certain populations, fish can request items (referred as "quests" in this analysis) to increase the pond capacity. The initial capacity, populations at which quests appear, and quest items vary across individual fish.  

The analysis focuses on:
- Expected daily gold generated by pond produce.
- Days required to reach maximum population.
- Days required to recover the pond construction cost.

<br>

### 4.2.1. Assumptions

The analysis uses the following assumptions:
- Every pond starts with one fish.
- No additional fish are manually added.
- Fish reproduce according to their species-specific spawning period.
- When population growth is blocked by the current capacity, a quest is triggered after the spawning period.
- Quests are completed on the day they appear.
- Quest expenses are calculated by averaging selling prices of items required for a quest.
- The next population increase after completing a quest occurs after another spawning period.
- Fish with a spawning period of 999999 days is treated as non-reproducing and is excluded from pond construction payback days calculation.
- Pond construction is 5000g., the expenses for other construction materials are not included.

The results should be interpreted as comparative estimates under the selected assumptions, rather than exact predictions.

<br>

### 4.2.2. Expected Fish Pond Gold/Day Calculation Method

The majority of fish ponds can produce Roe and, depending on the fish species and population, other items. Roe selling price varies from fish to fish and is calculated through a formula (see [Stardew Valley Wiki](https://stardewvalleywiki.com/Roe)):

> $$
> \text{Roe Price} = 30 + \frac{\text{Base Fish Price}}{2}
> $$

Fish pond produce has its own probabilities of being produced which depend on fish pond population and production rules. Roe has also a probability to produce more than one item - on average, 0.25 extra Roe chance.

According to [Stardew Valley Wiki](https://stardewvalleywiki.com/Modding:Fish_ponds), the game fist determines whether a pond produces anything that day using a formula:

> $$
> \text{Production Check} = 15 + 8 \times \text{Population}
> $$

It then selects population-eligible items and checks against them in a predetermined order. It is possible that a pond does not produce anything.

The analysis uses overall daily production probabilities, which account for both the chance of a pond producing anything and the probability of each individual item being selected.

The expected Gold/Day is calculated by multiplying each item's daily production probability by its selling value and summing the results:

> $$
> \text{Expected Gold/Day} =
> \sum_{i=i}^n P_i \times V_i \times Q_i
> $$

Where:
- $n$ - number of possible produce items
- $P_i$ - overall daily probability of producing an item
- $V_i$ - expected selling price per one unit
- $Q_i$ - expected quantity of an item

This gives the expected daily selling value of the pond's output at a particular population. 

Expected Pond Gold/Day is used in the following charts in Tableau Fish Profitability Dashboard:
- _What types of fish ponds are the most profitable?_
- As a part of calculations in _Days to recoup pond construction vs reach max population_

<br>

### 4.2.3. Fish Pond Population and Payback Simulation

A separate simulation is used to estimate how long it takes for a fish pond to reach its maximum population and recover its contruction cost. This is a deterministic day-by-day calculation using Expected Gold/Day and estimated quest expenses.

The simulation reflects the game's population growth mechanics: fish reproduce until they reach current pond capacity, at which point a quest is required to increase that capacity. Completing the quest triggers another spawning period before reproducing.

The simulation tracks days and populations, and the expected daily revenue (Expected Gold/Day) is determined by the current population.

Quest expenses are deducted on the day the quest is completed.

The daily contribution toward recovering the investment is:
> $$
> \text{Daily Contribution}_{\text{Day}} = \text{Expected Gold/Day}_{\text{Day}} -
> \text{Quest Expenses}_{\text{Day}}
> $$

The remaining investment is updated each day:
> $$
> \text{Remaining Investment}_{\text{Day}} =
> \text{Remaining Investment}_{\text{Day}-1} +
> \text{Daily Contribution}_{\text{Day}}
> $$

A negative remaining investment means that the pond has not yet recovered its construction cost. A value of zero or greater means that the investment has been recovered. 

The payback period is the first day on which the remaining investment becomes zero or positive:

> $$
> \text{Payback Day} =
> \min{\text{Day}: \text{Remaining Investment}_\text{Day} \geq 0}
> $$

The time required to reach the target population is the first day on which the recorded population reaches 10:

> $$
> \text{Max Population Day} =
> \min{\text{Day}: \text{Population}_\text{Day} = 10}
> $$

For fish that do not reproduce, this metric is not applicable. 

The simulation continues until both the target population has been reached and the construction cost has been recovered. This ensures that the full progression is available for analysis, even if one milestone occurs before the other.

Payback Day and Max Population Day are used in the following charts in Tableau Fish Profitability Dashboard:
- _Days to recoup pond construction vs reach max population_

<br>

# References
- https://stardewvalleywiki.com/Crops
- https://stardewvalleywiki.com/Animals
- https://stardewvalleywiki.com/Foraging
- https://stardewvalleywiki.com/Animal_Products_Profitability
- https://stardewvalleywiki.com/Roe
- https://stardewvalleywiki.com/Modding:Fish_ponds
- https://www.reddit.com/r/StardewValley/comments/113yce7/is_there_a_formula_to_calculate_fish_spawning/
