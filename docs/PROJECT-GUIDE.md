
# Company Employee Support Portal

## 1. Project Overview

This project is a simple website where employees can report problems they experience at work.

For example:
- Computer problems
- Account access problems
- Software problems

Employees submit their problems through a website. The application saves their requests in a database so the support team can review them.


## 2. Project Goal

The goal was to build a working application and learn how to deploy it using AWS and DevOps tools.

I used this project to practise building, testing, deploying, and troubleshooting an application.


## 3. Tools and Technologies Used

| Tool | Why I used it |
|---|---|
| Python | To build the application. |
| Flask | To create the website. |
| SQLite | To save employee support requests. |
| Git and GitHub | To save and manage my project code. |
| Docker | To package the application. |
| Amazon ECR | To store the Docker image. |
| Amazon EC2 | To run the application on an AWS server. |
| Terraform | To create AWS resources automatically. |
| Ansible | To prepare and configure the server. |
| AWS IAM | To control access to AWS services. |
| AWS VPC | To provide a private network for AWS resources. |
| pytest | To test that the application works correctly. |

## 4. How the Application Works

1. An employee opens the support website.
2. The employee enters their name and selects a support category.
3. The employee describes the problem and submits the form.
4. The application receives the information.
5. The application saves the request in the SQLite database.
6. The employee sees a confirmation message.

### Example

I tested the application using three fictional employees:

- Alex Johnson
- Maria Williams
- James Carter

All three support requests were successfully saved in the database.


## 5. AWS Infrastructure Setup

I used Terraform to create the AWS resources for this project.

The resources included:

- A VPC (our own AWS network).
- A public subnet (a section of the network where our server can be reached).
- An Internet Gateway (allows internet communication).
- Security Groups (control which network connections are allowed).
- An EC2 instance (the server running our application).
- An IAM role (gives the server permission to access Amazon ECR).

Terraform helped me create these resources automatically instead of setting them up manually.


## 6. Server Setup Using Ansible

I used Ansible to prepare the EC2 server.

Ansible performed these tasks:

- Updated the server packages.
- Installed Python.
- Installed Git.
- Installed Docker.
- Started Docker.
- Configured Docker to start automatically when the server restarts.

This saved me from installing and configuring everything manually.


## 7. Docker and Amazon ECR

I used Docker to package the application so it could run on the AWS server.

I then uploaded the Docker image to Amazon ECR.

The EC2 server downloaded the image from ECR and used it to run the application.

This allowed me to deploy the same application package that I had tested.


## 8. Application Testing

I used pytest to test the application before deployment.

The tests checked that:

- The website opened successfully.
- Employees could submit support requests.

Both tests passed.

After deployment, I also tested the website through my browser and checked the SQLite database directly.

I confirmed that three test requests were saved successfully.


## 9. Challenges and Lessons Learned

During this project, I learned how to:

- Build a web application using Python and Flask.
- Save information in an SQLite database.
- Test an application using pytest.
- Package an application using Docker.
- Create AWS resources using Terraform.
- Prepare an EC2 server using Ansible.
- Store and download Docker images using Amazon ECR.
- Deploy an application to AWS.
- Troubleshoot application and database issues.

This project helped me understand how different DevOps tools work together to deploy an application.


## 10. Database Storage

I used a Docker named volume to keep employee requests safe.

This means the database was stored separately from the application container.

When I replaced the container, the saved employee requests remained available.

I verified this by checking the database and confirming that all three test requests were still saved.

## 11. Automated CI/CD Pipeline
I used GitHub Actions to automate the process of testing and deploying the Employee Support Portal.

CI/CD means Continuous Integration and Continuous Deployment.

Instead of manually testing the application, building the Docker image, uploading it to Amazon ECR, and deploying it to the EC2 server, I created an automated workflow.

### How the CI/CD Pipeline Works

The pipeline follows these steps:

1. I make changes to the application or project code.
2. I push the changes to the `main` branch on GitHub.
3. GitHub Actions automatically starts the workflow.
4. The workflow installs the required Python packages.
5. It runs pytest to check that the application tests pass.
6. GitHub Actions uses OpenID Connect (OIDC) to securely obtain temporary AWS permissions through an IAM role.
7. The workflow builds a Docker image and tags it with the Git commit ID.
8. The Docker image is uploaded to Amazon ECR.
9. GitHub Actions uses AWS Systems Manager to send deployment instructions to the EC2 server.
10. The EC2 server downloads the new Docker image from ECR.
11. The old application container is replaced with a new container.
12. The workflow checks whether the application is responding successfully.

