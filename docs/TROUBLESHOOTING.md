

# Company Employee Support Portal – Troubleshooting Guide

## 1. Mac Port 5000 Was Already in Use

**Problem:** Docker could not use port 5000 on my Mac because another application was already using it.

**Solution:** I used port 5001 on my Mac to access the application.

**Lesson:** Two applications cannot use the same network port on the same computer at the same time.

## 2. Mac and AWS Server Used Different Processor Types

**Problem:** My MacBook uses Apple Silicon, while my AWS EC2 server uses an x86 processor.

**Solution:** I built the Docker image for the AWS server using:

`docker buildx build --platform linux/amd64 --load -t employee-support-portal:v1 .`

**Lesson:** Docker images must be built for a processor type that the target server can run.

## 3. Ansible Connection Through AWS Systems Manager Failed

**Problem:** I encountered an error when Ansible tried to connect through AWS Systems Manager on my Mac.

**Solution:** I changed to SSH and successfully connected to the EC2 server.

**Lesson:** SSH is another way to connect to and manage a remote server.

## 4. Ansible Could Not Find Docker During Check Mode

**Problem:** Ansible could not check the Docker service because Docker had not yet been installed on the server.

**Solution:** I ran the playbook to install Docker, start the service, and enable it to start automatically.

**Lesson:** A server must have the required software installed before Ansible can manage that software's service.

## 5. EC2 Public IP Address Changed

**Problem:** After stopping and starting my EC2 server, its public IP address changed.

**Solution:** I checked the new public IP address and updated my Ansible inventory.

**Lesson:** An EC2 public IP address can change after a stop and start unless an Elastic IP is used.

## 6. Checking Whether Employee Requests Were Saved

**Problem:** I needed to confirm that employee requests were really being saved in the database.

**Solution:** I checked the SQLite database inside the Docker container and confirmed that all three test requests were saved.

**Lesson:** Checking the database helps confirm that the application is saving information correctly.

## 7. Keeping Database Records When Replacing a Container

**Problem:** I needed to make sure employee requests would not disappear when a Docker container was replaced.

**Solution:** I used a Docker named volume called `employee-support-data` to keep the database separate from the container.

**Lesson:** A Docker named volume helps protect important data when a container is removed or replaced.

## 8. Security During Remote Server Access

**Problem:** I temporarily opened SSH access to connect to my EC2 server using Ansible.

**Solution:** I used SSH for the lab connection and identified the temporary security group rule for removal during security cleanup.

**Lesson:** Server access should be restricted to trusted sources. SSH should not remain open to everyone.

## 9. CI/CD Deployment Health Check Failed

**Problem:** During the first automated deployment, the health check sometimes failed with a connection reset error:

`curl: (56) Recv failure: Connection reset by peer`

The Docker container had started, but the Flask application was not always ready to accept connections when the health check ran.

**Solution:** I updated the deployment script by adding a five-second delay and retry attempts:

- `sleep 5` gives the application time to start.
- `curl --fail --retry 15 --retry-delay 3 --retry-connrefused http://localhost/` checks the application and retries certain connection failures.

After updating the health check, I pushed the change to GitHub and confirmed that the GitHub Actions workflow completed successfully.

**Lesson:** A container starting does not always mean the application inside it is ready. A deployment health check helps verify that the application is responding before the deployment is considered successful.

## 10. Gunicorn Application Server Issues

### Problem 1: Gunicorn Version Not Available

**Problem:** During the Docker image build, pip reported:

`ERROR: No matching distribution found for gunicorn==26.2.2`

**Cause:** The specified Gunicorn version was not available in the package versions returned by pip.

**Solution:** I checked the available versions and corrected the Gunicorn version in `requirements.txt` to `26.2.0`.

I rebuilt the Docker image successfully.

**Lesson:** Always verify dependency versions before using them in a project.

### Problem 2: Docker Container Starts but Application Does Not Respond

