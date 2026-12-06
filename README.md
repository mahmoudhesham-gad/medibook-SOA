# MediBook-T

A microservices-based medical appointment booking system.

## Team

| Member | ID | Owns |
| ------ | -- | ---- |
| Mahmoud Hesham  | 20230602 | `services/patient`, `database/schema.sql` |
| Ahmed Ashraf  | 20230002 | `services/doctor` |
| Alaa Tarek  | 20230064 | `services/appointment` |
| Yousef Hosni  | 20231210 | `services/billing` |
| Mohamed Aladdin  | 20230346 | `services/notification`, `postman/` |
| Ahmed Reda  | 20230019 | `webapp/` (JSP/Servlet frontend), `README.md` |


## How to run

### 1. Database

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p clinic_system < database/sample_data.sql
```

### 2. Microservices (Flask)

Each service is an independent Flask app. Repeat for every folder in `services/`:

```bash
cd services/patient
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py          # default http://localhost:5001
```

Default ports:

| Service       | Port |
| ------------- | ---- |
| patient       | 5001 |
| doctor        | 5002 |
| appointment   | 5003 |
| billing       | 5004 |
| notification  | 5005 |

Connection settings live in each service's `config.py` (overridable via
environment variables).

### 3. Webapp (JSP/Servlet)

```bash
cd webapp
mvn clean package
# deploy target/medibook-web.war to Tomcat 9+
```

## API / Postman

Import `postman/medibook-T.postman_collection.json` into Postman to exercise
every service endpoint.
