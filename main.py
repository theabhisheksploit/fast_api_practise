import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, Column, String, Integer
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session
from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field, ConfigDict
from fastapi import FastAPI, HTTPException, Path, Query, Depends
import pyodbc
import urllib.parse
from sqlalchemy.exc import IntegrityError

# Part 1 : load db url from env
load_dotenv()
connection_string = (
    f"DRIVER={{{os.getenv('DB_DRIVER')}}};"
    f"SERVER={os.getenv('DB_SERVER')};"
    f"DATABASE={os.getenv('DB_DATABASE')};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)
connection_url = f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(connection_string)}"
# create engine to connect DB
engine = create_engine(connection_url)
# with engine.connect() as conn:
#     version = conn.execute(text("select version()")).scaler()
#     print(f"connected with : {version.split(',')[0]}")
    
# Create SessionLocal and Base\
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

class Base(DeclarativeBase):
    pass

# create Table of on the base of your requirement
class Table_DB(Base):
    __tablename__ = "table_name"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
  
Base.metadata.create_all(bind=engine)
print("Table is ready....")

# Pydantic schema for input data
class Student_input(BaseModel):
    id : str = Field(..., description="id of the student")
    name : str = Field(..., description="name of the student",min_length=3, max_length=50)
    age : str = Field(..., description="age of the student", ge=18, le=100)
    version : float = Field(..., description="version of marks", le=0.0, ge=10.0)
    email : EmailStr = Field(..., description="email of the student", examples=["abc@gmail.com"])
    
    @field_validator("name")
    @classmethod
    def valide_name(cls, name : str) -> str:
        if not name.replace(" ", "").isalpha():
            raise ValueError("name must bhi alphabatical no any inter value")
        return name.title()
    
class StudentUpdate(BaseModel):
    id : str | None = Field(None, description="id of the student")
    name : str | None = Field(None, description="name of the student",min_length=3, max_length=50)
    age : str | None = Field(None, description="age of the student", ge=18, le=100)
    version : float | None = Field(None, description="version of marks", le=0.0, ge=10.0)
    email : EmailStr | None = Field(None, description="email of the student", examples=["abc@gmail.com"])
    
    @field_validator("name")
    @classmethod
    def valide_name(cls, name : str) -> str:
        if not name.replace(" ", "").isalpha():
            raise ValueError("name must bhi alphabatical no any inter value")
        return name.title()
    
    
# schema for output
class StudentResponse(Student_input):
    
    model_config = ConfigDict(from_attributes=True)
    @computed_field
    @property
    def grade(self) -> str:
        if self.version >=9.8:
            return "A+"
        elif self.version >=8:
            return "A"
        elif self.version >7:
            return "B+"
        else:
            return "Fail"

# db session per request

def get_db():
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
# create the fast api app
app = FastAPI()


# get endpoint , depends(get_db) means before running the get method, first run the get_db function and gave me the returns
app.get("/student_id/{student_id}", response_model=StudentResponse, status_code=200)
async def student_details(student_id : str = Path(..., description="id of student"),
                          db : Session = Depends(get_db)):
        student = db.get(Table_DB,student_id)
        if student is None:
            HTTPException(status_code=404, detail="student id you are looking for does not exist")
        return student
        
    
    
# post route endpoint
app.post("/update_version", response_model=StudentResponse, status_code=201)
async def update_version(student : Student_input = Path(..., description="version of student"),
                         db : sessionmaker = Depends(get_db)):
    
    if db.get(Table_DB, student.id):
        raise HTTPException(status_code=400, detail="student wuith the id already exist")
    new_student = Table_DB(**student.model_dump())
    db.add(new_student)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(status_code=400, detail="student wuith the id already exist")
    
    db.refresh(new_student)
    return new_student

# put endpoint
@app.put("/update_sutud/{student_id}")
async def update_Std(student : StudentUpdate,
                     student_id :str = Path(..., description="student ID"),
                                            db : sessionmaker = Depends(get_db)):
    student_db =db.get(Table_DB, student_id)
    if student_db is None:
        raise HTTPException(status_code=404, detail="this student doesn't exist in our records")
    update = student.model_dump(exclude_unset=True)
    
    for key, value in update.items():
        if hasattr(student_db, key):
            setattr(student_db, key, value) 
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="student wuith the id already exist")
    db.refresh(student_db)
    return student_db
    
# delete endpoint

@app.delete("/delete/{student_id}")
async def deleted_id(student : StudentUpdate, 
                     student_id : str = Path(...,description="id of student"),
                     db : sessionmaker = Depends(get_db)):
    student_db = db.get(Table_DB, student_id)
    if student_db is None:
        raise HTTPException(status_code=404, detail="not exist")
    db.delete(student_db)
    db.commit()
    db.refresh()
    return "deleted"
    
    


    
    
