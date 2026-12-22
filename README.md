# 🗺️ Geo-Loan UK Predictor

![Python Version](https://img.shields.io/badge/python-3.12-blue)
![Last Commit](https://img.shields.io/github/last-commit/reory/geo-loan-uk-predictor?cacheSeconds=60)
![Repo Size](https://img.shields.io/github/repo-size/reory/geo-loan-uk-predictor?cacheSeconds=60)
![License](https://img.shields.io/badge/License-MIT-green)

![Faker](https://img.shields.io/badge/Faker-Data_Generation-ff69b4?style=flat-square)
![Flet](https://img.shields.io/badge/Flet-UI_Framework-04d9ff?style=flat-square&logo=flutter)
![Folium](https://img.shields.io/badge/Folium-Geospatial-77b829?style=flat-square&logo=leaflet)
![SciPy](https://img.shields.io/badge/SciPy-Mathematics-8caae6?style=flat-square&logo=scipy)
![Pandas](https://img.shields.io/badge/Pandas-Data_Analysis-150458?style=flat-square&logo=pandas)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?style=flat-square&logo=mysql&logoColor=white)

A high-performance Python dashboard for visualising and analysing loan risk across the United Kingdom. This application uses SciPy for statistical risk modeling, Flet for a modern UI, and MySQL for persistent data storage.

---

## 📑 Table of Contents

- [Demo Video](#demo)
- [Why This Project Exists](#-why-this-project-exists)
- [Problems & Solutions](#️-problems--solutions)
- [Key Features](#-key-features)
- [Screenshots](#-screenshots)
- [Project Structure](#-project-structure)
- [Installation & Setup](#️-installation--setup)
- [Database Configuration](#️-database-configuration)
- [Environment Secrets](#-environment-secrets)
- [Populate Sample Data](#-populating-data)
- [How To Run The Application](#-how-to-run-the-application)
- [Tech Stack](#️-tech-stack)
- [Technical Challenges & Solutions](#-technical-challenges--solutions)
- [Testing](#-testing)
- [Roadmap Features](#️-roadmap-features)

---

## Demo

▶️[Watch the demo video](https://github.com/user-attachments/assets/52289964-49f0-4b4e-bd56-167a92ab4118)

---

## 🧠 Why This Project Exists

This project demonstrates how borrower risk data can be analysed, scored, and visualised geographically across the UK. It combines database management, statistical modelling, interactive mapping, and modern Python UI development into a single application.

---

## 🕵🏼‍♀️ Problems & Solutions

- **Problem:** Large borrower datasets are difficult to analyse quickly.  
  **Solution:** Interactive dashboards provide a clear visual overview.

- **Problem:** Regional lending risks can be hard to identify.  
  **Solution:** Geospatial mapping highlights risk concentrations across the UK.

- **Problem:** Manual risk assessments can be inconsistent.  
  **Solution:** Statistical scoring provides a standardised approach.

- **Problem:** Borrower information can be scattered across systems.  
  **Solution:** Centralised storage enables faster reporting and analysis.

---

## 🚀 Key Features

Nationwide Risk Mapping: Interactive Heatmaps generated with Folium.

Statistical Analysis: Real-time Z-score and DTI (Debt-to-Income) calculations.

Full-Stack CRUD: Add, Delete, and Update borrowers with a safety-first UI.

Secure Architecture: Environment-based credential management.

---

<details>
  <summary>🧮 How the Geo-Loan Engine Works</summary>

The risk engine uses a Three-Step Statistical Pipeline:

HOW THE SciPy MATH WORKS:
* LEVEL THE FIELD: Credit scores (700) and Debt ratios (0.3) are different sizes. 
We use Z-Scores to turn them into 'distance from average' so we can compare them fairly.
* THE SCORE: Risk = (High Debt) - (Good Credit) - (Work Experience).
* THE SQUASH: The result could be any number. We use a 'Sigmoid' function to 
squish that number into a simple 0 to 1 scale (0% to 100% risk).
* THE GRADE: Scores are labeled: 'Safe', 'Caution', or 'High Risk'.

</details>

---

## 📸 Screenshots

- Screenshot of the dashboard interface
![](screenshots/dashboard1.png)

- Screenshot of adding a new borrower
![](screenshots/dashboard2.png)

- screenshot of adding a new borrower
![](screenshots/dashboard3.png)

- screenshot of new applications entered
![](screenshots/dashboard4.png)

- screenshot of the database details
![](screenshots/MySQL_db.png)

- Interactive Risk Map

Filter UK borrowers by risk category (High Risk, Caution, or Safe) using interactive map controls.
![Interactive risk filtering](screenshots/map1.png)

- Borrower Risk Details

Click any map marker to view a borrower's financial risk profile.

![Borrower Risk Details](screenshots/map2.png)

- **Risk Grade:** Overall classification (Safe, Caution, High Risk).
- **Risk Score:** Model-generated risk indicator (0–100).
- **Loan Amount:** Amount borrowed in GBP (£).
- **Credit Score:** Borrower's creditworthiness indicator.
- **Debt-to-Income:** Debt relative to income (e.g., 0.68 = 68%).
- **Outcode:** UK postcode area used for geographical mapping.

</details>

---

## 📂 Project Structure

```plaintext
├── main.py                 # App entry point & UI Logic
├── run_seeder.py           # IMPORTANT: Database Populater  
├── .env                    # Private credentials (ignored by Git)
├── .gitignore             
├── pyproject.toml          # Project dependencies
├── database/
│   ├── connection.py       # Secure MySQL handshake
│   └── queries.py          # SQL CRUD operations
├── models/
│   └── predictor.py        # SciPy Risk Engine
└── ui/
|    ├── app_layout.py      # Flet UI Components
|    └── map_generator.py   # Folium Map Logic
│
└── tests/                  # Pytest suite
    ├── conftest.py
    ├── test_database.py
    └── test_predictor.py
```

---

## 🛠️ Installation & Setup

### Prerequisites

Python 3.12+
MySQL Server (Running locally or hosted)
uv

### Clone the Repository

```bash
git clone https://github.com/reory/geo-loan-uk-predictor.git
cd geo-loan-uk-predictor
```

### Virtual Environment (Recommended)

```Bash
uv sync
```

---

## 🗄️ Database Configuration

This project requires a MySQL database.

The repository already includes a complete schema file:

```text
database/schema.sql
```

Run this script using your preferred MySQL client before launching the application.

The schema will automatically create:

- `geoloan_db`
- `uk_regions`
- `loans`
- Required relationships and constraints

Example:

```sql
SOURCE database/schema.sql;
```

Once the schema has been created, configure your database credentials in the `.env` file and seed the database with sample borrower data.

### 🔐 Environment Secrets

Create a file named .env in the root directory and add your credentials:

```sql
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=geoloan_db
```

### 📊 Populating Data

Once your database table is created and your .env is configured, you must 
populate the system with synthetic UK borrower data.

**Note:** To reset your data at any time, run TRUNCATE TABLE loans; in your 
MySQL terminal before running the seeder again.

```Bash
uv run python run_seeder.py
```
"After running the seeder, 
your console will confirm 'Successfully inserted 500 records'."

---

## 🚦 How To Run The Application

Ensure your MySQL server is active.
Run the boot sequence:

```Bash
uv run python main.py
```
Click "Generate Interactive Risk Map" to process the data and open the interactive map.

---

## 🛠️ Tech Stack

- **Faker:** * Purpose: A library for generating synthetic data (fake names, addresses, emails).

Usage: Used in your run_seeder.py to create 500 realistic borrower records instantly so you didn't have to type them in manually.

- **Flet:** * Purpose: A framework that brings Google's Flutter UI to Python.

Usage: This is your Frontend. It handles the window, the buttons, the input forms, and the "Dark Mode" dashboard you see on your screen.

- **Folium:** * Purpose: A library that creates interactive maps using Leaflet.js.

Usage: It takes the coordinates (Latitude/Longitude) and generates that HTML map with the colored dots for your risk zones.

- **SciPy:** * Purpose: A scientific library for complex mathematical algorithms.

Usage: You used it to calculate Z-Scores. It compares a borrower's debt against the average of the whole group to determine if they are "High Risk" or "Safe."

- **Pandas:** * Purpose: The "Swiss Army Knife" of data manipulation.

Usage: It acts as a bridge. It pulls data from MySQL, cleans it up, and passes it to Folium and SciPy in a neat table format (a "DataFrame").

- **MySQL:** * Purpose: A Relational Database Management System (RDBMS).

Usage: Your Persistent Storage. It ensures that if you close the app, your 500 borrowers aren't deleted—they are saved safely in a local database.

---

## 🧠 Technical Challenges & Solutions

<details>
    <summary>click here</summary>

* Geospatial Data Integrity: * Challenge: Standardising messy UK Postcode data for mapping.

* Solution: Implemented a Regular Expression (Regex) validation layer to extract 
"Outcodes," ensuring 100% compatibility with the Folium map engine.

* Statistical Modeling: * Challenge: Creating a dynamic risk rating from static borrower data.

* Solution: Leveraged SciPy's Z-Score functions to normalise multi-variable inputs (DTI, Credit Score), creating a weighted risk algorithm.

* Security & Scalability: * Challenge: Protecting sensitive database credentials in a public repository.

* Solution: Architected a Decoupled Configuration using .env files and python-dotenv, keeping secrets out of Version Control (Git).

* Database Performance: * Challenge: Handling high-volume database inserts without UI lag.

* Solution: Built a modular CRUD backend in MySQL and integrated it with an asynchronous Flet frontend for a smooth user experience.

</details>

---

## 🧪 Testing

- Run the testing suite:

```Bash
uv run pytest
```

---

## 🛣️ Roadmap Features

- [x] Advanced filtering for borrower records by risk grade, loan amount, and UK region.
- [x] Interactive map controls with clustering, and risk-layer toggles.
- [x] Risk threshold proximity indicator: Show how close a borrower's model risk score is to the next risk category (Safe → Caution → High Risk).
- [ ] Export borrower and risk analysis data to CSV for external reporting.
- [ ] Historical risk snapshots to compare portfolio changes over time.
- [ ] Borrower search functionality for quickly locating individual records.

---

* **Built by Roy Peters** [![LinkedIn](https://img.shields.io/badge/LinkedIn-Roy%20Peters-blue?logo=linkedin)](https://www.linkedin.com/in/roy-p-74980b382/)