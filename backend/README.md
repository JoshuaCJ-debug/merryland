# School Management System

System analysis and design implementation for our group classwork.

## Contributors
- Agaba Joshua
- Cash Frank
- Sam Gatabaazi

## Development Setup

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- pip (Python package manager)

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd system_analysis
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   - a single .env file is used for both development and testing
   - the cnfig.py loads specific values from the comprehensive env file
   - for example, the database configuration is loaded from the .env file by the config.py and passed to files that need it.
## Testing

### Setting Up Test Database

1. Make sure you have MySQL server running

2. Run the test database setup script:
   ```bash
   python scripts/setup_test_db.py
   ```
   This will create a test database and user with appropriate permissions.

### Running Tests

1. Run all tests:
   ```bash
   pytest
   ```

2. Run tests with coverage report:
   ```bash
   pytest --cov=app tests/
   ```

3. Run a specific test file:
   ```bash
   pytest tests/unit/test_authorization.py -v
   ```

### Test Database Management

- The test database is automatically reset before each test run
- Test database name: `test_school_system` (configurable in `.env.test`)
- Test database user: `test_user` (configurable in `.env.test`)

## Development Guidelines

- Follow PEP 8 style guide
- Write tests for new features
- Use meaningful commit messages
- Create feature branches for new work

## License

[License Here]