**Possible causes:**
- Gunicorn failed to start.
- The application is listening on the wrong port.
- The Docker port mapping is incorrect.
- The application has a startup error.

**Troubleshooting commands:**

Check whether the container is running:

```bash
docker ps
```

Inspect the application logs:

```bash
docker logs employee-support-portal-gunicorn
```

Test the application response:

```bash
curl -I http://localhost:5001/
```

**Expected result:**

`HTTP/1.1 200 OK`

The response should also identify Gunicorn as the server.

**Lesson:** Check container status, application logs, port configuration, and HTTP response when troubleshooting application availability.

## 11. AWS CloudWatch Monitoring and Logging Issues

### Problem 1: CloudWatch Agent Is Not Running

**Problem:** The CloudWatch Agent may fail to start or may stop unexpectedly on the EC2 server.

**Troubleshooting commands:**

Check the agent service:

```bash
sudo systemctl status amazon-cloudwatch-agent
```

Check the agent configuration status:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -a status
```

View recent service messages:

```bash
sudo journalctl -u amazon-cloudwatch-agent -n 50 --no-pager
```

**Solution:** Check whether the configuration file exists, validate the JSON configuration, and reload it if necessary.

Validate the JSON file:

```bash
sudo python3 -m json.tool /opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
```

Reload the configuration:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
-a fetch-config \
-m ec2 \
-c file:/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json \
-s
```

**Lesson:** The CloudWatch Agent needs a valid configuration file and the correct IAM permissions before it can collect and send logs.

### Problem 2: Application Logs Are Not Appearing in CloudWatch

**Problem:** Docker application logs may not appear in the CloudWatch application log group.

**Troubleshooting commands:**

Check whether the Docker container is running:

```bash
sudo docker ps
```

Inspect the container logs:

```bash
sudo docker logs employee-support-portal
```

Check whether the Docker log file exists:

```bash
sudo ls -lh /var/lib/docker/containers/
```

Check the CloudWatch Agent status:

```bash
sudo systemctl status amazon-cloudwatch-agent
```

**Solution:** Confirm that the Docker log file path in the CloudWatch Agent JSON configuration matches the actual container log file.

Also check that the EC2 IAM role has the `CloudWatchAgentServerPolicy` policy attached.

**Lesson:** CloudWatch cannot collect application logs if the configured log file path is incorrect or the agent cannot read the file.

### Problem 3: System Logs Are Not Appearing in CloudWatch

**Problem:** Amazon Linux system journal entries may not reach the CloudWatch system log group.

**Troubleshooting commands:**

Check the system journal service:

```bash
sudo systemctl status systemd-journald
```

Check the journal forwarding service:

```bash
sudo systemctl status employee-support-portal-journal.service
```

View recent forwarding service messages:

```bash
sudo journalctl -u employee-support-portal-journal.service -n 30 --no-pager
```

Check the generated system log file:

```bash
sudo ls -lh /var/log/employee-support-portal/system.json
```

Inspect recent system log entries:

```bash
sudo tail -n 10 /var/log/employee-support-portal/system.json
```

**Solution:** Confirm that the forwarding service is running and that the system JSON file contains journal entries. Then verify that the CloudWatch Agent is configured to collect that file.

**Lesson:** Amazon Linux 2023 uses systemd-journald for system logs. A forwarding service can make those records available as a file for CloudWatch Agent collection.

### Problem 4: CloudWatch Agent Has IAM Permission Problems

**Problem:** The CloudWatch Agent may be unable to create log streams or send log events to CloudWatch Logs.

**Solution:** Check the IAM role attached to the EC2 instance.

The role used in this project is:

`employee-support-portal-ec2-ecr-role`

The role should have the AWS managed policy:

`CloudWatchAgentServerPolicy`

This policy provides the permissions needed by the agent to publish logs to CloudWatch.

**Lesson:** AWS services need the correct IAM permissions to communicate with other AWS services.

### Problem 5: CloudWatch CPU Alarm Shows Insufficient Data

