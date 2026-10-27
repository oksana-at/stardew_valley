from sqlalchemy import create_engine
from sv_analysis.shared.config import SQL_CONNECTION_STRING

engine = create_engine(SQL_CONNECTION_STRING)
