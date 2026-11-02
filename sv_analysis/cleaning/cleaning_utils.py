import re

def print_df_info(df):
    """
    Print information about a pandas DataFrame.

    """
    print(df.head())
    print(df.dtypes)
    print(f"Missing values in each column:\n{df.isnull().sum()}")
    print(f"Number of duplicate rows: {df.duplicated().sum()}")


def standardize_column_names(df):
    """Convert column names to lowercase snake_case."""
    df = df.copy()
    df.columns = [
        re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", str(col))
        .replace(" ", "_")
        .lower()
        for col in df.columns
    ]
    return df