### AWS Services Used in the Pipeline

| Service | Purpose |
|---|---|
| GitHub Actions | Automatically runs the testing and deployment workflow. |
| AWS IAM | Controls permissions for GitHub Actions and the EC2 server. |
| OpenID Connect (OIDC) | Allows GitHub Actions to obtain temporary AWS credentials without storing permanent AWS access keys in GitHub. |
| Amazon ECR | Stores the Docker images built by the workflow. |
| AWS Systems Manager (SSM) | Sends deployment instructions to the EC2 server without requiring SSH access from GitHub Actions. |
| Amazon EC2 | Runs the updated application container. |

### Security and Deployment

I configured GitHub Actions to use OpenID Connect (OIDC) with an AWS IAM role.

This means GitHub Actions does not need permanent AWS access keys stored in GitHub to access AWS.

I also configured the EC2 server with an IAM role that allows it to download Docker images from Amazon ECR and communicate with AWS Systems Manager.

### Deployment Verification

After the workflow completed successfully:

- GitHub Actions reported that the workflow succeeded.
- The Docker image was uploaded to Amazon ECR.
- AWS Systems Manager successfully sent the deployment command to the EC2 server.
- The new Docker container started successfully.
- The application responded to the health check.
- I opened the application in my browser and confirmed that it was working.

### Challenges and Lessons Learned

During deployment, the initial health check sometimes ran before the Flask application was ready to accept connections.

I improved the deployment script by adding a short delay and retry attempts to the health check.

This helped the workflow wait for the application to become available before completing deployment.

### What I Learned

Through this CI/CD implementation, I learned how to:

- Automate application testing with GitHub Actions.
- Build Docker images automatically.
- Publish Docker images to Amazon ECR.
- Configure secure GitHub-to-AWS access using OIDC.
- Use AWS Systems Manager to deploy an application remotely.
- Replace an existing Docker container with an updated version.
- Verify that an application is responding after deployment.

This completed an automated workflow from pushing code to GitHub to running the updated application on an AWS EC2 server.

## 12. Gunicorn Application Server

I updated the Employee Support Portal to use Gunicorn instead of Flask's built-in development server when running inside Docker.

Gunicorn is a Python application server that serves the Flask application and can handle incoming requests using multiple worker processes.

### Why I Used Gunicorn

Flask's built-in development server is intended for development and testing. Gunicorn provides a more suitable application server for running a deployed Flask application.

### Gunicorn Configuration

I added Gunicorn to `requirements.txt` and updated the Dockerfile to start the application using Gunicorn.

The Dockerfile uses the following command:

```bash
python init_db.py && gunicorn --bind 0.0.0.0:5001 --workers 2 app:app
```

This command:

- Initializes the SQLite database.
- Starts Gunicorn on port 5001.
- Creates two worker processes to handle incoming requests.
- Uses `app:app` to identify the Flask application.

### Docker Testing and Verification

I built the Docker image for the Linux AMD64 architecture and started the application using Gunicorn.

I verified that:

- The Docker image built successfully.
- Gunicorn started successfully with two workers.
- The application homepage returned HTTP 200 OK.
- The response headers identified Gunicorn as the server.
- An employee could submit a support request.
- The submitted request was saved in the SQLite database.
- The database record remained available after stopping and restarting the container.
- The database record also remained available after removing and replacing the application container using the same Docker named volume.

### What I Learned

Through this implementation, I learned how to:

- Understand the difference between Flask's development server and Gunicorn.
- Configure Gunicorn inside a Docker container.
- Use multiple Gunicorn worker processes.
- Verify application availability using HTTP requests.
- Separate application containers from persistent database storage.
- Preserve application data when replacing containers.

**Implementation status:** Gunicorn was successfully tested locally inside Docker. Deployment of the Gunicorn image to AWS EC2 remains a separate step.

## 13. AWS CloudWatch Monitoring and Centralized Logging

I used Amazon CloudWatch to monitor the EC2 server and collect application and operating system logs in one central location.

