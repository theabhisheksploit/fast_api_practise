from fastapi import FastAPI, HTTPException, Path, Query
from typing import Any
from datetime import date
from pydantic import BaseModel, Field, field_validator, computed_field
from fastapi.middleware.cors import CORSMiddleware
import json
import os
from dotenv import load_dotenv
load_dotenv()


app = FastAPI(title="Research Tool")

#cors = cross origin resource sharing
app.add_middleware(
    CORSMiddleware, allow_methods=['*'],
    allow_credentials= True,
    allow_headers=['*'],
    allow_origins=['*']
)


@app.get("/health")
async def health():
    return {"status": "True"}


@app.get("/article/{article_id}")
async def get_article(article_id: int, verbose: bool = False) -> dict[str, Any]:
    return {"id": article_id, "verbose": verbose}


@app.get("/")
async def home():
    return {"Welcome": "hi buddy"}


@app.get("/about")
async def about():
    return {"Welcome": "this is about"}


# dynamic route
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user_id": user_id}


# query parameter after ?
@app.get("/abc")
async def abc(name: str = None):
    return {"name": name}


@app.get("/item")
async def items(name: str = None, price: int = 0):
    return {"name": name, "price": price}


@app.post("/user_created")
async def user_creation(user: dict[str, Any]):
    return {"message": "New user has been created", "user": user}


# pydantic schema
class User(BaseModel):
    Name: str
    Age: int


@app.post("/name")
async def item(user: User):
    return {"message": "AG", "user": user}


# nested module or inherit the class
class Address(BaseModel):
    city: str
    state: str


class Pser(BaseModel):
    name: str
    age: int
    address: Address


@app.post("/add")
async def add(user: Pser):
    return {"message": "ok ok", "Data": user}


# todo app
class Todo(BaseModel):
    id: int
    title: str
    is_completed: bool = False


# create
todo_data = []


@app.post("/todo")
async def todo(todo: Todo):
    todo_data.append(todo)
    return {"message": "todo is added", "todo": todo}


# read
@app.get("/todo")
async def get_todo():
    return todo_data


# read by filter
@app.get("/todo/{id}")
async def get_todos(id: int):

    for do in todo_data:
        if do.id == id:
            return do
    return {"error": "not found"}


# update
@app.put("/todo/{id}")
async def update_todo(id: int, updated_todo: Todo):
    for i, do in enumerate(todo_data):
        if do.id == id:
            todo_data[i] = updated_todo
            return {"message": "Todo is updated", "data": updated_todo}
    return {"error": " todo not found"}


# delete/  used by pop
@app.delete("/todo/{id}")
async def delete_todo(id: int):
    for i, do in enumerate(todo_data):
        if do.id == id:
            todo_data.pop(i)
            return {"message": "todo deleted = {id}"}
    return {"error": "No todo"}


# path + param + query
@app.put("/todo/{id}")
async def notify_update(id: int, update: Todo, nitify: bool = False):
    for i, do in todo_data:
        if do.id == id:
            do[i] = update
            nitify = True
            return {"message": "updated", "notify": nitify, "data": update}
    return {"erorr": "no updation"}


# print json
def load_json(data: str):
    with open(data, "r") as file:
        return json.load(file)


@app.get("/json")
async def data_laod(path: str, version: float):
    datas = load_json(path)
    result = [data for data in datas if data.get("version") == version]
    return result


# sorting the fields
SORT_FIELDS = ["name", "version", "language"]
SORT_ORDER = ["asc", "desc"]


@app.get("/json/sort")
async def sort_data(
    sort_by: str = Query(
        ..., description="sort by name, version, language", examples="['name']"
    ),
    order_by: str = Query(..., description="order by desc or asc", examples="['asc']"),
):
    if sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort by {sort_by}, choosw from {SORT_FIELDS}",
        )
    if order_by not in SORT_ORDER:
        raise HTTPException(
            status_code=404,
            detail=f"invalid order by {order_by}, choose form {SORT_ORDER}",
        )
    datas = load_json("data.json")
    reverse = order_by == "desc"
    sorted_data = sorted(datas, key=lambda x: x[sort_by], reverse=reverse)
    return sorted_data


@app.get("/json/{language}")
async def get_data_lang(
    language: str = Path(..., description="check the language in the data"),
    version: float = Query(..., description="version of data in language"),
):
    datas = load_json("data.json")
    matched_records = [
        data
        for data in datas
        if data.get("language").lower() == language.lower()
        and data.get("version") == version
    ]
    if not matched_records:
        status_code = 404
        return {
            "message": f"langauge you are search for {language} and {version} is not found {status_code}"
        }
    return matched_records


@app.get("/pagination")
def page(
    page: int = Query(1, description="start page number", gt=0),
    lim: int = Query(2, description="limit of the page", ge=1, le=100),
):
    data = load_json("data.json")
    limit = len(data)
    start = (page - 1) * lim
    end = start + lim
    pagination = data[start:end]
    total_render = len(pagination)
    return {
        "start page": page,
        "limit page": limit,
        "total page": total_render,
        "render page": pagination,
    }


def save_file(data):
    with open("data.json", "w") as f:
        json.dump(data, f, indent=4)


class Vali(BaseModel):
    name: str = Field(..., max_length=50)
    language: str = Field(..., max_length=25)
    id: str = Field(..., min_length=10, max_length=10)
    bio: str = Field(..., max_length=1000)
    version: float = Field(..., le=10, examples=[5.6])

    @field_validator("name")
    @classmethod
    def name_val(cls, name) -> str:
        if not name.replace(" ", "").isalpha():
            raise ValueError(
                "Invalid input name, name should be without numeric value or special character"
            )
        return name.title()

    @computed_field
    @property
    def grade(self) -> str:
        if self.version >= 9.5:
            return "A+"
        elif self.version >= 7.5:
            return "A"
        elif self.version >= 6.5:
            return "B+"
        elif self.version >= 4:
            return "C"
        else:
            return "Fail"


# POST Method
@app.post("/create", status_code=201)
def create_student(student: Vali):
    data = load_json("data.json")
    if any(item.get("id") == student.id for item in data):
        raise HTTPException(status_code=400, detail="The Student already exist")
    data.append(student.model_dump(exclude="grade"))
    save_file(data)
    return {"message": "Data Added Successfullt", "data": student}


# update data
class Update_student(BaseModel):
    name: str | None = Field(None, max_length=50)
    language: str | None = Field(None, max_length=25)
    id: str | None = Field(None, min_length=10, max_length=10)
    bio: str | None = Field(None, max_length=1000)
    version: float | None = Field(None, le=10, examples=[5.6])



@app.put("/update/{student_id}")
def update_data(
    student_update: Update_student,
    student_id: str = Path(..., description="the is of the student"),
):
    data = load_json('data.json')
    student = next((item for item in data if item.get('id')== student_id), None )
    
    if not student:
        raise HTTPException(status_code=400, detail="The Student is doesn's exist")
    
    student.update(student_update.model_dump(exclude_unset=True))
    save_file(data)
    return {'message': 'Data successfully Updated',
            'data': student_update}
    
    
# delete method
@app.delete('/delete/{id}')
def del_data(id: str =Path(..., description='id for delete data')):
    data = load_json('data.json')
    originallen = len(data)
    data = [item for item in data if item.get('id')!= id]
    
    if len(data) == originallen:
        raise HTTPException(status_code=404, detail='data is not found')
    
    save_file(data)
    return {
        'message':'data delete successfully',
    }
    
