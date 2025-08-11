from fastapi import FastAPI, Response, status, HTTPException
from fastapi.params import Body
from pydantic import BaseModel
from random import randrange
import psycopg2
from psycopg2.extras import RealDictCursor
import time


app = FastAPI()


class Product(BaseModel):
    name: str
    count: int
    is_fresh: bool = True

class Employee(BaseModel):
    name: str = "unknown"
    rank: str = "newbee"
    salary: int = 0
    bonus: int = 0
    id: int = 0


while True:
    try: 
        connection = psycopg2.connect(host='localhost', database='my_proj_3',
                                    user='postgres', password='admin', cursor_factory=RealDictCursor)
        # that must not be here 9_9//
        cursor = connection.cursor()
        print("Database connection was successfull")
        break
    except Exception as error:
        print("Connection to database failed \nError: ", error)
        time.sleep(2)


all_products = [{"name": "prod_1", "count": 0, "id": 1}, \
                {"name": "salad", "count": 29, "id": 2}]
all_employees = [{"id": 1, "name": "employee_1", "rank": "newbee", "salary": 100, "bonus": 0}, \
             {"id": 2, "name": "ashot", "rank": "shef", "salary": 69000, "bonus": -30000}]


@app.get("/")
async def root():
    return {"message": "there is a project"}

@app.get("/products")
async def get_products():
    cursor.execute("""SELECT * from products""")
    products = cursor.fetchall()
    return {"data": products}


# @app.post("/product_supplies")
# async def add_products(payload: dict = Body(...)):
#     print(payload)
#     return {"products_added": f'product {payload['name']} count {payload['count']}'}


@app.post("/products", status_code=status.HTTP_201_CREATED)
async def add_product(product: Product):
    # all_products.append(new_product.model_dump())
    cursor.execute("""INSERT INTO products (name, count, is_fresh) VALUES (%s, %s, %s) RETURNING * """, 
                   (product.name, product.count, product.is_fresh))
    new_product = cursor.fetchone()
    connection.commit()

    return {"data": new_product}


@app.get("/employees")
async def get_employees():
    # return {"data": all_employees}
    cursor.execute("""SELECT * from employees""")
    employees = cursor.fetchall()
    return {"data": employees}

@app.post("/employees", status_code=status.HTTP_201_CREATED)
async def add_employee(employee: Employee):
    # employee_dict = new_employee.model_dump()
    # return {"data": employee_dict}
    cursor.execute("""INSERT INTO employees (name, rank, salary, bonus) VALUES (%s, %s, %s, %s) RETURNING * """, 
                   (employee.name, employee.rank, employee.salary, employee.bonus))
    new_employee = cursor.fetchone()
    connection.commit()

    return {"data": new_employee}


@app.get("/employees/{id}")
async def get_employee(id: int, response: Response):
    cursor.execute("""SELECT * from employees WHERE id = %s """, (str(id)))
    one_employee = cursor.fetchone()

    # one_employee = [empl_dict for empl_dict in all_employees if id == empl_dict["id"]]
    if not one_employee: 
        # response.status_code = status.HTTP_404_NOT_FOUND
        # return {"massage": f'employee with id {id} was not found'}
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f'employee with id {id} was not found')
    return {"employee_data": one_employee}