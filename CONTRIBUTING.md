# 🤝 Contributing to Geo-Loan UK Predictor

Thank you for your interest in contributing.

Geo-Loan UK Predictor is a geospatial loan-risk analytics platform built with Python, Flet, Folium, SciPy, Pandas, and MySQL. Contributions that improve usability, reliability, statistical modelling, geospatial analysis, testing, and documentation are always welcome.

---

## ⚒️ Getting Started

### Clone the Repository

```bash
git clone https://github.com/reory/geo-loan-uk-predictor.git
cd geo-loan-uk-predictor
```

### Install Dependencies

```bash
uv sync
```

---

## 🗄️ Database Setup

This project requires a MySQL database.

### Create the Database

The repository includes a complete schema file:

```text
database/schema.sql
```

Run this script using your preferred MySQL client.

The schema creates:

- `geoloan_db`
- `uk_regions`
- `loans`
- Required relationships and constraints

Example:

```sql
SOURCE database/schema.sql;
```

### Configure Environment Variables

Create a `.env` file in the project root:

```text
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=geoloan_db
```

### Seed Test Data

Populate the database with synthetic borrower data:

```bash
uv run python run_seeder.py
```

---

## 🚀 Running the Application

Launch the dashboard:

```bash
uv run python main.py
```

Then use the dashboard controls to generate analysis and interactive risk maps.

---

## 🧪 Testing

Before submitting a pull request, ensure the project checks pass:

```bash
# Run tests
uv run pytest

# Run test coverage
uv run pytest --cov

# Lint code
uv run ruff check .

# Static type checking
uvx ty check
```

Contributors are encouraged to add tests for:

- Risk calculations
- Database operations
- Seeder logic
- Mapping utilities
- New roadmap features

---

## 🧩 Contribution Guidelines

Please keep contributions:

- Small and focused
- Well documented
- Consistent with the existing architecture
- Backed by tests where practical
- Aligned with the project's analytics goals

### ✅ Good Contributions

- Bug fixes
- New tests
- Documentation improvements
- Risk modelling improvements
- Geospatial visualisation enhancements
- UI improvements
- Roadmap features

### ❌ Please Avoid

- Large unrelated changes in a single pull request
- Unnecessary dependencies
- Breaking existing functionality
- Major architectural refactors without discussion

---

## 👨🏽‍💻 Development Notes

### Risk Engine

Changes affecting:

- Risk scores
- Z-score calculations
- DTI calculations
- Risk grading

should be tested carefully to ensure analytical consistency.

### Mapping

When modifying the Folium mapping layer:

- Verify postcode handling
- Verify coordinate accuracy
- Confirm markers render correctly
- Ensure map generation remains responsive

### Database Layer

Changes affecting CRUD operations should preserve compatibility with the existing database schema.

---

## 🛣️ Roadmap Areas

Contributions are especially welcome in:

- Advanced Borrower Filtering
- Interactive Map Controls
- Heatmaps and Marker Clustering
- CSV Export Functionality
- Historical Risk Snapshots
- Borrower Search Features
- Rust-Based Risk Engine Optimisations

---

## 📸 UI Changes

If your contribution modifies dashboards, maps, forms, or visualisations, please include screenshots where practical.

---

- Happy Coding 😊