This helped me understand how DevOps engineers monitor applications, identify problems, and investigate server activity.

### 13.1 EC2 Monitoring

I used Amazon CloudWatch to monitor the EC2 instance running the Employee Support Portal.

I reviewed EC2 metrics, including CPU utilization, network activity, and instance status checks.

I also created a CloudWatch alarm to monitor high CPU utilization.

### 13.2 High CPU Alarm and Email Notifications

I created a CloudWatch alarm with the following configuration:

| Setting | Configuration |
|---|---|
| Alarm name | `employee-support-portal-high-cpu` |
| Metric | `CPUUtilization` |
| Instance | `employee-support-portal-server` |
| Statistic | Average |
| Evaluation period | 5 minutes |
| Threshold | CPU utilization greater than 80% |
| Notification service | Amazon SNS |

I created an SNS topic named `employee-support-portal-alerts` and configured an email subscription.

The email subscription was confirmed. The alarm was configured to send a notification through SNS when the CPU utilization threshold is exceeded.

**Verification note:** The alarm was initially in the `Insufficient data` state because the EC2 instance was stopped when the alarm was created. The alarm configuration and email subscription were completed, but actual alarm email delivery still needs to be tested.

### 13.3 Installing the CloudWatch Agent

I installed the Amazon CloudWatch Agent on the Amazon Linux 2023 EC2 server.

I also attached the AWS managed policy `CloudWatchAgentServerPolicy` to the EC2 IAM role so that the agent could send log events to CloudWatch Logs.

The agent was configured using the following configuration file:

`/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json`

I validated the JSON configuration and started the CloudWatch Agent as a system service.

### 13.4 Application Log Collection

I configured the CloudWatch Agent to collect Docker container logs from the EC2 server.

The Docker log file is located at:

`/var/lib/docker/containers/`

I created the following CloudWatch log group:

`/employee-support-portal/application`

The log group has a retention period of 14 days.

I verified that application logs were available in CloudWatch, including:

- Database initialization messages.
- Flask application startup messages.
- Application server messages.
- HTTP requests and response status codes.
- Application errors and other container output.

At this stage, the EC2 deployment was still using Flask's development server. Gunicorn had been tested locally but had not yet been deployed to EC2.

### 13.5 Operating System Log Collection

Amazon Linux 2023 uses `systemd-journald` to manage system logs.

I configured a small systemd service to forward new system journal entries into a JSON log file:

`/var/log/employee-support-portal/system.json`

The forwarding script is:

`/usr/local/bin/employee-support-portal-journal.sh`

The systemd service is:

`employee-support-portal-journal.service`

I configured the CloudWatch Agent to collect this JSON log file and send it to the following CloudWatch log group:

`/employee-support-portal/system`

The log group has a retention period of 14 days.

I verified that operating system log events were successfully appearing in CloudWatch.

### 13.6 Centralized Logging Architecture

The logging architecture works as follows:

1. The Docker container produces application logs.
2. Amazon Linux records operating system activity through `systemd-journald`.
3. A systemd forwarding service writes journal entries to a JSON file.
4. The CloudWatch Agent collects both log files.
5. The agent sends the logs to Amazon CloudWatch Logs.
6. I can inspect application and system activity from the AWS Console.

### 13.7 What I Learned

Through this implementation, I learned how to:

- Monitor EC2 resources using Amazon CloudWatch metrics.
- Create a CPU utilization alarm.
- Configure Amazon SNS email notifications.
- Install and configure the CloudWatch Agent.
- Attach the required IAM permissions to an EC2 role.
- Collect Docker application logs centrally.
- Collect Amazon Linux system journal logs.
- Configure CloudWatch log retention.
- Investigate application and server activity using centralized logs.

This implementation gave me practical experience with AWS monitoring, alert configuration, and centralized logging.

**Implementation status:** CloudWatch monitoring and centralized log collection were configured. Both application and system log groups were verified. Actual alarm email delivery and a fresh CPU alarm test remain outstanding.

## Stage 10D: Gunicorn Production Deployment and Persistent Database Storage

### 1. Objective

Deploy the Flask Employee Support Portal using Gunicorn as the production application server and configure persistent database storage using a Docker named volume.

The objective is to ensure that application updates and container replacement do not delete existing employee support requests.