**Problem:** The CPU alarm may display `Insufficient data` instead of `OK` or `In alarm`.

**Possible causes:**
- The EC2 instance is stopped.
- CloudWatch has not received enough metric data.
- The alarm has not yet evaluated the required datapoints.

**Solution:** Check whether the EC2 instance is running and whether CloudWatch is receiving CPU utilization metrics for the correct instance.

The alarm configured in this project is:

`employee-support-portal-high-cpu`

Its metric is `CPUUtilization`, with an average threshold greater than 80% over a five-minute period.

**Lesson:** An alarm needs metric datapoints before it can evaluate whether a threshold has been exceeded. `Insufficient data` does not automatically mean the alarm configuration is incorrect.

### Problem 6: CloudWatch Logs Are Not Showing Recent Events

**Problem:** A CloudWatch log group may contain older events but no recent events.

**Troubleshooting steps:**

1. Confirm that the EC2 instance is running.
2. Check that the CloudWatch Agent is running.
3. Check that the application or system log file is receiving new entries.
4. Confirm that the configured file path and log group names are correct.
5. Check the CloudWatch Agent service messages for errors.
6. Refresh the CloudWatch log stream and check its latest event timestamps.

**Lesson:** Existing historical log events do not necessarily prove that new events are being collected. Always verify recent timestamps and generate a new test event when appropriate.

### What I Learned

Through CloudWatch troubleshooting, I learned how to:

- Check the status of the CloudWatch Agent.
- Validate JSON configuration files.
- Inspect systemd service logs.
- Troubleshoot Docker log collection.
- Troubleshoot system journal forwarding.
- Understand the role of IAM permissions.
- Investigate CloudWatch alarm states.
- Distinguish historical log events from newly collected events.

These troubleshooting steps help identify whether a logging problem comes from the application, the operating system, the CloudWatch Agent, or AWS permissions.

## Stage 10D: Gunicorn, Docker Volume, and Database Troubleshooting

### 1. SQLite NOT NULL Constraint Error

**Problem encountered:**

During a database insertion test, SQLite returned:

```text
sqlite3.IntegrityError: NOT NULL constraint failed: support_requests.problem
```

**Cause:**

The test SQL statement attempted to insert a support request without providing a value for the required `problem` column.

**Investigation:**

The database table structure was inspected using:

```bash
sudo docker exec employee-support-portal python -c "import sqlite3; db=sqlite3.connect('/app/database/support.db'); [print(row) for row in db.execute('PRAGMA table_info(support_requests)')]; db.close()"
```

The inspection confirmed that `name`, `category`, and `problem` are required fields.

**Solution:**

The INSERT statement was corrected to provide all required fields:

```python
db.execute(
    "INSERT INTO support_requests (name, category, problem) VALUES (?, ?, ?)",
    ('DevOps Test', 'Application Testing', 'Testing database persistence')
)
db.commit()
```

The corrected insertion succeeded.

### 2. Docker Container Has No `ps` Command

**Problem encountered:**

Running:

```bash
sudo docker exec employee-support-portal ps aux
```

returned:

```text
exec: "ps": executable file not found in $PATH
```

**Cause:**

The application uses a slim Python Docker image that does not include every Linux command-line utility.

**Solution:**

Instead of installing additional packages, Docker logs were inspected:

```bash
sudo docker logs employee-support-portal
```

This confirmed that Gunicorn started successfully and that two worker processes were running.

### 3. Verifying Database Persistence After Container Restart

**Objective:**

Confirm that employee support requests remain available after restarting the application container.

**Command:**

```bash
sudo docker restart employee-support-portal
```

The database was then inspected using Python SQLite in read-only mode.

**Result:**

All four records remained available after the restart.

### 4. Verifying Database Persistence After Container Replacement

**Objective:**

Confirm that database records survive the complete removal and replacement of the application container.

**Steps performed:**

Remove the existing container:

