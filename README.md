# MediBook-27

A microservices-based clinic appointment booking and billing system built for **IS434 Service-Oriented Architecture**.

## Team Parameters (`T = 27`)

| Parameter | Value |
| --- | --- |
| Clinic Name | `MediBook-27` |
| Booking Fee (not covered by insurance) | `47.00 EGP` (`20 + 27`) |
| Loyalty Threshold | `3` completed visits (`3 + (27 mod 3)`) |
| Loyalty Discount | `10%` |

## Team

| Member | ID | Owns |
| --- | --- | --- |
| Mahmoud Hesham | 20230602 | `services/patient`, `database/schema.sql` |
| Ahmed Ashraf | 20230002 | `services/doctor` |
| Alaa Tarek | 20230064 | `services/appointment` |
| Yousef Hosni | 20231210 | `services/billing` |
| Mohamed Aladdin | 20230346 | `services/notification`, `postman/` |
| Ahmed Reda | 20230019 | `webapp/` (JSP/Servlet frontend), `README.md` |

## Architecture & Ports

| Service | Tech | Port | Owned Tables |
| --- | --- | --- | --- |
| Web App (UI + API Gateway) | Java JSP + Jakarta Servlets (Tomcat 10.1) | `8080` | — |
| Appointment Service | Python / Flask | `5001` | `appointments` |
| Doctor & Schedule Service | Python / Flask + MySQL | `5002` | `doctors`, `slots` |
| Billing Service | Python / Flask + MySQL | `5003` | `insurance_plans`, `invoices` |
| Patient Service | Python / Flask + MySQL | `5004` | `patients` |
| Notification Service | Python / Flask + MySQL | `5005` | `notification_log` |
| Database | MySQL 8.4 (`clinic_system`) | `3306` | All tables (isolated by service) |

---

## How to Run

### Option 1: Docker Compose (Recommended)

Starts MySQL (auto-initializing `database/schema.sql` and `database/sample_data.sql`), all 5 Flask microservices, and the Tomcat 10.1 JSP/Servlet web app:

```bash
docker compose up --build
```

- Web UI: `http://localhost:8080`
- Health checks: `GET http://localhost:<5001..5005>/health`
- Notification console logs (EMAIL & SMS): `docker compose logs -f notification`
- Stop & reset database volume: `docker compose down -v`

### Option 2: Run Locally (Without Docker)

#### 1. Database (MySQL 8.x)

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p clinic_system < database/sample_data.sql
```

Create the limited database user:

```sql
CREATE USER 'clinic_user'@'localhost' IDENTIFIED BY 'clinic_password';
GRANT SELECT, INSERT, UPDATE ON clinic_system.* TO 'clinic_user'@'localhost';
FLUSH PRIVILEGES;
```

#### 2. Microservices (Flask)

Repeat for each folder in `services/` (`appointment`, `doctor`, `billing`, `patient`, `notification`):

```bash
cd services/<service>
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export SQLALCHEMY_DATABASE_URI="mysql+mysqlconnector://clinic_user:clinic_password@localhost:3306/clinic_system"
python app/app.py
```

#### 3. Webapp (JSP/Servlet on Apache Tomcat 10.x)

```bash
cd webapp
mvn clean package
# Deploy target/medibook-web.war to Apache Tomcat 10.x (port 8080)
```

---

## API & Postman

Import `postman/medibook-27.postman_collection.json` into Postman to test all service endpoints and error cases.

> **Note:** Do not insert patients directly via SQL—register test patients (no insurance, `BASIC`, and `GOLD`) through `POST http://localhost:5004/api/patients/register` so passwords are stored hashed.