### 2. Gunicorn Production Application Server

Gunicorn is used to run the Flask application in production instead of Flask's built-in development server.

The Dockerfile contains:

```dockerfile
CMD ["sh", "-c", "python init_db.py && gunicorn --bind 0.0.0.0:5001 --workers 2 app:app"]
```

Explanation:

- `python init_db.py`: Initializes the SQLite database and creates the required table if it does not exist.
- `gunicorn`: Starts the production application server.
- `--bind 0.0.0.0:5001`: Makes Gunicorn listen on port 5001 inside the container.
- `--workers 2`: Starts two worker processes to handle incoming application requests.
- `app:app`: Identifies the Flask application.

The Gunicorn master process manages the workers. Each worker handles application requests independently.

### 3. Configure Persistent Database Storage

The application database is located at:

`/app/database/support.db`

A Docker named volume called `employee-support-data` stores the database independently of the application container.

The volume is connected using:

```bash
-v employee-support-data:/app/database
```

This ensures that replacing the application container does not automatically delete the database records.

### 4. Update the CI/CD Deployment Configuration

The deployment commands are configured in:

`.github/workflows/ci.yml`

The Docker deployment command includes:

```bash
docker run -d \
  --restart unless-stopped \
  --name employee-support-portal \
  -p 80:5001 \
  -v employee-support-data:/app/database \
  "$ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG"
```

Explanation:

- `-d`: Runs the container in the background.
- `--restart unless-stopped`: Automatically restarts the container unless it is deliberately stopped.
- `--name`: Assigns a name to the container.
- `-p 80:5001`: Maps EC2 port 80 to container port 5001.
- `-v`: Connects the existing Docker named volume to the application's database directory.
- `$IMAGE_TAG`: Identifies the Docker image version being deployed.

### 5. Deploy Through GitHub Actions

The deployment workflow follows these steps:

1. A code change is pushed to the GitHub `main` branch.
2. GitHub Actions checks out the repository.
3. Python dependencies are installed and automated tests are executed.
4. The Docker image is built.
5. The image is pushed to Amazon ECR.
6. GitHub Actions uses AWS Systems Manager to send deployment commands to EC2.
7. EC2 pulls the new image.
8. Docker replaces the previous application container.
9. The new container reconnects to the existing `employee-support-data` volume.
10. The deployment workflow checks the application HTTP endpoint.

### 6. Stage 10D Verification and Testing

The following commands were used to verify the deployment.

**Check running containers:**

```bash
sudo docker ps
```

**View application logs:**

```bash
sudo docker logs employee-support-portal
```

**Check the application homepage from EC2:**

```bash
curl -i http://localhost/
```

Expected result: `HTTP/1.1 200 OK`.

**Test the application submission endpoint:**

```bash
curl -i -X POST http://localhost/submit \
  -d "name=DevOps Test 2" \
  -d "category=Computer Problem" \
  -d "problem=Testing the application submission endpoint after deployment"
```

Expected result: A support request confirmation page.

**Verify database records:**

```bash
sudo docker exec employee-support-portal python -c "import sqlite3; db=sqlite3.connect('file:/app/database/support.db?mode=ro', uri=True); print('Total support requests:', db.execute('SELECT COUNT(*) FROM support_requests').fetchone()[0]); [print(row) for row in db.execute('SELECT id, name, category FROM support_requests ORDER BY id')]; db.close()"
```

### 7. Troubleshooting: SQLite Required Fields

During testing, an SQLite error occurred:

```text
sqlite3.IntegrityError: NOT NULL constraint failed: support_requests.problem
```

The problem was that the test INSERT statement omitted the required `problem` column.

The database table was inspected using:

```sql
PRAGMA table_info(support_requests);
```

This identified the required fields:

- `name`
- `category`
- `problem`

The test was corrected by providing all three required fields.

### 8. Results and Lessons Learned

Through this implementation, I learned how to:

- Deploy a Flask application using Gunicorn.
- Configure two Gunicorn worker processes.
- Integrate persistent Docker named volumes into an automated deployment.
- Deploy updated Docker images from Amazon ECR.
- Automate EC2 deployments using GitHub Actions and AWS Systems Manager.
- Test HTTP endpoints using curl.
- Inspect application database records using Python SQLite.
- Preserve application data across container restarts.
- Preserve application data after completely removing and replacing a Docker container.
- Troubleshoot SQLite database constraint errors.

