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
