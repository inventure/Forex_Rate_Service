# Building and Running the Project

This document provides instructions on how to build, run, and develop the backend Python skeleton project.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Environment Setup](#environment-setup)
- [Local Development](#local-development)
- [Docker Setup](#docker-setup)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.9+
- Docker and Docker Compose
- Make
- Pre-commit hooks
- JFrog credentials (for accessing private packages)

## Environment Setup

### Setting Up Python Environment

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd backend_python_skeleton
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-test.txt  # For development/testing
   ```

### Configuration

1. Create your environment file:
   ```bash
   make prepare
   ```
   This will copy `.env.example` to `.env`. Edit this file to set your environment-specific variables.

2. Set up pre-commit hooks:
   ```bash
   pre-commit install
   ```

## Local Development

### Running the Application Locally

To run the application without Docker:

1. Ensure your Python environment is activated
2. Run the application using uvicorn:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
   ```

The `--reload` flag enables auto-reloading when code changes are detected.

### API Documentation

Once the application is running, you can access:
- OpenAPI documentation: http://localhost:8080/docs
- ReDoc alternative documentation: http://localhost:8080/redoc

## Docker Setup

### Building and Running with Docker

The project includes Docker configuration for easy setup and deployment:

1. Build the Docker image:
   ```bash
   make build
   ```

2. Start the containers:
   ```bash
   make up
   ```

3. View logs:
   ```bash
   make logs
   ```

4. Stop and remove containers:
   ```bash
   make down
   ```

5. Restart just the application container:
   ```bash
   make restart-app
   ```

### Docker Compose Configuration

The `docker-compose.yaml` file defines the following services:
- `app`: The FastAPI application
- `mariadb`: A MariaDB database instance 

The application connects to the database automatically within the Docker network.

## Testing

### Running Tests

The project uses pytest for testing:

1. Run all tests:
   ```bash
   make all-tests
   ```

2. Run only unit tests:
   ```bash
   make unit-tests
   ```

3. Run only integration tests:
   ```bash
   make integration-tests
   ```

All test commands include code coverage reports.

## Deployment

### Building for Production

The project includes a multi-stage Dockerfile that creates an optimized production image.

For production deployment:
1. Make sure your `.env` file contains production-appropriate settings
2. Build the production Docker image:
   ```bash
   docker build -t backend-service --build-arg JFROG_USERNAME=your_username --build-arg JFROG_PASSWORD=your_password .
   ```

### Helm and Terraform Deployment

The project includes configurations for Kubernetes and infrastructure deployment:

- Helm charts: Located in the `helm/mx` directory
- Terraform configurations: Located in the `terraform/mx` directory

For specific deployment instructions, refer to the documentation in these directories.

## Troubleshooting

### Common Issues

1. **JFrog Authentication Issues**
   
   Make sure your JFrog credentials are correctly configured in `~/.ivy2/.credentials` or provided as build arguments.

2. **Database Connection Issues**
   
   When using Docker, verify the database service is running:
   ```bash
   docker ps | grep mariadb
   ```

3. **Port Already in Use**
   
   If port 8080 is already in use, you can modify the port mapping in `docker-compose.yaml` or use a different port when running with uvicorn.

4. **Missing Dependencies**
   
   If you encounter missing package errors, ensure you've installed both requirements files:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-test.txt
   ```

---

## Additional Resources

- [Contributing Guidelines](CONTRIBUTING.md)
- [Runbook](RUNBOOK.md)

For additional help or questions about building and running this project, please contact the [project maintainers](./CONTRIBUTING.md#maintainers).
