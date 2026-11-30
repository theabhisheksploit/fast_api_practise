import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')

# create engine or connection
engine = create_engine(DATABASE_URL)
with engine.connect() as conn:
    version = conn.execute(text("select version()")).scalar()
    print(version)
    
# .all() all row
#.first() only first row
# .scalar() only first value or first