```bash
sudo docker rm -f employee-support-portal
```

Start a new container using the existing named volume:

```bash
sudo docker run -d \
  --restart unless-stopped \
  --name employee-support-portal \
  -p 80:5001 \
  -v employee-support-data:/app/database \
  145837567819.dkr.ecr.us-east-1.amazonaws.com/employee-support-portal:7ef776180d947ff206f05755a3fb05f3e417ebee
```

Verify the database records:

```bash
sudo docker exec employee-support-portal python -c "import sqlite3; db=sqlite3.connect('file:/app/database/support.db?mode=ro', uri=True); print('Total support requests:', db.execute('SELECT COUNT(*) FROM support_requests').fetchone()[0]); db.close()"
```

**Result:**

All four records survived complete container replacement.

**Important lesson:** Removing a Docker container does not automatically delete a separately managed named volume. Reusing the same named volume allows the new container to access the existing database.

### 5. Verifying Gunicorn and HTTP Responses

**Objective:**

Confirm that the newly created container is serving the application through Gunicorn.

**Command:**

```bash
curl -i http://localhost/
```

**Expected result:**

```text
HTTP/1.1 200 OK
Server: gunicorn
```

The successful response confirmed that Gunicorn was serving the application.

### 6. Testing the Application Submission Endpoint

**Objective:**

Verify that the Flask `/submit` route accepts POST requests after deployment.

**Command:**

```bash
curl -i -X POST http://localhost/submit \
  -d "name=DevOps Test 2" \
  -d "category=Computer Problem" \
  -d "problem=Testing the application submission endpoint after deployment"
```

**Result:**

The application returned HTTP 200 OK and displayed a support request confirmation page.

The database was subsequently checked and showed that the submitted requests had been saved.

### What I Learned

Through Stage 10D troubleshooting, I learned how to:

- Investigate SQLite database constraint errors.
- Inspect SQLite table structures using `PRAGMA table_info`.
- Understand why slim Docker images may not contain utilities such as `ps`.
- Inspect application startup using Docker logs.
- Test HTTP endpoints using curl.
- Test application POST requests without using a browser.
- Verify database persistence after container restarts.
- Verify database persistence after complete container replacement.
- Reconnect an existing Docker named volume to a new container.
- Confirm that Gunicorn is serving the deployed Flask application.

**Implementation status:** Gunicorn deployment, application HTTP testing, database writes, and persistent storage were successfully verified. Browser-based form submission from the workplace network remains untested because of the Wi-Fi restriction.

## Stage 11: Caddy, DNS and HTTPS Troubleshooting

### Problem 1: Caddy Package Was Not Available Through DNF

**What happened:**

The Caddy package repository was configured, but it returned empty package metadata.

When we attempted to install Caddy using DNF, the package could not be found.

**Cause:**

The repository did not provide the expected package information.

**Solution:**

We downloaded the official Caddy Linux binary and installed it manually.

Installed location:

```text
/usr/bin/caddy
```

Verify the installation:

```bash
caddy version
```

**Lesson learned:**

When a software repository fails, check the official installation alternatives instead of repeatedly attempting the same failed installation.

---

### Problem 2: Let's Encrypt Could Not Issue the HTTPS Certificate

**What happened:**

Caddy initially failed to obtain HTTPS certificates from Let's Encrypt.

## Stage 12 — Database Backup and Restoration Troubleshooting

### 1. Backup File Not Created

**Problem:** The backup command finishes, but `support-backup.db` does not appear.

**Check:**

```bash
sudo ls -lh /opt/employee-support-backups/
```

**Possible causes:**
- The backup directory does not exist.
- The Docker volume name is incorrect.
- The source database file cannot be accessed.
- The temporary container encountered an error.

### 2. Permission Denied

**Problem:** Docker cannot write the backup file.

**Solution:** Run the Docker command with `sudo` and verify that the EC2 backup directory exists.

### 3. Backup Contains Fewer Records Than Expected

