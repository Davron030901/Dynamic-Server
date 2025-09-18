# Dynamic Server Management System

A production-ready server monitoring and change tracking system built with FastAPI, PostgreSQL, Docker, and Ansible. This system automatically collects server information via SSH, tracks all changes, and provides comprehensive REST APIs for server management.

## 🏗️ Architecture

```
┌─────────────────────────┐    SSH Key Auth    ┌─────────────────────────┐
│      Main Server        │◄─────────────────►│     Ubuntu VM           │
│   (Monitoring Host)     │                    │   (Monitored Server)    │
│                         │                    │                         │
│  ┌─────────────────────┐│                    │ ┌─────────────────────┐ │
│  │    FastAPI Server   ││   Real-time        │ │ Services Running:   │ │
│  │    (Port 8000)      ││   Monitoring       │ │ - SSH (22)          │ │
│  │                     ││                    │ │ - PostgreSQL (5432) │ │
│  │ • Server CRUD       ││                    │ │ - HTTP (80)         │ │
│  │ • Change Tracking   ││                    │ │ - Redis (6379)      │ │
│  │ • Status Updates    ││                    │ │ - DNS (53)          │ │
│  └─────────────────────┘│                    │ │ - Custom Apps       │ │
│                         │                    │ └─────────────────────┘ │
│  ┌─────────────────────┐│                    └─────────────────────────┘
│  │   PostgreSQL DB     ││
│  │   (Port 5432)       ││    ┌─────────────────────────┐
│  │                     ││    │     Change Tracking     │
│  │ • servers table     ││    │                         │
│  │ • change_logs table ││    │ ┌─────────────────────┐ │
│  └─────────────────────┘│    │ │   Every 5 minutes:  │ │
│                         │    │ │                     │ │
│  ┌─────────────────────┐│    │ │ 1. SSH to servers   │ │
│  │ Monitoring Scripts  ││    │ │ 2. Collect info     │ │
│  │                     ││    │ │ 3. Compare changes  │ │
│  │ • collect_server_   ││    │ │ 4. Update database  │ │
│  │   info.py           ││    │ │ 5. Log changes      │ │
│  │ • Cron job (*/5min) ││    │ └─────────────────────┘ │
│  │ • YAML generators   ││    └─────────────────────────┘
│  └─────────────────────┘│
└─────────────────────────┘
```

## 🚀 New Features

### 🔄 **Real-time Change Tracking**
- **Automatic monitoring** via SSH every 5 minutes
- **Change detection** for services, ports, system resources
- **Detailed change logs** with old/new data comparison
- **Status tracking** (pending → applied → failed)

### 📊 **Advanced Monitoring**
- **Service discovery** - automatic port and service detection
- **System metrics** - CPU, memory, disk, uptime, load average
- **Network monitoring** - IP changes, interface status
- **Performance tracking** - response times, availability

### 🔧 **YAML Generation & Ansible Integration**
- **Automatic inventory** generation from database
- **Dynamic playbooks** based on detected services
- **Change-driven updates** - update configs only when needed
- **Backup & versioning** of configuration files

### 🌐 **Enhanced REST API**
- **Change management endpoints** (`/changes/*`)
- **Pending changes tracking** (`/changes/pending`)
- **Status updates** (`/changes/{id}/status`)
- **Comprehensive server CRUD** with validation

## 📋 Requirements

- Ubuntu 22.04+ (for main server)
- Docker & Docker Compose
- Python 3.10+
- SSH key authentication setup
- Network access to monitored servers

## 🛠️ Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository_url>
cd dynamic_server

# Copy environment configuration
cp .env.example .env
```

### 2. Start the Services

```bash
# Build and start all services (PostgreSQL + FastAPI)
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f fastapi
```

### 3. Setup SSH Keys

```bash
# Generate SSH key if not exists
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# Copy public key to target servers
ssh-copy-id ubuntu@172.20.10.4

