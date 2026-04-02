import psycopg2
import random

# 1. Connection details matching your docker-compose.yml
DB_USER = "admin"
DB_PASS = "secretpassword"
DB_NAME = "company_data"
DB_HOST = "localhost"

# Sample data pools to generate fake employees
FIRST_NAMES = ["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Sam", "Jamie", "Drew", "Quinn"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
DEPARTMENTS = ["Engineering", "HR", "Marketing", "Sales", "Finance"]

def generate_mock_data(num_rows=1000):
    """Generates a list of tuples containing fake employee data."""
    data = []
    for _ in range(num_rows):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        dept = random.choice(DEPARTMENTS)
        # Random salary between $40,000 and $150,000
        salary = random.randint(40000, 150000) 
        data.append((first, last, dept, salary))
    return data

def seed_database():
    print("Connecting to PostgreSQL...")
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST
        )
        cur = conn.cursor()

        print("Creating 'employees' table...")
        # Create the table
        cur.execute("""
            DROP TABLE IF EXISTS employees;
            CREATE TABLE employees (
                id SERIAL PRIMARY KEY,
                first_name VARCHAR(50),
                last_name VARCHAR(50),
                department VARCHAR(50),
                salary INTEGER
            );
        """)

        print("Generating mock data...")
        mock_employees = generate_mock_data(1000)

        print("Inserting 1,000 employees into the database...")
        # Insert the data
        insert_query = "INSERT INTO employees (first_name, last_name, department, salary) VALUES (%s, %s, %s, %s)"
        cur.executemany(insert_query, mock_employees)

        conn.commit()
        print("Success! Database is seeded and ready to go.")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if conn:
            cur.close()
            conn.close()

if __name__ == "__main__":
    seed_database()