**Implementation status:** Gunicorn production deployment, automated deployment, HTTP endpoint testing, database writes, and persistent database storage were successfully verified. Browser-based form submission remains untested from the work network because of its Wi-Fi restriction; the application submission endpoint was successfully tested using curl.

## Stage 11: Application Security and HTTPS

### 1. Stage Objective

Configure Caddy as a reverse proxy to provide secure HTTPS access to the Employee Support Portal.

Caddy receives public web traffic and forwards requests to Gunicorn running locally on the EC2 server.

### 2. Caddy Installation

We installed Caddy on the Amazon Linux 2023 EC2 instance using its official Linux binary.

Installed location:

```text
/usr/bin/caddy
```

Check the version:

```bash
caddy version
```

### 3. Create a Dedicated Caddy User

Run on the EC2 server:

```bash
sudo useradd --system --home-dir /var/lib/caddy --create-home --shell /usr/sbin/nologin caddy
```

Verify:

```bash
id caddy
```

Create and configure the Caddy directory:

```bash
sudo mkdir -p /etc/caddy
sudo chown root:caddy /etc/caddy
sudo chmod 750 /etc/caddy
```

### 4. Configure the Caddyfile

Open the configuration file:

```bash
sudo nano /etc/caddy/Caddyfile
```

Add:

```caddyfile
njongwe.solutions, www.njongwe.solutions {
    reverse_proxy 127.0.0.1:5001
}
```

Save the file.

Validate the configuration:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile
```

Expected result:

```text
Valid configuration
```

### 5. Configure Caddy as a systemd Service

Create the service file:

```bash
sudo nano /etc/systemd/system/caddy.service
```

Service configuration:

```ini
[Unit]
Description=Caddy Web Server
Documentation=https://caddyserver.com/docs/
After=network.target

[Service]
User=caddy
Group=caddy
ExecStart=/usr/bin/caddy run --environ --config /etc/caddy/Caddyfile
ExecReload=/usr/bin/caddy reload --config /etc/caddy/Caddyfile
TimeoutStopSec=5s
LimitNOFILE=1048576
PrivateTmp=true
ProtectSystem=full
AmbientCapabilities=CAP_NET_BIND_SERVICE
CapabilityBoundingSet=CAP_NET_BIND_SERVICE

[Install]
WantedBy=multi-user.target
```

Reload systemd:

```bash
sudo systemctl daemon-reload
```

Enable Caddy at boot:

```bash
sudo systemctl enable caddy
```

Start Caddy:

```bash
sudo systemctl start caddy
```

Check the service:

```bash
sudo systemctl status caddy
```

### 6. Configure DNS

In the GoDaddy DNS management page, configure:

| Record | Name | Value |
|---|---|---|
| A | @ | Current EC2 public IPv4 address |
| CNAME | www | njongwe.solutions |

Important: The EC2 public IPv4 address can change after stopping and starting the instance. Check the current address before updating DNS.

Verify DNS from EC2:

```bash
getent ahostsv4 njongwe.solutions
getent ahostsv4 www.njongwe.solutions
```

Both names should resolve to the current EC2 public IP address.

### 7. Configure the EC2 Security Group

Allow these inbound rules:

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 80 | TCP | 0.0.0.0/0 | HTTP and HTTPS redirection |
| 443 | TCP | 0.0.0.0/0 | HTTPS |
| 22 | TCP | 0.0.0.0/0 | SSH learning access |

The SSH rule was intentionally left unchanged during this stage.

The application itself listens on the EC2 host's local address `127.0.0.1:5001`. Public users should access it through Caddy.

### 8. Verify HTTPS

Test the main domain:

```bash
curl -Iv https://njongwe.solutions
```

Test the www domain:

```bash
curl -Iv https://www.njongwe.solutions
```

Test HTTP redirection:

```bash
curl -I http://njongwe.solutions
```

Expected redirect:

```text
HTTP/1.1 308 Permanent Redirect
Location: https://njongwe.solutions/
```

Open both addresses in a browser:

```text
https://njongwe.solutions
https://www.njongwe.solutions
```

### 9. Manage and Troubleshoot Caddy

Check service status:

```bash
sudo systemctl status caddy
```

Restart Caddy:

```bash
sudo systemctl restart caddy
```

View recent Caddy logs:

```bash
sudo journalctl -u caddy --since "15 minutes ago" --no-pager -l
```

Validate configuration after changes:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile
```