# Test SSH connection
ssh ubuntu@172.20.10.4 "echo 'SSH connection successful'"
```

### 4. Configure Monitoring

```bash
# Install Python dependencies for monitoring
pip3 install requests

# Test server information collection
python3 collect_server_info.py

# Setup automatic monitoring (every 5 minutes)
crontab -e
# Add line: */5 * * * * /home/davron/Desktop/dynamic_server/monitor_servers.sh
```

### 5. Setup YAML Management

```bash
# Install YAML processing library
pip3 install PyYAML

# Process pending changes and update YAML files
python3 update_yaml_from_changes.py

# Test Ansible connectivity
cd ansible
ansible ubuntu-vm -i inventory.ini -m ping
```

```

## 🌐 API Endpoints

### Server Management
- `GET /` - Root endpoint with API information
- `GET /health` - Health check
- `GET /servers` - List all servers with pagination
- `POST /servers` - Create a new server
- `GET /servers/{id}` - Get server by ID
- `PUT /servers/{id}` - Update server information
- `DELETE /servers/{id}` - Delete server

### Change Tracking
- `GET /changes` - List all change logs
- `GET /changes/pending` - Get pending changes (not yet applied)
- `GET /changes/{id}` - Get specific change log
- `PUT /changes/{id}/status` - Update change status (pending/applied/failed)

## 📊 Usage Examples

### 1. Server Management

```bash
# List all servers
curl http://localhost:8000/servers

# Add a new server
curl -X POST http://localhost:8000/servers \
  -H "Content-Type: application/json" \
  -d '{
    "hostname": "web-server-01",
    "ip_address": "192.168.1.100",
    "username": "ubuntu",
    "endpoints": ["ssh:22", "http:80", "https:443"]
  }'

# Update server information
curl -X PUT http://localhost:8000/servers/1 \
  -H "Content-Type: application/json" \
  -d '{
    "hostname": "web-server-01-updated",
    "ip_address": "192.168.1.100",
    "username": "ubuntu", 
    "endpoints": ["ssh:22", "http:80", "https:443", "mysql:3306"]
  }'
```

### 2. Change Tracking

```bash
# View all pending changes
curl http://localhost:8000/changes/pending

# Mark a change as applied
curl -X PUT http://localhost:8000/changes/1/status \
  -H "Content-Type: application/json" \
  -d '{"applied_to_ansible": "applied"}'

# View change history
curl http://localhost:8000/changes
```

### 3. Automated Monitoring

The system automatically:
1. **Monitors servers** every 5 minutes via SSH
2. **Detects changes** in services, ports, and system status
3. **Creates change logs** automatically
4. **Updates server information** in real-time

```bash
# View monitoring logs
tail -f logs/server_monitor_$(date +%Y%m%d).log

# Manual monitoring run
python3 collect_server_info.py

# Test comprehensive SSH functionality  
python3 test_ssh_comprehensive.py
```

The services are available at:
- **FastAPI API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432 (via Docker)

### Verify Installation

```bash
# Check API health
curl http://localhost:8000/health

# View available endpoints
curl http://localhost:8000/

# Test server monitoring
python3 collect_server_info.py
```

## 🗂️ Project Structure

```
dynamic_server/
├── app/                          # FastAPI application
│   ├── __init__.py
│   ├── main.py                   # FastAPI app and routes
│   ├── models.py                 # SQLAlchemy models
│   ├── schemas.py                # Pydantic validation schemas
│   ├── crud.py                   # Database operations
│   └── database.py               # Database connection
├── alembic/                      # Database migrations
│   ├── versions/
│   │   ├── 0001_initial_migration.py
│   │   └── 0002_add_change_logs.py
│   └── env.py
├── ansible/                      # Ansible configuration
│   ├── inventory.ini             # Server inventory (auto-generated)
│   ├── update_services.yml       # Service management playbook
│   ├── ansible.cfg               # Ansible configuration
│   └── get_info.yml              # Information gathering playbook
├── logs/                         # Monitoring logs
├── monitoring scripts/           # Server monitoring tools
│   ├── collect_server_info.py    # Main monitoring script
│   ├── monitor_servers.sh        # Cron job wrapper
│   ├── test_ssh_comprehensive.py # SSH testing suite
│   └── update_yaml_from_changes.py # YAML generation tool
├── docker-compose.yml            # Service orchestration
├── Dockerfile                    # FastAPI container
├── requirements.txt              # Python dependencies
├── alembic.ini                   # Alembic configuration
├── start.sh                      # Container startup script
└── README.md                     # This file
```

