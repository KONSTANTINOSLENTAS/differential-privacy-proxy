from fastapi import FastAPI, HTTPException
import psycopg2
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import numpy as np

app = FastAPI(title="Differential Privacy Proxy")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


DB_USER = "admin"
DB_PASS = "secretpassword"
DB_NAME = "company_data"
DB_HOST = "localhost"
MAX_SALARY = 150000



def get_db_connection():
    try:
        return psycopg2.connect(
            dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Database connection failed.")

@app.get("/api/salary/average")
def get_noisy_average_salary(department: Optional[str] = None, epsilon: float = 0.5):
    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # 1. Fetch data, filtering by department if one was provided
        if department:
            cur.execute("SELECT AVG(salary), COUNT(salary) FROM employees WHERE department = %s;", (department,))
        else:
            cur.execute("SELECT AVG(salary), COUNT(salary) FROM employees;")
            
        result = cur.fetchone()
        
        # Guard clause: If the department doesn't exist or is empty
        if result[0] is None:
            raise HTTPException(status_code=404, detail="No data found for that criteria.")

        true_average = float(result[0])
        total_employees = int(result[1])

        # 2. Calculate Sensitivity and Scale based on the specific group size
        sensitivity = MAX_SALARY / total_employees
        scale_b = sensitivity / epsilon

        # 3. Generate Noise and Apply
        noise = np.random.laplace(loc=0.0, scale=scale_b)
        noisy_average = true_average + noise

        return {
            "query_target": department if department else "All Employees",
            "group_size": total_employees,
            "epsilon_budget": epsilon,
            "noisy_average": round(noisy_average, 2),
            # Keep these for your own testing, remove for a true production app!
            "true_average": round(true_average, 2), 
            "noise_added": round(noise, 2)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
        