from sqlalchemy import create_engine
from shared.config import SQL_CONNECTION_STRING

engine = create_engine(SQL_CONNECTION_STRING)
