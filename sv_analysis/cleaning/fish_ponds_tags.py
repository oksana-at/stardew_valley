import pandas as pd
from sv_analysis.shared import sql_utils
import json

def run_fish_pond_tags():
    # Get the data from the raw database
    query_objects = """
            SELECT *
            FROM raw.objects
            """
    objects_raw = sql_utils.get_sql_to_df(query_objects)

    query_ponds = """
            SELECT *
            FROM raw.fish_ponds
            """
    fish_ponds_raw = sql_utils.get_sql_to_df(query_ponds)

    query_fish = """
            SELECT *
            FROM clean.fish_clean
            """
    fish_clean = sql_utils.get_sql_to_df(query_fish)

    # Function to convert to list
    def parse_list(value):
        """Convert a list or JSON-encoded list to a Python list."""
        if isinstance(value, list):
            return value

        if isinstance(value, str):
            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return parsed
            except json.JSONDecodeError:
                pass

        return []

    # Function to generate individual object tags
    def make_item_tag(name):
        """Generate tags such as 'item_lionfish' from an object name."""
        if pd.isna(name):
            return None

        tag_name = name.strip().lower()
        tag_name = tag_name.replace(" ", "_").replace("'", "")

        return f"item_{tag_name}"


    # Prepare pond rules
    ponds = fish_ponds_raw.copy()

    ponds["required_tags"] = ponds["RequiredTags"].apply(
        lambda value: parse_list(value)
    )

    if "Precedence" not in ponds.columns:
        ponds["Precedence"] = 0

    ponds["Precedence"] = ponds["Precedence"].fillna(0)

    # Preserve original order to resolve precedence ties
    ponds["_source_order"] = range(len(ponds))


    # Prepare object tags
    objects = objects_raw.copy()

    objects["context_tags"] = objects["ContextTags"].apply(
        lambda value: set(parse_list(value))
    )

    # Add the automatically generated item-name tag
    objects["item_tag"] = objects["Name"].apply(make_item_tag)

    objects["context_tags"] = objects.apply(
        lambda row: row["context_tags"]
        | ({row["item_tag"]} if row["item_tag"] else set()),
        axis=1
    )


    #  Match fish to pond rules
    def matches_required_tags(fish_tags, required_tags):
        """All positive tags must match; all negative tags must be absent."""
        for tag in required_tags:
            tag = tag.lower()

            if tag.startswith("!"):
                if tag[1:] in fish_tags:
                    return False
            elif tag not in fish_tags:
                return False

        return True


    def match_pond_rule(fish_tags, pond_rules):
        matching_rules = pond_rules[
            pond_rules["required_tags"].apply(
                lambda tags: matches_required_tags(fish_tags, tags)
            )
        ]

        if matching_rules.empty:
            return None

        matching_rules = matching_rules.sort_values(
            ["Precedence", "_source_order"],
            kind="stable"
        )

        return matching_rules.iloc[0]


    # Map object IDs to tags
    object_tags_by_id = objects.set_index("id")["context_tags"].to_dict()

    # Include the fish category tag because fish_clean identifies fish
    # and the game's default rule uses category_fish as a fallback.
    results = []

    for _, fish in fish_clean.iterrows():
        fish_id = fish["id"]
        fish_tags = object_tags_by_id.get(str(fish_id))

        # Try matching both string and non-string IDs
        if fish_tags is None:
            fish_tags = object_tags_by_id.get(fish_id)

        if fish_tags is None:
            results.append({
                "fish_id": fish_id,
                "pond_rule_id": None,
                "match_status": "object_not_found"
            })
            continue

        fish_tags = set(fish_tags) | {"category_fish"}

        if "fish_pond_ignore" in fish_tags:
            results.append({
                "fish_id": fish_id,
                "pond_rule_id": None,
                "match_status": "pond_ignored"
            })
            continue

        matched = match_pond_rule(fish_tags, ponds)

        if matched is None:
            results.append({
                "fish_id": fish_id,
                "pond_rule_id": None,
                "match_status": "no_matching_rule"
            })
        else:
            results.append({
                "fish_id": fish_id,
                "pond_rule_id": matched["Id"],
                "match_status": "matched",
                "precedence": matched["Precedence"],
                "matched_tags": matched["required_tags"]
            })

    fish_pond_mapping = pd.DataFrame(results)

    # Check the matching status
    print(fish_pond_mapping["match_status"].value_counts(dropna=False))

    # Inspect the fish with no matching rule
    unmatched = fish_pond_mapping[
        fish_pond_mapping["match_status"].isin(
            ["object_not_found", "no_matching_rule"]
        )
    ]

    # Send the DataFrame to the clean database
    sql_utils.send_df_to_sql(fish_pond_mapping, "fish_pond_mapping_tags")

    # Map fish to fish ponds
    query = """
            SELECT *
            FROM (
                SELECT 
                    fc.id AS fish_id,
                    fc."name" AS fish_name,
                    m.pond_rule_id
                FROM clean.fish_clean fc
                LEFT JOIN clean.fish_pond_mapping_tags m
                ON fc.id = m.fish_id) sub
            LEFT JOIN raw.fish_ponds p
            ON sub.pond_rule_id = p."Id"
            """

    fish_pond_mapped = sql_utils.get_sql_to_df(query)

    # Convert dictionaries and lists to JSON strings
    for col in fish_pond_mapped.columns:
        fish_pond_mapped[col] = fish_pond_mapped[col].apply(
        lambda x: json.dumps(x) if isinstance(x, (dict, list)) else x)

    # Send the DataFrame to the clean database
    sql_utils.send_df_to_sql(fish_pond_mapped, "fish_pond_mapped")

if __name__ == "__main__":
    run_fish_pond_tags()