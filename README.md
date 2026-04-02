# Differential Privacy "Noise" Proxy
![[Project Demo](https://github.com/user-attachments/assets/9376b6d3-ef07-4b29-a79a-2f5551e3937a)]
## The Concept
Data privacy is a critical subset of cybersecurity. As data science teams require access to production databases for analytics, security teams must ensure that aggregate queries cannot be reverse-engineered to "deanonymize" individuals and expose sensitive Personally Identifiable Information (PII). 

This project solves the problem of protecting data **"in use"** by implementing a middleware proxy that sits between a data analyst and a PostgreSQL database. 

When a user runs an aggregate query (e.g., "What is the average salary of the Engineering department?"), the proxy calculates the true answer, applies the **Laplace Mechanism** to add mathematically calibrated noise based on a strict privacy budget ($\epsilon$), and returns the obfuscated result.

## Architecture & Tech Stack
* **Database:** PostgreSQL (Containerized via Docker)
* **Backend/Proxy:** Python, FastAPI
* **Math Logic:** NumPy (`numpy.random.laplace`)
* **Client Interface:** FastAPI Swagger UI / Postman

## The Math: The Laplace Mechanism
To guarantee differential privacy, the noise cannot be truly random. It must scale dynamically based on two factors:
1. **Privacy Budget ($\epsilon$):** A configurable parameter. A smaller $\epsilon$ guarantees stricter privacy (more noise), while a larger $\epsilon$ allows for higher accuracy (less noise).
2. **Sensitivity ($\Delta f$):** The maximum impact a single individual's data could have on the query result. 

The proxy calculates the required noise scale ($b = \Delta f / \epsilon$) and draws a value from a Laplace distribution centered at 0. 

*Note: In this application, smaller query groups (e.g., a specific department vs. the whole company) inherently trigger a higher sensitivity, resulting in the proxy automatically applying a larger noise spread to protect the individuals in that smaller subset.*

## How to Run Locally

### 1. Start the Database
Ensure Docker Desktop is running, then spin up the PostgreSQL container:
\`\`\`bash
docker compose up -d
\`\`\`

### 2. Seed the Database
Run the seeding script to generate 1,000 rows of mock employee data (names, departments, salaries):
\`\`\`bash
python seed_db.py
\`\`\`

### 3. Start the Proxy




Install the required dependencies and start the FastAPI server:
\`\`\`bash
pip install fastapi uvicorn numpy psycopg2-binary
python main.py
\`\`\`

### 4. Test the API
Navigate to `http://127.0.0.1:8000/docs` to use the interactive Swagger UI, or make standard GET requests:
* **Company-Wide Query:** `GET /api/salary/average`
* **Department Query:** `GET /api/salary/average?department=Engineering`