**Problem:** The backup record count does not match the original database.

**Check:** Compare the original and backup record counts using SQLite.

Remember that the backup is a snapshot. New employee requests submitted after the backup was created will not automatically appear in that backup.

### 4. Restoration Fails

**Problem:** The restored database is not created.

**Check:**
- Confirm that `support-backup.db` exists.
- Confirm that the backup directory is mounted at `/backup`.
- Confirm that the restoration directory is mounted at `/restore`.
- Check the Docker command output for errors.

### 5. Backup and Restore Directories Are Confused

**Problem:** A command cannot find a file because the wrong path was used.

**Remember:**

- Original database: `/var/lib/docker/volumes/employee-support-data/_data/support.db`
- Backup database: `/opt/employee-support-backups/support-backup.db`
- Restored database: `/opt/employee-support-restore-test/support.db`

These are separate files in separate locations.

### 6. Important Disaster Recovery Warning

**Problem:** The live database, local backups and restored test database are stored on the EC2 server.

If the EC2 server or its underlying storage fails, these local copies could be lost.

**Solution:** Automated database backups are now uploaded to Amazon S3 for off-server protection.

The S3 backup was downloaded and tested successfully without overwriting the live database.

### 7. Amazon S3 Upload Access Denied

**Problem:** The AWS CLI returns `AccessDenied` when uploading a database backup to Amazon S3.

**Check the EC2 IAM identity:**

```bash
sudo aws sts get-caller-identity
```

**Check the S3 bucket access:**

```bash
sudo aws s3 ls s3://employee-support-portal-backups-145837567819-us-east-1-an/
```

**Possible causes:**
- The EC2 instance is using the wrong IAM role.
- The IAM role does not have the required S3 permissions.
- The bucket policy prevents the upload.

The EC2 IAM role must have the required bucket listing and object upload permissions.

### 8. S3 Upload Works but Deletion Is Denied

**Problem:** Uploading a backup to S3 succeeds, but deleting an object returns `AccessDenied`.

**Cause:** The EC2 IAM role does not have `s3:DeleteObject` permission.

**Important:** This is not a backup failure. The backup process only requires the permissions needed to list the bucket and upload backup objects. Delete permission is not required for our backup automation.

We confirmed that the S3 upload worked even though deletion was denied.

### 9. Backup Log Does Not Show S3 Downloads

**Problem:** The backup log shows successful database backups and S3 uploads but does not show manually downloaded files.

**Cause:** The backup log records activities performed by `/opt/backup-database.sh`. Our S3 recovery download was performed separately using the AWS CLI.

**Remember:**
- The backup script records local backup creation and S3 uploads.
- A separate manual S3 download is not automatically recorded in that log.

View the backup log:

```bash
sudo tail -n 25 /opt/employee-support-backups/backup.log
```

### 10. Cron Does Not Execute the Backup Script

**Problem:** The scheduled backup does not run automatically.

**Check the root user's Cron schedule:**

```bash
sudo crontab -l
```

Expected schedule:

```text
0 0 * * * /opt/backup-database.sh
```

**Check whether the Cron service is running:**

```bash
sudo systemctl is-active crond
```

**Check whether Cron is enabled at startup:**

```bash
sudo systemctl is-enabled crond
```

Expected results:

```text
active
enabled
```

**Important:** The EC2 server uses UTC. The configured schedule runs at midnight UTC every day.

### 11. Downloaded S3 Backup Fails Verification

**Problem:** A downloaded backup cannot be read or does not pass SQLite integrity checks.

**Check the file type:**

```bash
sudo file /opt/employee-support-restore/automatic-s3-test/support-backup-2026-11-16_02-24-24.db
```

**Check the SQLite database integrity:**

Use the SQLite integrity check documented in Stage 12 of the Project Guide.

Expected result:

```text
Database integrity: ok
```

If the check fails, do not use the backup to replace the live database. Investigate the backup file and try another verified backup.