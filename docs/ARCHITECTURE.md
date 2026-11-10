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