# School Management System

This project uses a containerized Node.js environment for the frontend development, a containerized oracle database, and flask for backend.

## Prerequisites for my MacOS/linux (adappt this for your windows machine)

- Docker for macos/linux
- Python 3.8+ (for backend)

## Setup

### Frontend Development (using Docker for Node.js)

1. **Install Dependencies**:
   ```bash
   ./node-docker.sh npm install
   ```

2. **Run Development Server**:
   ```bash
   ./node-docker.sh npm run dev
   ```
   The frontend will be available at http://localhost:5173

3. **Other npm Commands**:
   ```bash
   # Run tests
   ./node-docker.sh npm test
   
   # Build for production
   ./node-docker.sh npm run build
   
   # Run any npm command
   ./node-docker.sh npx some-package
   ```

### Backend Development

1. **Set up Python Virtual Environment**:
   ```bash
   cd backend
   python -m venv venv
   Am using MacOS so i use source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the Backend**:
   ```bash
   python run.py
   ```
   The API will be available at http://localhost:5000/api/v1/specific_end_point_here

## Project Structure

- `/frontend` - Frontend React application
- `/backend` - Python Flask backend
- `node-docker.sh` - Helper script to run Node.js commands in Docker

## Development Workflow

1. Start the backend server in one terminal:
   ```bash
   cd backend
   python run.py
   ```

2. In another terminal, start the frontend development server:
   ```bash
   ./node-docker.sh npm run dev
   ```

3. Access the application at http://localhost:5173
4. if you aready have node setup erfectly on your achine, you can skip the docker stuff. i used docker to circumvent depoendency hell on my MacBook.
