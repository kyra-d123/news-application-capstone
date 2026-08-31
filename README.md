# News Application

## Description

The News Application is a Django web application that supports readers, journalists, and editors.

It allows journalists to create and manage articles, editors to approve submitted content, and readers to subscribe to publishers and journalists. The application also includes newsletters and REST API functionality.

## Features

* User registration and login
* Role-based access for readers, journalists, and editors
* Article creation, editing, deletion, and approval
* Publisher and journalist subscriptions
* Newsletter creation and management
* Email notifications for approved articles
* REST API support
* MySQL database support
* Sphinx-generated documentation
* Docker containerisation

## Requirements

To run the project locally, you will need:

* Python 3
* pip
* MySQL
* Git

Alternatively, you can run the application using Docker and Docker Compose.

## Running with a Virtual Environment

### 1. Clone the repository

```bash
git clone <repository-url>
```

Move into the project folder:

```bash
cd news_application
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the virtual environment

On macOS or Linux:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the database

The application uses MySQL.

Set the following environment variables:

```text
DB_NAME
DB_USER
DB_PASSWORD
DB_HOST
DB_PORT
```

Example values:

```text
DB_NAME=news_application
DB_USER=news_user
DB_HOST=localhost
DB_PORT=3306
```

Do not commit real database passwords or other secrets to the repository.

### 6. Apply migrations

```bash
python manage.py migrate
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

## Running with Docker

The Docker setup uses two containers:

* Django web application
* MySQL database

Docker Compose manages both services.

### 1. Build and start the containers

```bash
docker compose up --build
```

Docker Compose will:

* build the Django image
* start the MySQL database
* wait for the database to become available
* apply Django migrations
* start the Django development server

Open:

```text
http://127.0.0.1:8000/
```

### 2. Stop the containers

Press:

```text
Ctrl + C
```

Then run:

```bash
docker compose down
```

To also remove the Docker database volume:

```bash
docker compose down -v
```

## Documentation

The project documentation was created using Sphinx.

Generated HTML documentation can be found in:

```text
docs/_build/html/index.html
```

To rebuild the documentation:

```bash
cd docs
make html
```

## Project Structure

```text
news_application/
├── news/
├── news_project/
├── docs/
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Security

Do not commit passwords, API keys, database credentials, access tokens, or other secrets to a public repository.

Use environment variables for sensitive configuration.