## 🔧 Configuration

### Database Configuration

```yaml
# docker-compose.yml - PostgreSQL settings
postgres:
  image: postgres:15
  environment:
    POSTGRES_DB: dynamic_server
    POSTGRES_USER: postgres
    POSTGRES_PASSWORD: postgres
  ports:
    - "5433:5432"  # External port mapping
```

### Monitoring Configuration

```python
# collect_server_info.py - Server list
servers_to_check = [
    {"host": "172.20.10.4", "username": "ubuntu"},
    {"host": "192.168.1.100", "username": "ubuntu"},
    # Add more servers as needed
]
```

### SSH Configuration

```bash
# ~/.ssh/config - SSH key setup
Host ubuntu-vm
    HostName 172.20.10.4
    User ubuntu
    IdentityFile ~/.ssh/id_rsa
    StrictHostKeyChecking no
```

## 📈 Monitoring & Logging

### Automatic Monitoring
- **Cron job** runs every 5 minutes
- **SSH-based** data collection
- **Change detection** with detailed logging
- **Performance metrics** tracking

### Log Files
```bash
# Monitoring logs
tail -f logs/server_monitor_$(date +%Y%m%d).log

# FastAPI logs
docker-compose logs -f fastapi

# PostgreSQL logs  
docker-compose logs -f postgres
```

### Database Monitoring
```sql
-- View recent changes
SELECT * FROM change_logs ORDER BY created_at DESC LIMIT 10;

-- Check server status
SELECT hostname, ip_address, last_updated FROM servers;

-- Pending changes count
SELECT COUNT(*) FROM change_logs WHERE applied_to_ansible = 'pending';
```

## 🔄 Workflow Examples

### Adding a New Server

1. **SSH Setup**
```bash
# Setup SSH key access
ssh-copy-id ubuntu@192.168.1.200

# Test connection
ssh ubuntu@192.168.1.200 "echo 'Connection successful'"
```

2. **Add to Monitoring**
```python
# Edit collect_server_info.py
servers_to_check = [
    {"host": "172.20.10.4", "username": "ubuntu"},
    {"host": "192.168.1.200", "username": "ubuntu"},  # New server
]
```

3. **API Registration**
```bash
# Register via API
curl -X POST http://localhost:8000/servers \
  -H "Content-Type: application/json" \
  -d '{
    "hostname": "new-web-server",
    "ip_address": "192.168.1.200", 
    "username": "ubuntu",
    "endpoints": ["ssh:22"]
  }'
```

### Processing Changes

1. **View Pending Changes**
```bash
curl http://localhost:8000/changes/pending | python3 -m json.tool
```

2. **Update YAML Files**
```bash
python3 update_yaml_from_changes.py
```

3. **Apply with Ansible**
```bash
cd ansible
ansible-playbook -i inventory.ini update_services.yml --check
ansible-playbook -i inventory.ini update_services.yml
```

4. **Mark as Applied**
```bash
curl -X PUT http://localhost:8000/changes/1/status \
  -H "Content-Type: application/json" \
  -d '{"applied_to_ansible": "applied"}'
```

## 🚀 Advanced Features

### Service Discovery
The system automatically detects:
- **Web servers** (nginx, apache, node.js)
- **Databases** (postgresql, mysql, redis, mongodb)
- **Application servers** (custom ports and services)
- **System services** (ssh, dns, dhcp, ntp)

