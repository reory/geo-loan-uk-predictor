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

### Create a Virtual Environment

#### Windows

```bash
python -m venv venv
venv\Scripts\Activate.ps1
```

#### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄️ Database Setup

This project requires a MySQL database.

### Create the Loans Table

Run the schema provided in the README to create the required table.

### Configure Environment Variables

Create a `.env` file in the project root:

```text
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=geoloan_db
```

### Seed Test Data

Generate synthetic borrower records:

```bash
python run_seeder.py
```

This populates the database with realistic UK borrower data for testing and analysis.

---

## 🚀 Running the Application

Start the application:

```bash
python main.py
```

Then launch the analysis workflow from the dashboard interface.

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

## 🧪 Testing

Before submitting a pull request, please ensure:

```bash
python -m pytest
```

runs successfully.

### Coverage

```bash
python -m pytest --cov=models --cov=database --cov-report=html
```

Contributors are encouraged to add tests for:

- Risk calculations
- Database operations
- Seeder logic
- Mapping utilities
- New roadmap features

---

## 📸 UI Changes

If your contribution modifies dashboards, maps, forms, or visualisations, please include screenshots in your pull request.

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

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.