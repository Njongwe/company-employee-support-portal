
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
