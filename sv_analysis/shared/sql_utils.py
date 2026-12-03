import pandas as pd
from sv_analysis.shared.database import engine
from sqlalchemy import text

def get_sql_to_df(sql_query, engine=engine):
    """
    Execute a SQL query and return the results as a pandas DataFrame.

    """
    with engine.connect() as connection:
        df = pd.read_sql(sql_query, connection)
    
    return df

def send_df_to_sql(df, table_name, engine=engine, schema ='clean', if_exists='replace'):
    """
    Send a pandas DataFrame to a SQL database.

    """
    with engine.connect() as connection:
        df.to_sql(table_name, con=connection, schema=schema, if_exists=if_exists, index=False)

    print(f"Uploaded {len(df)} rows to {schema}.{table_name}")


def execute_sql(sql_query, engine=engine):
    """
    Execute a SQL statement without returning a DataFrame.
    """
    with engine.begin() as connection:
        connection.execute(text(sql_query))
