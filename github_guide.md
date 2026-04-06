# GitHub & Project Workflow Guide

This guide covers how to manage issues, use branches, handle version control, integrate databases, use Docker, and understand the current Source Code Management (SCM) & Continuous Integration (CI) state of the `AI-Paper-Correction` repository.

## 1. How to Create an Issue in GitHub

Issues allow you to track bugs, enhancements, or other requests.

1. Navigate to your repository on GitHub: `https://github.com/vishva2023-ai/AI-Paper-Correction`.
2. Click on the **Issues** tab near the top left.
3. Click the green **New issue** button.
4. Fill in:
   - **Title**: A short, descriptive summary.
   - **Description**: Detailed steps to reproduce a bug, or an explanation of the feature.
5. You can assign reviewers, labels, or milestones on the right side.
6. Click **Submit new issue**.

## 2. Creating a New Branch & Pushing Features

It's best practice to create a new branch for every feature or bug fix so `main` stays clean.

1. **Ensure you are on the `main` branch and it is up to date:**
   ```bash
   git checkout main
   git pull origin main
   ```
2. **Create and switch to a new branch:**
   ```bash
   git checkout -b feature/my-new-feature
   ```
3. **Make your code changes, then add and commit them:**
   ```bash
   git add .
   git commit -m "Add my new feature"
   ```
4. **Push the new branch to GitHub:**
   ```bash
   git push origin feature/my-new-feature
   ```
5. **Open a Pull Request:** Go to GitHub, and it will prompt you to create a Pull Request from your new branch into `main`.

## 3. Patch Work and Version Control Using GitHub

Patching generally means fixing bugs or saving partial work.

- **Creating a patch (Diff):** If you want to share uncommitted changes without pushing a branch:
  ```bash
  git diff > my-changes.patch
  ```
- **Applying a patch:**
  ```bash
  git apply my-changes.patch
  ```
- **Stashing:** To temporarily save changes without committing (e.g., to switch branches quickly):
  ```bash
  # Save changes
  git stash

  # Restore changes later
  git stash pop
  ```

## 4. How to Integrate a Database in GitHub

GitHub itself **does not host databases**. Instead, you commit code that connects to a database, and you handle the database locally or in a cloud provider (e.g., AWS, Supabase, MongoDB Atlas).

**Best Practices for Databases in Git/GitHub:**
1. **Never commit sensitive credentials** (like database URLs or passwords).
2. Store these credentials in an `.env` file. You already have an `.env.example` and `.gitignore` file which is perfect.
3. **Use Migrations**: Use an ORM (like Alembic for Python/SQLAlchemy or Prisma for Node.js) to keep track of database schema changes. Commit your migration files so your team can replicate the database structure.

## 5. Use of Docker Here

Docker allows you to package your frontend, backend, and even a database into isolated containers so they run the exact same way on every machine.

Currently, this repository does **not** contain Docker files (no `Dockerfile` or `docker-compose.yml`). 

**How you would use Docker here:**
1. **Create a `Dockerfile`** in the `backend` to define the Python environment and its dependencies.
2. **Create a `Dockerfile`** in the `frontend` if it's a Node/React app.
3. **Create a `docker-compose.yml`** in the root directory to spin up the backend, frontend, and a Database (e.g., PostgreSQL or Redis) all at once.

*Example `docker-compose.yml` concept:*
```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
  db:
    image: postgres:15
    environment:
      POSTGRES_PASSWORD: mysecretpassword
```

## 6. SCM and CI (Continuous Integration) Context

**Where and what SCM has happened:**
Your Source Code Management (SCM) is handled by Git. Currently, running `git status` shows that your local repository is on branch `main` and is up to date and clean. This means your previous SCM operations (commits, pulls) have kept everything in sync with the upstream remote.

**Regarding CI (Continuous Integration):**
Currently, **there is NO Continuous Integration (CI) set up in this repository**. 
Under typical circumstances, GitHub Actions are stored in the `.github/workflows/` directory. That directory does not exist in your local code. 

**What you can do to add CI:**
You can automate tasks like testing and linting whenever someone pushes code. To do this, you would create a file like `.github/workflows/ci.yml`:

```yaml
name: CI
on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: "3.10"
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    - name: Run tests
      run: |
        # your test command here
        python -m pytest
```
