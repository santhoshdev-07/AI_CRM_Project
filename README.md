# 🚀 AI-Powered CRM Platform

An AI-powered Customer Relationship Management (CRM) platform built with **FastAPI** and **PostgreSQL** to streamline lead management, customer interactions, and sales workflows. The platform leverages **Google Gemini AI** to automate email generation and provide intelligent lead scoring, enabling businesses to improve productivity and customer engagement.

---

## ✨ Features

- 👥 User Authentication & Authorization
- 📋 Lead Management (CRUD)
- 🤝 Customer Management
- 📞 Follow-up Management
- 📊 Dashboard Analytics
- 🔍 Search & Filter Leads
- ✉️ AI-Powered Email Generation
- 🎯 AI Lead Scoring
- 🔐 RESTful API Architecture

---

## 🛠️ Tech Stack

### Backend
- FastAPI
- Python
- SQLAlchemy ORM
- Pydantic

### Database
- PostgreSQL

### AI
- Google Gemini API

### Tools
- Git
- GitHub
- Postman

---

## 📂 Project Structure

```
AI-Powered-CRM/
│
├── app/
│   ├── api/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── database/
│   ├── utils/
│   └── main.py
│
├── requirements.txt
├── .env
└── README.md
```

---

## ⚙️ Installation

### Clone the repository

```bash
git clone https://github.com/yourusername/AI-Powered-CRM.git
```

### Navigate to the project

```bash
cd AI-Powered-CRM
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the virtual environment

Windows

```bash
.venv\Scripts\activate
```

Linux / macOS

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file.

```env
DATABASE_URL=your_postgresql_database_url
GEMINI_API_KEY=your_gemini_api_key
```

### Run the application

```bash
uvicorn app.main:app --reload
```

---

## 📖 API Documentation

FastAPI automatically generates API documentation.

Swagger UI

```
http://127.0.0.1:8000/docs
```

ReDoc

```
http://127.0.0.1:8000/redoc
```

---

## 📸 Screenshots

> Add screenshots here

- Login Page
- Dashboard
- Lead Management
- Customer Management
- AI Email Generator
- Swagger Documentation

---

## 🚀 Future Enhancements

- 📅 Meeting Scheduler
- 📈 Sales Pipeline (Kanban Board)
- 🤖 AI Chat Assistant
- 📧 Automated Follow-up Emails
- 📱 Mobile Responsive UI
- ☁️ Docker Deployment
- ☁️ AWS Deployment

---

## 💡 Why This Project?

Managing customer relationships manually can be time-consuming. This CRM platform simplifies lead and customer management by combining modern backend development with Generative AI to automate repetitive tasks and provide actionable insights.

---

## 👨‍💻 Author

**Santhosh M**

📧 your-email@example.com

💼 LinkedIn: https://linkedin.com/in/your-linkedin

⭐ If you found this project useful, consider giving it a star!