### 10. SSH and SSM Remote Access

We practiced two methods of accessing the EC2 server:

- SSH connects to the Linux server through port 22.
- AWS Systems Manager Session Manager provides remote terminal access without requiring inbound SSH access.

We retained the SSH inbound rule for learning purposes. Restricting SSH to a trusted IP address or using SSM without public SSH access is a future security improvement.

**Stage 11 result:** Caddy was configured as a reverse proxy, Let's Encrypt certificates were obtained, HTTPS was verified, HTTP redirection worked, and both domain names opened successfully in a browser.

## Stage 12 — Database Backup and Restoration Guide

### 1. Backup Directory

The backup directory on the EC2 server is:

`/opt/employee-support-backups/`

Create it using:

```bash
sudo mkdir -p /opt/employee-support-backups
```

### 2. Create a Database Backup

The following command uses a temporary Docker container to create a backup of the live SQLite database:

```bash
sudo docker run --rm \
  -v employee-support-data:/source:ro \
  -v /opt/employee-support-backups:/backup \
  --entrypoint python \
  145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80 \
  -c "import sqlite3; source=sqlite3.connect('file:/source/support.db?mode=ro', uri=True); backup=sqlite3.connect('/backup/support-backup.db'); source.backup(backup); backup.close(); source.close(); print('Database backup completed successfully')"
```

### 3. Verify the Backup File

```bash
sudo ls -lh /opt/employee-support-backups/
```

### 4. Verify Backup Records

```bash
sudo docker run --rm \
  -v /opt/employee-support-backups:/backup:ro \
  --entrypoint python \
  145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80 \
  -c "import sqlite3; conn=sqlite3.connect('file:/backup/support-backup.db?mode=ro', uri=True); print('Backup support requests:', conn.execute('SELECT COUNT(*) FROM support_requests').fetchone()[0]); conn.close()"
```

### 5. Prepare the Restoration Directory

```bash
sudo mkdir -p /opt/employee-support-restore-test
```

### 6. Restore the Backup

```bash
sudo docker run --rm \
  -v /opt/employee-support-backups:/backup:ro \
  -v /opt/employee-support-restore-test:/restore \
  --entrypoint python \
  145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80 \
  -c "import sqlite3; source=sqlite3.connect('file:/backup/support-backup.db?mode=ro', uri=True); restored=sqlite3.connect('/restore/support.db'); source.backup(restored); restored.close(); source.close(); print('Database restoration completed successfully')"
```

### 7. Verify the Restored Database

```bash
sudo docker run --rm \
  -v /opt/employee-support-restore-test:/restore:ro \
  --entrypoint python \
  145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80 \
  -c "import sqlite3; conn=sqlite3.connect('file:/restore/support.db?mode=ro', uri=True); print('Restored support requests:', conn.execute('SELECT COUNT(*) FROM support_requests').fetchone()[0]); conn.close()"
```

### 8. Create the Automated Database Backup Script

We created a Bash script on the EC2 server to automate database backups and upload them to Amazon S3.

Script location:

`/opt/backup-database.sh`

Before updating the script, we created a safety copy:

```bash
sudo cp /opt/backup-database.sh /opt/backup-database.sh.before-s3
```

Open the script:

```bash
sudo nano /opt/backup-database.sh
```

The updated script contains:

