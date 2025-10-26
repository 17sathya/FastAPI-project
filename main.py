from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from databases import Database
from sqlalchemy import Table, Column, Integer, String, Boolean, MetaData, create_engine

# --- Database setup ---
DATABASE_URL = "sqlite:///./todos.db"
database = Database(DATABASE_URL)
metadata = MetaData()

todos = Table(
    "todos",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("task", String, nullable=False),
    Column("completed", Boolean, default=False)
)

# Create database file and table if not exists
engine = create_engine(DATABASE_URL)
metadata.create_all(engine)

# --- FastAPI app ---
app = FastAPI()

# --- Pydantic model ---
class TodoItem(BaseModel):
    id: int
    task: str
    completed: bool = False

# --- Connect / Disconnect database ---
@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

# --- Routes ---

# Root
@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo API"}

# Create Todo
@app.post("/todos/")
async def create_todo(todo: TodoItem):
    # Check if ID exists
    query_check = todos.select().where(todos.c.id == todo.id)
    existing = await database.fetch_one(query_check)
    if existing:
        raise HTTPException(status_code=400, detail="ID already exists")
    query = todos.insert().values(id=todo.id, task=todo.task, completed=todo.completed)
    await database.execute(query)
    return {"message": "Todo created successfully", "todo": todo}

# Get all Todos
@app.get("/todos/")
async def get_todos():
    query = todos.select()
    return await database.fetch_all(query)

# Get Todo by ID
@app.get("/todos/{todo_id}")
async def get_todo(todo_id: int):
    query = todos.select().where(todos.c.id == todo_id)
    todo = await database.fetch_one(query)
    if todo:
        return todo
    raise HTTPException(status_code=404, detail="Todo item not found")

# Update Todo
@app.put("/todos/{todo_id}")
async def update_todo(todo_id: int, updated_todo: TodoItem):
    query_check = todos.select().where(todos.c.id == todo_id)
    existing = await database.fetch_one(query_check)
    if not existing:
        raise HTTPException(status_code=404, detail="Todo item not found")
    query = todos.update().where(todos.c.id == todo_id).values(
        task=updated_todo.task,
        completed=updated_todo.completed
    )
    await database.execute(query)
    return {"message": "Todo updated successfully", "todo": updated_todo}

# Delete Todo
@app.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int):
    query_check = todos.select().where(todos.c.id == todo_id)
    existing = await database.fetch_one(query_check)
    if not existing:
        raise HTTPException(status_code=404, detail="Todo item not found")
    query = todos.delete().where(todos.c.id == todo_id)
    await database.execute(query)
    return {"message": "Todo deleted successfully"}

# Optional: view all todos in DB
@app.get("/all-todos-db")
async def all_todos_db():
    query = todos.select()
    return await database.fetch_all(query)
