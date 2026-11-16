# Company Employee Support Portal – Architecture

## 1. Project Overview

This project is a simple employee support website. Employees can submit work problems, and the application saves their requests in a database.

The application runs on an AWS EC2 server using Docker.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Developer - MacBook] --> B[Git and GitHub]
    A --> C[Docker Build]
    C --> D[Amazon ECR]
    D --> E[AWS EC2 Server]
    F[Terraform] --> G[AWS Infrastructure]
    G --> E
    H[Ansible] --> E
    I[Employee Browser] -->|HTTP Port 80| E
    E --> J[Docker Container]
    J --> K[Flask Application]
    K --> L[SQLite Database]
    L --> M[Docker Named Volume]
```

## 3. CI/CD Pipeline Architecture

The original architecture used manual steps to build and deploy the application. I later improved this process by introducing GitHub Actions to automate testing, Docker image creation, and deployment to AWS.

The CI/CD pipeline connects GitHub, AWS IAM, Amazon ECR, AWS Systems Manager, and the EC2 server.

### CI/CD Workflow Diagram

```mermaid
flowchart TD
    A[Developer] --> B[Push Code to GitHub]
    B --> C[GitHub Actions]
    C --> D[Run pytest Tests]
    D --> E[Build Docker Image]
    E --> F[Amazon ECR]
    C --> G[AWS IAM OIDC Role]
    G --> C
    C --> H[AWS Systems Manager]
    H --> I[EC2 Server]
    F --> I
    I --> J[Pull New Docker Image]
    J --> K[Replace Old Container]
    K --> L[Start Flask Application]
    L --> M[Health Check]
    M --> N[Employee Browser]
```


**What this diagram above explains:** Your code starts in GitHub, gets tested and packaged automatically, then reaches your EC2 server through AWS Systems Manager. The updated application is started and checked.

### Components and Their Responsibilities

| Component | Responsibility |
|---|---|
| Developer | Makes changes to the application code. |
| GitHub | Stores the project code and triggers the workflow when changes are pushed to `main`. |
| GitHub Actions | Runs tests, builds the Docker image, and automates deployment. |
| AWS IAM and OIDC | Provide secure, temporary AWS permissions to GitHub Actions. |
| Amazon ECR | Stores the Docker images. |
| AWS Systems Manager | Sends deployment commands to the EC2 server. |
| Amazon EC2 | Hosts and runs the application. |
| Docker | Runs the application inside a container. |
| Health Check | Confirms that the application responds after deployment. |

### Deployment Flow

The developer pushes code to GitHub. GitHub Actions runs the application tests using pytest. If the tests pass, the workflow builds a Docker image and uploads it to Amazon ECR.

GitHub Actions then uses AWS Systems Manager to instruct the EC2 server to download the new image and replace the old application container.

Finally, the workflow checks the application response to confirm that the deployment was successful.

## 4. Local Docker and Gunicorn Architecture

I updated the application container to use Gunicorn instead of Flask's built-in development server.

The following diagram represents the local Docker implementation that I successfully tested.

### Gunicorn Architecture Diagram

```mermaid
flowchart TD
    A[Employee Browser] -->|HTTP Port 5001| B[Docker Container]
    B --> C[Gunicorn Application Server]
    C --> D[Flask Application]
    D --> E[SQLite Database]
    E --> F[Docker Named Volume]
    C --> G[Worker Process 1]
    C --> H[Worker Process 2]
```

### Components and Their Responsibilities

| Component | Responsibility |
|---|---|
| Employee Browser | Sends requests to the application. |
| Docker Container | Runs the application in an isolated environment. |
| Gunicorn | Serves the Flask application and manages worker processes. |
| Flask | Handles application routes and employee support requests. |
| SQLite | Stores employee support requests. |
| Docker Named Volume | Keeps database data separate from the container lifecycle. |
| Gunicorn Workers | Handle incoming application requests. |

**Testing status:** This architecture was successfully tested locally using Docker. Deployment of this Gunicorn configuration to AWS EC2 remains a future step.

## 5. AWS CloudWatch Monitoring and Logging Architecture

I implemented Amazon CloudWatch to monitor the EC2 server and collect application and operating system logs.

This provides centralized visibility into the health of the server and the activity of the application.

### CloudWatch Architecture Diagram

```mermaid
flowchart TD
    A[Employee Support Portal EC2 Server]

    A --> B[Docker Container]
    A --> C[Amazon Linux 2023]

    B --> D[Docker Application Log File]
    C --> E[systemd-journald]

    E --> F[Systemd Journal Forwarding Service]
    F --> G[System JSON Log File]

    D --> H[Amazon CloudWatch Agent]
    G --> H

    H --> I[CloudWatch Logs]

    I --> J[Application Log Group]
    I --> K[System Log Group]

    A --> L[EC2 CloudWatch Metrics]
    L --> M[CloudWatch CPU Alarm]
    M --> N[Amazon SNS]
    N --> O[Email Notification]