```bash
#!/bin/bash

set -e

# Employee Support Portal - Automated Database Backup

BACKUP_DIR="/opt/employee-support-backups"
LOG_FILE="$BACKUP_DIR/backup.log"

S3_BUCKET="employee-support-portal-backups-145837567819-us-east-1-an"

IMAGE="145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80"

TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
BACKUP_NAME="support-backup-$TIMESTAMP.db"

exec >> "$LOG_FILE" 2>&1

trap 'echo "ERROR: Backup process failed at $(date)"' ERR

echo "Starting database backup: $(date)"

# Step 1: Create local SQLite backup
docker run --rm \
  -v employee-support-data:/source:ro \
  -v "$BACKUP_DIR":/backup \
  --entrypoint python \
  "$IMAGE" \
  -c "import sqlite3; source=sqlite3.connect('file:/source/support.db?mode=ro', uri=True); backup=sqlite3.connect('/backup/$BACKUP_NAME'); source.backup(backup); backup.close(); source.close(); print('Database backup completed successfully')"

# Step 2: Verify local backup exists
test -s "$BACKUP_DIR/$BACKUP_NAME"

echo "Local backup verified: $BACKUP_NAME"

# Step 3: Upload backup to Amazon S3
aws s3 cp \
  "$BACKUP_DIR/$BACKUP_NAME" \
  "s3://$S3_BUCKET/$BACKUP_NAME"

echo "S3 upload completed successfully: $BACKUP_NAME"

echo "Backup completed successfully: $BACKUP_NAME"
echo "Finished: $(date)"
echo "----------------------------------------"
```

**Explanation:**

- `set -e` stops the script when a command fails.
- `BACKUP_DIR` specifies where local database backups are stored.
- `LOG_FILE` specifies where backup activities are recorded.
- `S3_BUCKET` specifies the Amazon S3 bucket.
- `TIMESTAMP` generates a unique date and time for each backup.
- `docker run --rm` starts a temporary container to create the SQLite backup.
- The original Docker volume is mounted read-only.
- `test -s` checks that the backup file exists and is not empty.
- `aws s3 cp` uploads the backup to Amazon S3.
- `trap` records an error message when a command fails.

### 9. Validate and Execute the Backup Script

Check the Bash script syntax:

```bash
sudo bash -n /opt/backup-database.sh
```

No output indicates that the syntax check passed.

Check the script permissions:

```bash
sudo ls -l /opt/backup-database.sh
```

The script had executable permission.

Execute the backup script manually:

```bash
sudo /opt/backup-database.sh
```

The script redirects its output to the log file, so the terminal does not display the backup messages directly.

Check the latest backup activities:

```bash
sudo tail -n 20 /opt/employee-support-backups/backup.log
```

**Verified result:** The script successfully created a timestamped SQLite backup, verified the local file, uploaded it to Amazon S3, and completed successfully.

### 10. Configure Automatic Daily Backups Using Linux Cron

We configured Linux Cron to execute the backup script automatically every day at midnight UTC.

The root user's Cron schedule is:

```bash
0 0 * * * /opt/backup-database.sh
```

View the scheduled task:

```bash
sudo crontab -l
```

Check whether the Cron service is running:

```bash
sudo systemctl is-active crond
```

Expected result:

```text
active
```

Check whether Cron is enabled to start automatically after an EC2 restart:

```bash
sudo systemctl is-enabled crond
```

Expected result:

```text
enabled
```

**Verified result:** The daily Cron schedule was present, the Cron service was active, and it was enabled at startup.

The backup script was manually executed and tested successfully. The next scheduled midnight execution had not yet been observed during this exercise.

### 11. Verify Amazon S3 Upload and IAM Permissions

The EC2 instance uses its attached IAM role to access Amazon S3.

Verify the identity used by the EC2 instance:

```bash
sudo aws sts get-caller-identity
```

List the objects in the S3 bucket:

```bash
sudo aws s3 ls s3://employee-support-portal-backups-145837567819-us-east-1-an/
```

Verify the automatically uploaded backup:

```bash
sudo aws s3 ls s3://employee-support-portal-backups-145837567819-us-east-1-an/support-backup-2026-11-16_02-24-24.db
```

Verified output:

```text
2026-11-16 02:24:27      12288 support-backup-2026-11-16_02-24-24.db
```

We also tested S3 upload permission using a temporary test file:

```bash
echo "S3 upload permission test" | sudo tee /tmp/s3-upload-test.txt
```

Upload the test file:

```bash
sudo aws s3 cp /tmp/s3-upload-test.txt s3://employee-support-portal-backups-145837567819-us-east-1-an/s3-upload-test.txt
```

The upload succeeded.

An attempt to delete the temporary S3 test object was denied because the EC2 IAM role did not have `s3:DeleteObject` permission.

This confirmed that the role could perform the required listing and upload operations, while deletion was not permitted. Delete permission was not needed for the backup process.

