# News Application

A Django-based news application that allows independent journalists and publishers to publish articles and newsletters, while readers can subscribe to journalists and publishers and receive approved content.

The project includes role-based authentication, article approval workflows, email notifications, a RESTful API, token authentication, automated tests, and MariaDB database integration.

## Features

* Custom user roles:

  * Reader
  * Journalist
  * Editor
* User registration, login, and logout
* Role-based permissions and Django groups
* Article creation, editing, deletion, and approval
* Publisher management
* Newsletter creation, editing, deletion, and viewing
* Reader subscriptions to:

  * Publishers
  * Individual journalists
* Email notifications when subscribed articles are approved
* RESTful API using Django REST Framework
* Token-based API authentication
* Internal approved-article API integration
* Automated unit tests
* MariaDB database support
* Bootstrap-based responsive user interface

## User Roles

### Reader

Readers can:

* View approved articles
* View newsletters
* Subscribe to publishers
* Subscribe to journalists
* Retrieve subscribed content through the REST API

Readers cannot create, edit, approve, or delete articles.

### Journalist

Journalists can:

* Create articles
* View their own submitted articles
* Edit their own articles
* Delete their own articles
* Create newsletters
* Edit their own newsletters
* Delete their own newsletters

Articles created or edited by a journalist must be approved by an editor before publication.

### Editor

Editors can:

* Review pending articles
* Approve articles
* Update and delete articles
* Create newsletters
* Edit newsletters
* Delete newsletters

When an editor approves an article, the application:

1. Marks the article as approved.
2. Sends the article to subscribed readers by email.
3. Sends the approved article data to the internal `/api/approved/` REST API endpoint.

## Technologies Used

* Python
* Django
* Django REST Framework
* MariaDB
* MySQL client
* Bootstrap
* Requests
* Django Token Authentication

## Installation

### 1. Clone or download the project

Open a terminal and navigate to the project folder.

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

Activate it on macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install the dependencies

```bash
python3 -m pip install -r requirements.txt
```

## MariaDB Setup

Create a MariaDB database:

```sql
CREATE DATABASE news_application
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Create a database user:

```sql
CREATE USER 'news_user'@'localhost'
IDENTIFIED BY 'NewsPassword123!';
```

Grant permissions:

```sql
GRANT ALL PRIVILEGES
ON news_application.*
TO 'news_user'@'localhost';

FLUSH PRIVILEGES;
```

## Environment Variables

The database password and Django secret key should be stored outside the source code.

Example environment variables:

```bash
export DB_NAME='news_application'
export DB_USER='news_user'
export DB_PASSWORD='your_password'
export DB_HOST='localhost'
export DB_PORT='3306'
export DJANGO_SECRET_KEY='your-secret-key'
```

Do not commit real passwords or production secret keys to a public GitHub repository.

## Database Migrations

After configuring MariaDB, run:

```bash
python3 manage.py makemigrations
```

Then:

```bash
python3 manage.py migrate
```

## Create an Administrator

Create a Django superuser:

```bash
python3 manage.py createsuperuser
```

Follow the prompts to create the administrator account.

## Run the Application

Start the development server:

```bash
python3 manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

Django Admin is available at:

```text
http://127.0.0.1:8000/admin/
```

## REST API

The application provides the following API endpoints.

### Authentication

```text
POST /api/token/
```

Returns an authentication token after valid username and password credentials are provided.

### Approved Articles

```text
GET /api/articles/
```

Returns all approved articles.

### Subscribed Articles

```text
GET /api/articles/subscribed/
```

Returns approved articles from publishers and journalists subscribed to by the authenticated Reader.

### Individual Article

```text
GET /api/articles/<id>/
```

Returns a single article.

### Create Article

```text
POST /api/articles/
```

Available to Journalists only.

### Update Article

```text
PUT /api/articles/<id>/
```

Available to Editors and Journalists.

Journalists may only update their own articles.

### Delete Article

```text
DELETE /api/articles/<id>/
```

Available to Editors and Journalists.

Journalists may only delete their own articles.

### Approved Article Integration

```text
POST /api/approved/
```

Receives and logs approved article data when an Editor approves an article.

## API Authentication Example

First obtain a token:

```bash
curl -X POST -H "Content-Type: application/json" -d '{"username":"USERNAME","password":"PASSWORD"}' http://127.0.0.1:8000/api/token/
```

Then use the returned token:

```bash
curl -H "Authorization: Token YOUR_TOKEN" http://127.0.0.1:8000/api/articles/
```

## Email Notifications

The development version uses Django's console email backend.

Approved article emails are therefore displayed in the terminal rather than being sent to real email addresses.

When an article is approved, Readers receive the article if they subscribe to either:

* The article's journalist
* The article's publisher

## Automated Testing

The project contains automated Django and Django REST Framework tests covering:

* Unauthenticated API access
* Reader access
* Reader subscription filtering
* Journalist article creation
* Reader article-creation restrictions
* Journalist article updates
* Cross-journalist permission restrictions
* Editor article approval
* Reader approval restrictions
* Editor article deletion
* Reader deletion restrictions
* Newsletter creation
* Newsletter editing
* Newsletter deletion
* Role-based newsletter permissions
* Approved article API integration
* Successful and failed API requests

Run all tests with:

```bash
python3 manage.py test news
```

The current project contains 20 automated tests.

## Project Structure

```text
news_application/
│
├── manage.py
├── requirements.txt
├── README.md
│
├── news/
│   ├── migrations/
│   ├── templates/
│   │   └── news/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── serializers.py
│   ├── signals.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
└── news_project/
    ├── settings.py
    ├── urls.py
    ├── asgi.py
    └── wsgi.py
```

## Notes

* Only approved articles are displayed to the public.
* Editing an approved article as a Journalist resets its approval status.
* Editors are responsible for approving submitted articles.
* Reader subscription filtering applies to both publishers and journalists.
* MariaDB is used as the final database backend.
* The project follows Django's role-based access and authentication practices.
