import os
from sqlalchemy import create_engine, text, Column, String, Integer
from dotenv import load_dotenv
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')

# create engine or connection
engine = create_engine(DATABASE_URL)
with engine.connect() as conn:
    version = conn.execute(text("select version()")).scalar()
    print(version.split(',')[0])
    
# .all() all row
#.first() only first row
# .scalar() only first value or first row

""""
DeclerativeBase is use to change python class to db table
"""

class Base(DeclarativeBase):
    pass

class StudentDB(Base):
    __tablename__ = "Student_records"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    

    
    
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

if db.get(StudentDB,"0CEPNRDV98KT3ORP") is None:
    db.add(StudentDB(id = "qweeedss", name ='AG', age=26))
    db.commit()
    

# read the data

for i in db.query(StudentDB).all():
    print(i.id, i.age, i.name)
    

#update
db_obj = db.get(StudentDB,'0CEPNRDV98KT3ORP')
db_obj.age = 120
db.commit()

    
