# NoSQL MongoDB - Fraud Detection Testing Framework

A production-grade test automation framework for fraud detection systems using MongoDB, implementing enterprise patterns and best practices.

## Features

- **Data-Driven Testing**: Tests verify against a static `expected_data.json` source of truth
- **Enterprise Logging**: Dual output (console + rotating file logs)
- **Environment Configuration**: Support for local/dev/qa via environment variables
- **CI/CD Ready**: Includes Jenkinsfile for automated pipeline execution
- **Docker-based**: Fully containerized MongoDB setup with Mongo Express UI

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.14+
- pip

### Setup

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Start Infrastructure**
```bash
docker-compose up -d
```

3. **Load Test Data**
```bash
python3 scripts/load_test_data.py
```

4. **Run Tests**
```bash
pytest tests/ -v
```

## Project Structure

```
nosql-mongo-db/
├── docker-compose.yml          # MongoDB + Mongo Express
├── Jenkinsfile                 # CI/CD pipeline
├── requirements.txt            # Python dependencies
├── scripts/
│   └── load_test_data.py      # Database initialization
├── tests/
│   ├── conftest.py            # Pytest fixtures
│   ├── test_transactions.py   # Test suite
│   ├── data/
│   │   └── expected_data.json # Source of truth (30 records)
│   └── support/
│       ├── config.py          # Environment configuration
│       ├── helpers.py         # Test utilities
│       └── logger.py          # Logging setup
└── reports/                   # Test execution reports
```

## Configuration

Set environment variables to switch between environments:

```bash
export TEST_ENV=local   # local (default) | dev | qa
export MONGO_URI="mongodb://admin:password@localhost:27017/"
```

## Test Reports

- **JUnit XML**: `reports/results.xml`
- **HTML Report**: `reports/report.html`
- **Execution Logs**: `test_execution.log`

## MongoDB UI Access

Mongo Express is available at: [http://localhost:8081](http://localhost:8081)

## Architecture

This framework implements the **Repository Pattern** for clean separation between test logic and database interactions, ensuring maintainability and testability.

### Key Design Decisions

1. **Pre-loaded Data**: Tests verify against existing DB state (mimics production)
2. **Deep Equality Assertions**: All key-value pairs are validated
3. **Class-based Tests**: Organized using `TestFraudDetection` class for better structure
4. **Deterministic Data**: 30 records with known fraud cases for reliable assertions

## Contributing

Tests must pass locally before pushing:

```bash
pytest tests/ -v && echo "✅ Ready to push"
```
