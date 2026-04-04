# 🎓 AI Exam Correction System - Startup Guide

Here is your quick reference guide for starting up your AI Agent project. Keep this handy for whenever you need to restart the application or set it up on a new machine!

## 🚀 First-Time Setup
If you are running this project for the very first time on a machine, you need to follow these steps to install the Python requirements and get the database seeded.

### 1. Open PowerShell to the Project Directory
Start by navigating to your project root folder:
```powershell
cd "c:\Users\vishv\OneDrive\Desktop\AI Project"
```

### 2. Create and Activate the Virtual Environment
This keeps your project dependencies isolated from the rest of your system:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
> [!NOTE]
> You should see `(venv)` appear at the beginning of your command prompt, indicating the virtual environment is active.

### 3. Install Requirements & NLP Models
Install the necessary Python libraries and the spaCy language model required for the AI evaluator:
```powershell
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Configure Your Environment Variables
You must connect your app to a real Database and an Email provider. Here is exactly how to do this:

#### 🔑 Step A: Initialize MongoDB Atlas (The Database)
1. **Create an Account**: Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register) and create a free account.
2. **Deploy a Free Cluster**: Choose "M0 Free" as your cluster tier, select a provider (like AWS), and click "Create".
3. **Security Quickstart**:
   - **Create a User**: Pick a username and use a generated secure password. **Copy this password somewhere safe!**
   - **Add IP Address**: For the IP Access List, choose "Allow Access from Anywhere" (`0.0.0.0/0`) so you can connect from your local laptop and eventual server. Click "Finish and Close".
4. **Get Connection String**:
   - Go to "Database" in the left sidebar and click "Connect".
   - Click "Drivers" (or "Connect your application").
   - Copy the string that looks like `mongodb+srv://<username>:<password>@cluster0.abcde.mongodb.net/?retryWrites=true&w=majority`.
5. **Update `.env`**:
   - Open your `backend\.env` file.
   - Paste the connection string into `MONGO_URI`.
   - Carefully replace `<username>` and `<password>` with the credentials you made in step 3. 🚨 **Make sure you don't delete the random cluster ID (e.g., `cluster0.xxxx.mongodb.net`)!**

#### 📧 Step B: Setup Gmail SMTP (For Emails & OTPs)
You cannot use your normal Gmail password. You must generate an App Password.
1. **Enable 2-Step Verification**: Go to your [Google Account Settings](https://myaccount.google.com/security) and ensure 2-Step Verification is ON.
2. **Create App Password**:
   - Go to [App Passwords](https://myaccount.google.com/apppasswords).
   - Name the app (e.g., "AI Exam System") and click "Create".
   - Google will display a 16-character password (e.g., `abcd efgh ijkl mnop`).
3. **Update `.env`**:
   - In your `.env` file, set `SMTP_USER` to your Gmail address.
   - Set `SMTP_PASS` to the 16-character password without spaces.

#### 🔐 Step C: Finalize Secrets
Change `JWT_SECRET` and `SECRET_KEY` in the `.env` file to any random, long strings (e.g., `my-super-secret-key-1234!`).

### 5. Seed the Database
Run the seed script to create the initial Admin, Faculty, and Student accounts:
```powershell
cd backend
python seed.py
```

### 6. Start the Flask Server
Finally, start your application!
```powershell
python app.py
```
> [!TIP]
> Your server is now actively running over **http://localhost:5000**. Open this in your browser to view the application!

---

## 👥 Managing Users
You now have two ways to log into the application:

1. **Pre-Seeded Sample Accounts**:
   I have created an extensive set of pre-seeded accounts configured directly in your MongoDB Database. Check the **Sample Users** tab/artifact to see all the available credentials for Admin, Faculty, and Students to test out the application!
2. **Registration System**:
   A fully functional Registration Page has been integrated into the frontend (`register.html`) and backend API. Anyone can now create a new Faculty, Admin, or Student account directly from the main login screen.

---

## 🔄 Daily Restart Guide
Whenever you close your terminal or restart your computer, you only need a few steps to get up and running again. 

### 1. Open PowerShell and Navigate
```powershell
cd "c:\Users\vishv\OneDrive\Desktop\AI Project"
```

### 2. Reactivate the Virtual Environment
You always need to re-enter the virtual environment:
```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Start the Server
Head to the backend folder and start up Flask:
```powershell
cd backend
python app.py
```

> [!WARNING]
> Keep the terminal window active! The backend stops if you close this window. To restart it while making code changes, press `Ctrl + C` to stop the server, then run `python app.py` again.

---

## 📝 The AI Grading Workflow

The primary feature of this application is the seamless AI OCR Evaluation pipeline. Here is exactly how papers go from upload to student dashboards:

### 1. Faculty Evaluation & Verification
Once an exam is created and a student's paper is uploaded, Faculty initiate the process from their dashboard:
- Faculty navigate to the **Evaluate** tab, select a submission, and run the AI Evaluation. The Tesseract OCR Engine and SpaCy NLP models will grade the paper based on the Answer Key.
- Faculty then jump to the **Verify Marks** tab. They simply select the exam and the evaluated student. The UI automatically displays the AI's step-by-step scoring logic, rationale, and a breakdown of found/missing keywords. Faculty can unconditionally override any mark before clicking **Approve & Verify**.

### 2. Admin Publishing
Even after verification, students cannot see their marks yet. The Exam Committee (Admin) holds publishing power.
- Admins navigate to the **Publish Results** tab on their dashboard.
- They will instantly see all active exams broken down by Course Code. Inside each exam block is a clear, tabular breakdown of exactly which students scored what and their publication status.
- Once the Admin clicks **Publish to Students**, the verified marks become permanently linked to the students, allowing them to finally view their graded papers!
