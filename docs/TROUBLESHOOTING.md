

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