```

### CloudWatch Components and Their Responsibilities

| Component | Responsibility |
|---|---|
| Amazon EC2 | Runs the Employee Support Portal server. |
| CloudWatch Metrics | Collects EC2 performance metrics such as CPU utilization. |
| CloudWatch Alarm | Monitors CPU utilization and detects when it exceeds the configured threshold. |
| Amazon SNS | Sends email notifications when the alarm enters the configured alarm state. |
| CloudWatch Agent | Collects application and operating system log files. |
| systemd-journald | Records operating system events on Amazon Linux 2023. |
| Systemd Forwarding Service | Writes new system journal entries into a JSON log file. |
| CloudWatch Logs | Stores application and system logs centrally. |

### CloudWatch Log Groups

I created two CloudWatch log groups:

| Log Group | Purpose | Retention |
|---|---|---|
| `/employee-support-portal/application` | Stores Docker application logs. | 14 days |
| `/employee-support-portal/system` | Stores Amazon Linux system logs. | 14 days |

### Monitoring and Logging Flow

1. EC2 produces performance metrics that are available in CloudWatch.
2. CloudWatch evaluates CPU utilization against the configured alarm threshold.
3. When the alarm enters the configured alarm state, Amazon SNS sends an email notification.
4. Docker records application output in its container log file.
5. Amazon Linux records system events using systemd-journald.
6. A systemd service forwards new journal entries to a JSON file.
7. The CloudWatch Agent collects both application and system log files.
8. CloudWatch Logs stores the collected events in their respective log groups.

**Implementation status:** EC2 monitoring, the CPU alarm configuration, SNS email subscription, and centralized application and system log collection were implemented. Both CloudWatch log groups were verified. Actual alarm email delivery remains to be tested.

## Production Application Server and Persistent Database Storage

### Gunicorn Production Server

The Flask application runs in production using Gunicorn instead of Flask's built-in development server.

Gunicorn listens on `0.0.0.0:5001` inside the Docker container and uses two synchronous worker processes.

- **Gunicorn master process:** Manages the worker processes.
- **Worker 1:** Handles incoming application requests.
- **Worker 2:** Handles incoming application requests.

The two workers allow the application to handle multiple incoming requests concurrently. The number of workers should be selected based on available CPU, memory, and application workload.

### Persistent Database Storage

The application uses SQLite to store employee support requests in:

`/app/database/support.db`

A Docker named volume called `employee-support-data` is mounted at `/app/database` inside the application container.

This separates database storage from the application container.

**Docker volume configuration:**

```bash
-v employee-support-data:/app/database
```

### Deployment and Data Persistence Flow

1. GitHub Actions builds and pushes the application Docker image to Amazon ECR.
2. AWS Systems Manager sends deployment commands to the EC2 instance.
3. Docker removes the previous application container.
4. Docker starts a new container using the updated image.
5. The existing `employee-support-data` named volume is mounted into the new container.
6. The application initializes the database using `init_db.py`.
7. Existing employee support requests remain available after container replacement.

### Implementation Verification

The following tests were successfully completed:

- Gunicorn started successfully with two workers.
- The application returned HTTP `200 OK`.
- The `/submit` endpoint accepted POST requests.
- New support requests were saved in SQLite.
- Database records survived a container restart.
- Database records survived complete container removal and replacement.
- The newly created container successfully reused the existing named volume.

**Implementation status:** Gunicorn production deployment and persistent SQLite storage were implemented and verified through the GitHub Actions deployment pipeline and EC2 testing.

## 6. Application Security and HTTPS Architecture

I implemented Caddy as a reverse proxy in front of the Employee Support Portal to provide secure HTTPS access.

Caddy receives incoming web requests, manages HTTPS certificates automatically, and forwards requests to the Gunicorn application server running inside the EC2 instance.

### HTTPS Architecture Diagram

```mermaid
flowchart TD
    A[Employee Browser] --> B[Domain DNS]
    B --> C[EC2 Public IP]
    C --> D[Caddy Reverse Proxy]
    D --> E[Gunicorn on 127.0.0.1:5001]
    E --> F[Flask Application]
    F --> G[SQLite Database]
    G --> H[Docker Persistent Volume]
    
    D --> I[Let's Encrypt]
    I --> J[SSL/TLS Certificate]
```

### Caddy Components and Their Responsibilities

| Component | Responsibility |
|---|---|
| Caddy | Receives public web requests and manages HTTPS. |
| Reverse Proxy | Forwards requests to the internal Gunicorn server. |
| Let's Encrypt | Issues trusted SSL/TLS certificates. |
| DNS | Resolves the domain names to the EC2 public IP address. |
| Gunicorn | Runs the Flask application using production workers. |
| Flask | Handles application requests. |

### Caddy Configuration

Caddy configuration file:

`/etc/caddy/Caddyfile`

Configuration:

```caddyfile
njongwe.solutions, www.njongwe.solutions {
    reverse_proxy 127.0.0.1:5001
}
```

Both domain names forward requests to Gunicorn on the EC2 instance's local port 5001.

### HTTPS Request Flow

1. A user opens `https://njongwe.solutions` in a browser.
2. DNS resolves the domain name to the EC2 public IP address.
3. The browser connects to Caddy through HTTPS on port 443.
4. Caddy presents its trusted TLS certificate.
5. Caddy forwards the request to Gunicorn at `127.0.0.1:5001`.
6. Gunicorn passes the request to the Flask application.
7. Flask processes the request and returns a response.
8. Caddy sends the response back to the user's browser over HTTPS.

### HTTP-to-HTTPS Redirection

Caddy automatically redirects HTTP requests to HTTPS.

For example:

`http://njongwe.solutions`

redirects to:

`https://njongwe.solutions/`

This helps ensure that browser communication uses an encrypted HTTPS connection.

### DNS Configuration

The domain is registered with GoDaddy.

| DNS Record | Name | Destination |
|---|---|---|
| A | @ | EC2 public IPv4 address |
| CNAME | www | njongwe.solutions |

The EC2 instance currently uses an automatically assigned public IPv4 address. If that address changes after stopping and starting the instance, the DNS A record must be updated.

### Network Security

The EC2 security group allows the following inbound traffic:

| Port | Protocol | Purpose |
|---|---|---|
| 80 | TCP | HTTP traffic and HTTPS redirection |
| 443 | TCP | Secure HTTPS traffic |
| 22 | TCP | SSH access for learning and administration |

The application itself is bound to `127.0.0.1:5001` on the EC2 host. Public users access it through Caddy rather than directly through port 5001.

SSH port 22 remains open to `0.0.0.0/0` for the current learning exercise. Restricting SSH to a trusted IP address or using SSM without public SSH access is a future security improvement.

### Caddy Service Management

Caddy runs as a systemd service using a dedicated Linux system user.

Useful commands:

```bash
sudo systemctl status caddy
sudo systemctl start caddy
sudo systemctl stop caddy
sudo systemctl restart caddy
sudo systemctl enable caddy
```

Caddy is enabled to start automatically when the EC2 server boots.

### HTTPS Verification

The following tests were completed successfully:

- Both `njongwe.solutions` and `www.njongwe.solutions` opened successfully in a browser.
- HTTPS connections were established successfully.
- The Let's Encrypt certificate was verified.
- The application returned HTTP `200 OK` over HTTPS.
- HTTP requests returned `308 Permanent Redirect` to HTTPS.
- Caddy successfully forwarded requests to Gunicorn.

**Implementation status:** Caddy reverse proxy, DNS configuration, HTTPS certificates, HTTP-to-HTTPS redirection, and secure browser access were implemented and verified.

### Security Learning: SSH and AWS Systems Manager

Two remote access methods were used during this project:

- **SSH:** Connects to the EC2 Linux server using SSH over port 22.
- **AWS Systems Manager Session Manager:** Provides browser-based or supported terminal access without requiring an inbound SSH connection.

Both methods were practiced. SSH access remains available for learning, while SSM provides an alternative remote administration method.

## Stage 12 — Database Backup and Disaster Recovery

### 1. Original Database

The Employee Support Portal stores employee support requests in an SQLite database named `support.db`.

The database is stored in the Docker named volume:

`employee-support-data`

The volume is mounted inside the application container at:

`/app/database`

On the EC2 host, the database is physically stored at:

`/var/lib/docker/volumes/employee-support-data/_data/support.db`

New employee support requests are saved to this live database.

### 2. Database Backup

A backup directory was created on the EC2 server:

`/opt/employee-support-backups/`

A temporary Docker container was used to access the original database volume and create a separate backup file:

`/opt/employee-support-backups/support-backup.db`

The existing Employee Support Portal Docker image was reused. The original application container was not stopped or modified.

The source volume and backup directory were connected to the temporary container using Docker volume mounts and a bind mount.

SQLite's backup API was used to create a consistent database copy.

### 3. Database Restoration Test

A separate restoration directory was created:

`/opt/employee-support-restore-test/`

Another temporary Docker container was used to restore the backup into:

`/opt/employee-support-restore-test/support.db`

The original production database and backup file were not overwritten.

### 4. Verification Results

The original database contained 8 support requests.

The backup database was verified and contained 8 support requests.

The restored database was also verified and contained 8 support requests.

This confirmed that the backup could be successfully restored.

### 5. Disaster Recovery Consideration

The original database and local backup files are stored on the EC2 server.

To improve disaster recovery, automated database backups were configured to upload copies to Amazon S3.

Amazon S3 provides off-server backup storage. This means a backup can be retrieved even if the original EC2 server becomes unavailable.

### 6. Automated Database Backup Architecture

A Bash script was created on the EC2 server:

`/opt/backup-database.sh`

The script automates the database backup process.

**Backup components and responsibilities:**

| Component | Responsibility |
|---|---|
| SQLite database | Stores employee support requests |
| Docker named volume | Provides persistent database storage |
| Temporary Docker container | Creates a separate SQLite backup |
| Bash backup script | Automates backup creation and S3 upload |
| Local backup directory | Stores timestamped database backups |
| Linux Cron | Runs the backup script automatically |
| AWS CLI | Uploads database backups to Amazon S3 |
| Amazon S3 | Provides off-server backup storage |
| Backup log | Records backup activities and results |

**Automated backup flow:**

```mermaid
flowchart TD
    A["SQLite Database<br/>employee-support-data"]
    B["Linux Cron<br/>Daily at Midnight UTC"]
    C["Bash Backup Script<br/>/opt/backup-database.sh"]
    D["Temporary Docker Container"]
    E["Timestamped Local Backup<br/>/opt/employee-support-backups/"]
    F["Verify Backup File"]
    G["AWS CLI Upload"]
    H["Amazon S3 Bucket"]
    I["Backup Log<br/>backup.log"]

    A --> D
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    C --> I
```

The original database volume is mounted read-only when the temporary Docker container creates the backup.

Each backup receives a timestamped filename to distinguish it from previous backups.

The script verifies that the local backup file exists and is not empty before uploading it to Amazon S3.

### 7. Automatic Backup Scheduling and Monitoring

Linux Cron was configured to execute the backup script every day at midnight UTC.

The root user's Cron schedule is:

`0 0 * * * /opt/backup-database.sh`

The backup script writes its output to:

`/opt/employee-support-backups/backup.log`

The log records:

- Backup start time.
- Successful SQLite backup creation.
- Local backup file verification.
- Successful Amazon S3 upload.
- Backup completion time.
- Backup failure messages.

The EC2 instance uses its attached IAM role to access Amazon S3 through the AWS CLI.

The IAM role was verified to allow the required bucket listing and object upload operations. Object deletion permission was not required by the backup process.

### 8. Amazon S3 Disaster Recovery Architecture

A recovery test was performed using a backup uploaded automatically to Amazon S3.

The backup was downloaded into a separate recovery test directory on the EC2 server:

`/opt/employee-support-restore/automatic-s3-test/`

**Recovery flow:**

```mermaid
flowchart TD
    A["Amazon S3<br/>Stored Database Backup"]
    B["AWS CLI Download"]
    C["EC2 Recovery Test Directory"]
    D["SQLite File Type Verification"]
    E["SQLite Integrity Check"]
    F["Support Request Count Verification"]
    G["Compare Live and Backup Records"]
    H["Recovery Verified"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

The downloaded database was checked using SQLite's `PRAGMA integrity_check`.

The database integrity check returned:

`ok`

The downloaded backup contained 9 support requests.

The live database also contained 9 support requests.

The actual records were compared, and the result was:

`Records match: True`

The live database and downloaded backup were mounted read-only during the comparison. The production database was not overwritten or modified.

**Stage 12 architecture result:** The project now has a local database backup process, automated daily backup scheduling, Amazon S3 off-server storage, and a tested recovery process.