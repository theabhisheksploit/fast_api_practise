from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field
import json

class Student(BaseModel):
    name : str = Field(..., max_length=50)
    language : str = Field(..., max_length=25)
    id: str = Field(...,max_length= 2000)
    bio : str = Field(..., max_length= 2000)
    version : float = Field(..., examples= [1.6], le=10)
    email : EmailStr | None = None
    
# now lets add custom Validation for the field
    @field_validator("name")
    @classmethod
    def name_val(cls, val):
        if not val.replace(" ", "").isalpha():
            raise ValueError("Name must bhi letter  and spaces not any numeric value")
        return val.title()

# now lets compute with the help of pydantic by using compute_validator
    @computed_field
    @property
    def grade(self) -> str:
        if self.version >= 9.5:
            return "A+"
        elif self.version >= 7.5:
            return "A"
        elif self.version >= 6.5:
            return "B+"
        elif self.version < 6.5:
            return "C"
        else:
            return "Fail"
        
    
# s = Student(name="abhishek gupta", language="hindi",id=2,bio= "i am the best baby boiiss",version=10, email="abhishek@gmail.com")
            

# print(s.name, s.version, s.email, s.grade)

# lets chenge the object into dict so we can save into db

# data = s.model_dump()
# print(data)

with open('data.json', 'r') as file:
    dt = json.load(file)
for info in dt:
    s = Student(**info)

print(s.name, s.bio)