### 12. Download the S3 Backup for Recovery Testing

To test disaster recovery, we downloaded the automatically uploaded backup from Amazon S3 into a separate directory on the EC2 server.

Create the recovery test directory:

```bash
sudo mkdir -p /opt/employee-support-restore/automatic-s3-test
```

Download the backup:

```bash
sudo aws s3 cp \
s3://employee-support-portal-backups-145837567819-us-east-1-an/support-backup-2026-11-16_02-24-24.db \
/opt/employee-support-restore/automatic-s3-test/
```

Verify the downloaded file:

```bash
sudo ls -lh /opt/employee-support-restore/automatic-s3-test/
```

Identify the database file type:

```bash
sudo file /opt/employee-support-restore/automatic-s3-test/support-backup-2026-11-16_02-24-24.db
```

**Verified result:** The backup was downloaded successfully and identified as a SQLite 3.x database. Its file size was 12 KB.

### 13. Verify the Downloaded Database

Check the SQLite database integrity:

```bash
sudo docker run --rm \
-v /opt/employee-support-restore/automatic-s3-test:/restore:ro \
--entrypoint python \
145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80 \
-c "import sqlite3; db=sqlite3.connect('file:/restore/support-backup-2026-11-16_02-24-24.db?mode=ro', uri=True); print('Database integrity:', db.execute('PRAGMA integrity_check').fetchone()[0]); db.close()"
```

Verified output:

```text
Database integrity: ok
```

Count the support requests in the downloaded backup:

```bash
sudo docker run --rm \
-v /opt/employee-support-restore/automatic-s3-test:/restore:ro \
--entrypoint python \
145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80 \
-c "import sqlite3; db=sqlite3.connect('file:/restore/support-backup-2026-11-16_02-24-24.db?mode=ro', uri=True); print('Support requests in S3 backup:', db.execute('SELECT COUNT(*) FROM support_requests').fetchone()[0]); db.close()"
```

Verified output:

```text
Support requests in S3 backup: 9
```

### 14. Compare the Live Database with the S3 Backup

The final recovery test compared the actual support request records in the live database with the downloaded S3 backup.

Run:

```bash
sudo docker run --rm \
-v employee-support-data:/source:ro \
-v /opt/employee-support-restore/automatic-s3-test:/restore:ro \
--entrypoint python \
145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:f0a70bb177eb21f37416d2ae333f349074727f80 \
-c "import sqlite3; a=sqlite3.connect('file:/source/support.db?mode=ro',uri=True); b=sqlite3.connect('file:/restore/support-backup-2026-11-16_02-24-24.db?mode=ro',uri=True); x=a.execute('SELECT * FROM support_requests ORDER BY rowid').fetchall(); y=b.execute('SELECT * FROM support_requests ORDER BY rowid').fetchall(); print('Live database records:',len(x)); print('S3 backup records:',len(y)); print('Records match:',x == y); a.close(); b.close()"
```

Verified output:

```text
Live database records: 9
S3 backup records: 9
Records match: True
```

Both databases contained the same nine support requests.

The live database and downloaded backup were mounted read-only during this comparison. The live database was not overwritten or modified.

### Important Notes

- `--rm` automatically removes each temporary Docker container after execution.
- The original Docker volume is mounted read-only during backup.
- The backup verification and comparison operations use read-only database access.
- The backup script stores local backups in `/opt/employee-support-backups/`.
- The backup log is stored at `/opt/employee-support-backups/backup.log`.
- The root Cron schedule runs daily at midnight UTC.
- Amazon S3 provides off-server storage for the database backups.
- The S3 download test was performed in a separate recovery directory.
- The recovery test did not overwrite the live database.
- The backup script logs its backup and upload activities. The separate manual S3 download operation was not recorded in that backup log.

**Earlier manual restoration test:** Original database: 8 records. Backup database: 8 records. Restored database: 8 records.

**Automated S3 recovery test (November 16, 2026):** Live database: 9 records. Downloaded S3 backup: 9 records. Record comparison: `True`. SQLite integrity check: `ok`.

**Stage 12 result:** Database backups were automated using Bash and Linux Cron, timestamped backups were uploaded successfully to Amazon S3, and an S3 backup was downloaded and verified. All nine support requests matched the live database.