### Change Detection
Monitors changes in:
- **Service status** (started/stopped)
- **Port availability** (new/closed ports)
- **System resources** (CPU, memory, disk)
- **Network configuration** (IP addresses, interfaces)
- **Software installation** (new packages/applications)

### YAML Generation
Automatically generates:
- **Ansible inventory** from server database
- **Service-specific playbooks** based on detected services  
- **Configuration templates** for different server types
- **Backup files** with timestamps

## 🐛 Troubleshooting

### Common Issues

1. **SSH Connection Failed**
```bash
# Check SSH key permissions
chmod 600 ~/.ssh/id_rsa
chmod 644 ~/.ssh/id_rsa.pub

# Test SSH manually
ssh -vvv ubuntu@172.20.10.4
```

2. **Docker Container Issues**
```bash
# Restart services
docker-compose down && docker-compose up -d

# Check container logs
docker-compose logs fastapi
docker-compose logs postgres

# Enter container for debugging
docker-compose exec fastapi bash
```

3. **Database Connection Issues**
```bash
# Check database status
docker-compose exec postgres psql -U postgres -d dynamic_server -c "\dt"

# Reset database (if needed)
docker-compose down -v
docker-compose up -d
```

4. **Monitoring Not Working**
```bash
# Check cron job
crontab -l

# Test monitoring script manually
python3 collect_server_info.py

# Check log files
ls -la logs/
tail -f logs/server_monitor_$(date +%Y%m%d).log
```

5. **API Errors**
```bash
# Check API health
curl http://localhost:8000/health

# View API documentation
open http://localhost:8000/docs

# Check FastAPI logs
docker-compose logs -f fastapi
```

### 4. Configure Child Servers

Edit the Ansible inventory file to add your child servers:

```bash
# Edit inventory with your server details
nano ansible/inventory.ini
```

Example inventory configuration:
```ini
[child_servers]
ubuntu-vm ansible_host=172.20.10.4 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa
web-server ansible_host=192.168.1.100 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa
db-server ansible_host=192.168.1.101 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa

[webservers]
web-server

[databases]  
db-server

[monitoring]
ubuntu-vm
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check `/docs` endpoint when API is running
- **Issues**: Report bugs via GitHub issues
- **Wiki**: See project wiki for detailed guides
- **API Documentation**: http://localhost:8000/docs (when running)

## 📊 System Status

Current system includes:
- ✅ **FastAPI Server** - REST API with change tracking
- ✅ **PostgreSQL Database** - Server and change log storage  
- ✅ **SSH Monitoring** - Automatic server information collection
- ✅ **Change Detection** - Real-time service and port monitoring
- ✅ **YAML Generation** - Ansible inventory and playbook creation
- ✅ **Cron Automation** - Scheduled monitoring every 5 minutes
- ✅ **Comprehensive Testing** - SSH, API, and integration tests

## 🎯 Roadmap

- [ ] **Web Dashboard** - Real-time monitoring interface
- [ ] **Alert System** - Email/Slack notifications for critical changes
- [ ] **Multi-tenancy** - Support for multiple organizations
- [ ] **Plugin System** - Custom monitoring modules
- [ ] **Performance Analytics** - Historical performance tracking
- [ ] **Configuration Management** - Centralized config deployment
- [ ] **Security Scanning** - Automated vulnerability checks
- [ ] **Container Monitoring** - Docker/Kubernetes integration

---

**Built with ❤️ using FastAPI, PostgreSQL, Docker, and Ansible**
```ini
[child_servers]
web-server ansible_host=172.20.10.4 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa
db-server ansible_host=172.20.10.5 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa
api-server ansible_host=172.20.10.6 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa
```

### 5. Run Ansible Data Collection

```bash
# Navigate to ansible directory
cd ansible

# Test connectivity to all servers
ansible all -i inventory.ini -m ping

# Run the server information collection playbook
ansible-playbook -i inventory.ini get_info.yml

