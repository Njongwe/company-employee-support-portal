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