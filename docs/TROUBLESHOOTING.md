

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