# Run with verbose output for debugging
ansible-playbook -i inventory.ini get_info.yml -v
```

### 6. Verify Data Collection

```bash
# Check collected server data via API
curl http://localhost:8000/servers

# Get specific server information
curl http://localhost:8000/servers/1

# Check with pretty formatting
curl -s http://localhost:8000/servers | python3 -m json.tool
```

## 📖 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information and status |
| GET | `/health` | Health check endpoint |
| GET | `/servers` | Get all servers (with pagination) |
| GET | `/servers/{id}` | Get specific server by ID |
| POST | `/servers` | Create new server |
| PUT | `/servers/{id}` | Update server information |
| DELETE | `/servers/{id}` | Delete server |

### Example API Usage

#### Get All Servers
```bash
curl -X GET "http://localhost:8000/servers" \
     -H "Content-Type: application/json"
```

#### Create New Server
```bash
curl -X POST "http://localhost:8000/servers" \
     -H "Content-Type: application/json" \
     -d '{
       "hostname": "test-server",
       "ip_address": "192.168.1.100",
       "username": "ubuntu",
       "endpoints": ["ssh:22", "http:80"]
     }'
```

#### Update Server
```bash
curl -X PUT "http://localhost:8000/servers/1" \
     -H "Content-Type: application/json" \
     -d '{
       "endpoints": ["ssh:22", "http:80", "https:443"]
     }'
```

### Interactive API Documentation

Visit http://localhost:8000/docs for Swagger UI documentation where you can:
- View all endpoints and schemas
- Test API calls directly from the browser
- See request/response examples
- Download OpenAPI specification

## 🗄️ Database Schema

### `servers` Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer (PK) | Auto-incrementing primary key |
| `hostname` | String(255) | Server hostname (unique) |
| `ip_address` | String(45) | Server IP address (unique, supports IPv6) |
| `username` | String(100) | SSH username for server access |
| `endpoints` | JSON | Array of available endpoints/services |
| `last_updated` | DateTime | Timestamp of last update (auto-managed) |

### Example Database Record

```json
{
  "id": 1,
  "hostname": "web-server-01",
  "ip_address": "172.20.10.4",
  "username": "ubuntu",
  "endpoints": ["ssh:22", "http:80", "https:443"],
  "last_updated": "2025-09-16T10:30:00.123456+00:00"
}
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
# Database Configuration
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_DB=dynamic_server
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password

# FastAPI Configuration
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=info

# Set to production for production environment
ENVIRONMENT=production
```

### Ansible Configuration

The `ansible/ansible.cfg` file contains Ansible settings optimized for this use case:

- SSH connection optimization
- Proper timeout settings
- Logging configuration
- Performance tuning

### Docker Configuration

The `docker-compose.yml` includes:

- **Health checks** for PostgreSQL
- **Persistent volumes** for database data
- **Proper networking** between services
- **Automatic restart** policies
- **Environment variable** management

## 🔍 Monitoring and Troubleshooting

### View Service Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f fastapi
docker-compose logs -f db

# Last 100 lines
docker-compose logs --tail=100 fastapi
```

### Database Operations

```bash
# Connect to PostgreSQL
docker-compose exec db psql -U postgres -d dynamic_server

# View tables
docker-compose exec db psql -U postgres -d dynamic_server -c "\\dt"

# Query servers
docker-compose exec db psql -U postgres -d dynamic_server -c "SELECT * FROM servers;"

# Check database migrations
docker-compose exec fastapi alembic current
docker-compose exec fastapi alembic history
```

### Ansible Debugging

```bash
# Test server connectivity
ansible all -i ansible/inventory.ini -m ping

# Check gathered facts for a specific server
ansible web-server -i ansible/inventory.ini -m setup

# Run playbook with maximum verbosity
ansible-playbook -i ansible/inventory.ini ansible/get_info.yml -vvv

# Check ansible logs
tail -f ansible/ansible.log
```

### Common Issues and Solutions

