from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, field_validator, Field
import mysql.connector
import hashlib

# Connect to the database
mydb = mysql.connector.connect(
    host="mysql",
    user="root",
    password="root",
    database="my_internship"
)

# Create a cursor object
cursor = mydb.cursor()

app = FastAPI()

# Define a Pydantic model for our database schema
class DBModel(BaseModel):
    username: str = Field(
        ...,
        description="Username must be at least 3 characters, no special characters",
        example="john"
    )
    password: str = Field(
        ...,
        description="Password format: Min 8 chars, one uppercase (A-Z), one lowercase (a-z), one number (0-9), one special character (!@#$%^&*). Example: Password1!",
        example="Password1!"
    )
    email: str = Field(
        ...,
        description="Write email in this format: example@gmail.com",
        example="example@gmail.com"
    )

    @field_validator('username')
    def username_validation(cls, v):
        if len(v) < 3:
            raise ValueError('Username must be at least 3 characters long')
        if not v.isalnum():
            raise ValueError('Username must not contain special characters')
        return v

    @field_validator('password')
    def password_validation(cls, v):
        format_msg = "Password format: Min 8 chars, one uppercase (A-Z), one lowercase (a-z), one number (0-9), one special character (!@#$%^&*). Example: Password1!"
        if len(v) < 8:
            raise ValueError(f'Password must be at least 8 characters long. {format_msg}')
        if not any(char.isdigit() for char in v):
            raise ValueError(f'Password must contain at least one number. {format_msg}')
        if not any(char.isupper() for char in v):
            raise ValueError(f'Password must contain at least one uppercase letter. {format_msg}')
        if not any(char.islower() for char in v):
            raise ValueError(f'Password must contain at least one lowercase letter. {format_msg}')
        if not any(char in '!@#$%^&*' for char in v):
            raise ValueError(f'Password must contain at least one special character. {format_msg}')
        return v

    @field_validator('email')
    def email_format(cls, v):
        if '@' not in v or '.' not in v.split('@')[-1]:
            raise ValueError('Please write email in this format: example@gmail.com')
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "username": "john",
                    "password": "Password1!",
                    "email": "example@gmail.com"
                }
            ]
        }
    }


# 1. Get All Users with Pagination
@app.get("/users/pagination", status_code=status.HTTP_200_OK)
def get_users_pagination(page: int = 1, limit: int = 10):
    offset = (page - 1) * limit
    select_query = "SELECT * FROM users LIMIT %s OFFSET %s"
    cursor.execute(select_query, (limit, offset))
    results = cursor.fetchall()
    return {
        "page": page,
        "limit": limit,
        "data": results
    }

# 2. Get User By ID
@app.get("/users/{user_id}", status_code=status.HTTP_200_OK)
def get_user_by_id(user_id: int):
    select_query = "SELECT * FROM users WHERE id = %s"
    cursor.execute(select_query, (user_id,))
    result = cursor.fetchone()
    if result:
        return result
    else:
        raise HTTPException(status_code=404, detail="User not found")

# 3. Insert a New User
@app.post("/users", status_code=status.HTTP_201_CREATED)
def insert_user(user: DBModel):
    hashed_password = hashlib.sha256(user.password.encode()).hexdigest()
    insert_query = """
    INSERT INTO users (username, password, email)
    VALUES (%s, %s, %s)
    """
    values = (user.username, hashed_password, user.email)
    try:
        cursor.execute(insert_query, values)
        mydb.commit()
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Error: {err}")
    return {"message": "User inserted successfully"}

# 4. Update a User
@app.put("/users/{user_id}", status_code=status.HTTP_200_OK)
def update_user(user_id: int, user: DBModel):
    hashed_password = hashlib.sha256(user.password.encode()).hexdigest()
    update_query = """
    UPDATE users
    SET username = %s, password = %s, email = %s
    WHERE id = %s
    """
    values = (user.username, hashed_password, user.email, user_id)
    cursor.execute(update_query, values)
    mydb.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User updated successfully"}

# 5. Delete a User
@app.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(user_id: int):
    delete_query = "DELETE FROM users WHERE id = %s"
    cursor.execute(delete_query, (user_id,))
    mydb.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}