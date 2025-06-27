# Backend Python Service Runbook

This runbook provides guidance for operating, maintaining, and troubleshooting the Backend Python Service.

## Service Overview
The Backend Python Service provides a scalable, maintainable RESTful API using FastAPI. The service:

- Exposes API endpoints for various business functions
- Connects to MariaDB for persistent data storage
- Implements OpenTelemetry for observability
- Follows clean architecture principles for maintainability

## Architecture
The service follows Clean Architecture principles:

- **API Layer**: FastAPI controllers handling HTTP requests
  - Routers organized by version and domain
  - Health check endpoint for service monitoring
- **Service Layer**: Business logic implementation
  - Example services with interface abstractions
- **Repository Layer**: MariaDB interactions using SQLAlchemy
  - Async database operations
  - Connection pooling for performance
- **Schema Layer**: Pydantic models for data validation
- **Configuration**: Environment-based settings using pydantic-settings

## Deployment
The service is deployed with the following components:

- **API Service**: Handles HTTP requests using FastAPI and Gunicorn
- **MariaDB**: Persistent data storage
- **Kubernetes**: Orchestration platform using Helm charts
- **Terraform**: Infrastructure configuration for cloud resources

## Monitoring and Alerting

### Health Checks
The service provides a health endpoint to verify its status:
```
curl --location 'http://<service-url>/health'
```

Expected response:
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

### Logs
Service logs are available with the following query pattern:
```
_sourceCategory="kubernetes/{env}/{country}/backend-python-service"
| json "levelname" as log_level nodrop
| json "message" as message nodrop
| where log_level contains "ERROR"
```

### Dashboards
- [Monitoring Dashboard](https://example.com/dashboard)
- [Service Performance](https://example.com/performance)

### Alerts
- [Service Monitors](https://example.com/monitors)
- [PagerDuty service](https://example.com/pagerduty)

## Common Issues and Resolutions

### High Error Rate
**Symptoms**: Increased error rate observed in logs or dashboard
**Potential Causes**:
- Database connection issues
- Resource constraints
- Invalid request formats

**Resolution Steps**:
1. Check database connection pool metrics
2. Review service logs for specific error types
3. Verify resource allocation in Kubernetes
4. Restart the service if needed using `make restart-app`

### High Latency
**Symptoms**: Increased API response times
**Potential Causes**:
- Database performance issues
- Resource contention
- Increased request volume

**Resolution Steps**:
1. Check database query performance
2. Review Kubernetes resource usage
3. Consider scaling up the service using Kubernetes HPA

### Database Connection Issues
**Symptoms**: Database connectivity errors in logs
**Potential Causes**:
- MariaDB instance down
- Network connectivity issues
- Connection pool exhaustion

**Resolution Steps**:
1. Verify MariaDB instance health
2. Check network connectivity
3. Review connection pool settings
4. Check credentials in service configuration

## Database Operations

### Connection Details
The service connects to MariaDB with the following configuration:
- Pool Size: Configured via `mysql_pool_size` setting
- Max Overflow: Configured via `mysql_max_overflow` setting
- Pool Timeout: Configured via `mysql_pool_timeout` setting
- Pool Recycle: Configured via `mysql_pool_recycle` setting

### Testing Database Locally
To connect to the local MariaDB instance:
```bash
mysql -h 127.0.0.1 -u user -ppassword default
```

Example queries:
```sql
-- Check database status
SHOW STATUS;

-- List tables
SHOW TABLES;

-- Check specific table structure
DESCRIBE example_table;
```

## Local Development

### Running the Service Locally
To run the service locally with Docker:
```bash
# Prepare environment
make prepare

# Build and start the service
make up

# View logs
make logs

# Shut down
make down
```

### Testing
To run the test suite:
```bash
# Run all tests
make all-tests

# Run unit tests only
make unit-tests

# Run integration tests only
make integration-tests
```

## Contact Information
### Primary Contacts
- Roberto García [GitHub](https://github.com/robgarcia-tl) / [Slack](https://talamobile.slack.com/archives/C07SUTN91DH)
- Julio Zebadua [GitHub](https://github.com/jztala) / [Slack](https://talamobile.slack.com/archives/C07SUTN91DH)

### Escalation Path
For urgent issues:
1. Post in [#data-ml-feature-flow-general](https://talamobile.slack.com/archives/C07SUTN91DH)
2. Contact on-call engineer: [roberto.garcia@tala.co](mailto:roberto.garcia@tala.co)
3. Escalate to engineering management if needed