#### 1. Cannot connect to child servers
```bash
# Test SSH connectivity manually
ssh -i ~/.ssh/id_rsa ubuntu@172.20.10.4

# Check SSH key permissions
chmod 600 ~/.ssh/id_rsa
chmod 644 ~/.ssh/id_rsa.pub
```

#### 2. Database connection issues
```bash
# Check if PostgreSQL is running
docker-compose ps db

# Test database connectivity
docker-compose exec fastapi python -c "
from app.database import engine
try:
    conn = engine.connect()
    print('Database connection successful')
    conn.close()
except Exception as e:
    print(f'Database connection failed: {e}')
"
```

#### 3. API not responding
```bash
# Check if FastAPI container is running
docker-compose ps fastapi

# Restart the service
docker-compose restart fastapi

# Check port availability
netstat -tulpn | grep :8000
```

## 🧪 Testing

### Manual API Testing

```bash
# Test server creation
curl -X POST http://localhost:8000/servers \
  -H "Content-Type: application/json" \
  -d '{
    "hostname": "test-server",
    "ip_address": "192.168.1.100",
    "username": "ubuntu",
    "endpoints": ["ssh:22"]
  }'

# Test server retrieval
curl http://localhost:8000/servers

# Test server update
curl -X PUT http://localhost:8000/servers/1 \
  -H "Content-Type: application/json" \
  -d '{"endpoints": ["ssh:22", "http:80"]}'
```

### Ansible Testing

```bash
# Test with a single server
ansible-playbook -i ansible/inventory.ini ansible/get_info.yml --limit web-server

# Dry run (check mode)
ansible-playbook -i ansible/inventory.ini ansible/get_info.yml --check

# Test specific tasks
ansible-playbook -i ansible/inventory.ini ansible/get_info.yml --tags "port_check"
```

## 🚀 Production Deployment

### Security Considerations

1. **Change default passwords** in `.env` file
2. **Use strong SSH keys** for server authentication
3. **Configure firewall rules** to restrict access
4. **Enable SSL/TLS** for API access
5. **Set up proper CORS** policy
6. **Use secrets management** for sensitive data

### Performance Optimization

1. **Database tuning**:
   ```sql
   -- PostgreSQL performance settings
   shared_buffers = 256MB
   effective_cache_size = 1GB
   max_connections = 100
   ```

2. **FastAPI optimization**:
   - Use production ASGI server (Gunicorn + Uvicorn)
   - Enable response caching
   - Configure database connection pooling

3. **Ansible optimization**:
   - Increase `forks` in ansible.cfg
   - Use `pipelining = True`
   - Enable fact caching

### Backup Strategy

```bash
# Database backup
docker-compose exec db pg_dump -U postgres dynamic_server > backup.sql

# Restore database
docker-compose exec -T db psql -U postgres dynamic_server < backup.sql

# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec db pg_dump -U postgres dynamic_server > "backup_${DATE}.sql"
```

## 📊 Monitoring and Maintenance

### Scheduled Tasks

Set up cron jobs for regular data collection:

```bash
# Add to crontab (crontab -e)
# Run every hour
0 * * * * cd /path/to/dynamic_server/ansible && ansible-playbook -i inventory.ini get_info.yml

# Run every 15 minutes for critical servers
*/15 * * * * cd /path/to/dynamic_server/ansible && ansible-playbook -i inventory.ini get_info.yml --limit critical_servers
```

### Log Rotation

```bash
# Configure log rotation for Docker logs
sudo nano /etc/docker/daemon.json

{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}

sudo systemctl restart docker
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Update documentation
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues, questions, or contributions:

1. Check the troubleshooting section above
2. Review the logs for error messages
3. Test individual components (API, Database, Ansible)
4. Create an issue with detailed information

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Ansible Documentation](https://docs.ansible.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)

---

**Note**: This is a production-ready system. For development purposes, you can use the default configurations. For production deployment, ensure you follow the security and performance recommendations outlined above.
