# 🎓 CampusConnect

A centralized digital campus support platform designed to simplify access to academic services, college information, student support, and administrative resources.

<p align="center">

### 🚀 Live Demo

**[Open GNIT College Help Desk](https://campus-connectt.streamlit.app)**

</p>

---

## 📖 Overview

**GNIT College Help Desk (CampusConnect)** is a web-based campus support application developed using Python and Streamlit. It provides students, faculty members, and administrators with a unified platform to access academic services, campus information, and support resources.

The application combines traditional college help desk functionality with AI-powered assistance, voice interaction, role-based authentication, and centralized campus information management.

Its objective is to make college-related information more accessible, reduce the complexity of accessing academic services, and improve the overall digital campus experience.

---

## ✨ Key Features

### 👨‍🎓 Student Portal
- Student registration and authentication
- Student profile management
- Access to academic information
- Attendance information
- Timetable access
- Assignment management
- Assignment submission support
- Library information
- Campus announcements
- Important academic dates
- Student support services

### 👩‍🏫 Faculty Portal
- Faculty registration and access requests
- Faculty authentication
- Faculty directory
- Faculty-related academic services
- Role-based access permissions
- Administrator approval workflow

### 🔐 Administrator Dashboard
- Secure administrator login
- Student account management
- Faculty access approval
- Campus information management
- Announcement management
- Academic information administration
- User and access control
- Administrative management tools

### 🤖 AI-Powered Help Desk
- AI-powered college assistance
- Natural-language question answering
- Academic and campus-related queries
- Multilingual interaction support
- Contextual responses
- AI integration using Groq API

### 🎙️ Voice Assistant
- Voice-based interaction
- Audio transcription
- Speech-related assistance
- Voice-enabled student queries
- Accessible interaction capabilities

### 🏫 Campus Information
- About the college
- Mission and vision
- College history
- Frequently asked questions
- Faculty information
- Campus announcements
- Placement information
- Important dates and holidays

### 📚 Academic Services
- Academic timetable
- Attendance-related information
- Assignments
- Submission support
- Library services
- Academic resources
- Student assistance

### 🔒 Account Security
- Password hashing
- Secure authentication
- Role-based access control
- Faculty approval system
- Password reset functionality
- Account management
- Protected administrative access

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web application framework |
| SQLite | Local database storage |
| Turso / libSQL | Cloud database integration |
| Groq API | AI-powered responses and audio processing |
| Pandas | Data processing |
| HTML | UI structure and rendering |
| CSS | Interface customization |
| SMTP | Email functionality |
| Git | Version control |
| GitHub | Source code repository |
| Streamlit Community Cloud | Cloud deployment |

---

## 🏗️ System Architecture

```text
                       ┌──────────────────────┐
                       │    Streamlit UI      │
                       │  Web Application     │
                       └──────────┬───────────┘
                                  │
                       ┌──────────▼───────────┐
                       │ Authentication Layer │
                       │ Student / Faculty /  │
                       │ Administrator        │
                       └──────────┬───────────┘
                                  │
              ┌───────────────────┼───────────────────┐
              │                   │                   │
     ┌────────▼────────┐ ┌────────▼────────┐ ┌────────▼────────┐
     │ Academic Services│ │ Campus Services │ │ AI Help Desk   │
     │                 │ │                 │ │                │
     │ Attendance      │ │ Faculty         │ │ AI Chat        │
     │ Timetable       │ │ Announcements   │ │ Voice Input    │
     │ Assignments     │ │ Library         │ │ Transcription  │
     │ Submissions     │ │ Placement       │ │ AI Responses   │
     └────────┬────────┘ └────────┬────────┘ └────────┬────────┘
              │                   │                   │
              └───────────────────┼───────────────────┘
                                  │
                       ┌──────────▼───────────┐
                       │   Database Layer    │
                       │ SQLite / Turso      │
                       └─────────────────────┘
```

---

## 📂 Project Structure

```text
CampusConnect/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── faqs.csv
├── campus_images/
├── screenshots/
│
├── students.db
│
└── README.md
```

> The actual project structure may include additional files or directories depending on the local configuration and development environment.

---

## 🚀 Installation & Setup

Follow these steps to run the application locally.

### Prerequisites

Ensure that the following are installed:

- Python 3.9 or higher
- pip
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Abhi5hekkumar/CampusConnect.git
```

### 2. Navigate to the Project Directory

```bash
cd CampusConnect
```

### 3. Create a Virtual Environment

#### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Windows

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Example configuration:

```env
GROQ_API_KEY=your_groq_api_key

ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD=your_secure_admin_password

TURSO_DATABASE_URL=your_turso_database_url
TURSO_AUTH_TOKEN=your_turso_auth_token
```

Configure only the services you intend to use.

> ⚠️ Never commit API keys, database credentials, authentication tokens, passwords, `.env` files, or sensitive student data to GitHub.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will be available locally at:

```text
http://localhost:8501
```

---

## ⚙️ Configuration

The application supports configuration through environment variables or Streamlit Cloud Secrets.

| Variable | Description | Required |
|---|---|---|
| `GROQ_API_KEY` | Enables AI responses and supported audio transcription functionality | Optional |
| `ADMIN_USERNAME` | Administrator username | Required for configured admin account |
| `ADMIN_PASSWORD` | Administrator password | Required for configured admin account |
| `TURSO_DATABASE_URL` | Turso database connection URL | Optional |
| `TURSO_AUTH_TOKEN` | Turso authentication token | Optional |
| `SMTP_*` | Email configuration for supported email features | Optional |

### Database Configuration

The application supports two database configurations:

**SQLite**
- Local database storage
- Suitable for development and testing
- Uses the `students.db` database file

**Turso / libSQL**
- Cloud database support
- Suitable for cloud deployment
- Configured using database URL and authentication token

When Turso credentials are not configured, the application uses local SQLite.

---

## ☁️ Deployment

The application is deployed using **Streamlit Community Cloud**.

### Deployment Process

1. Push the project to GitHub.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Sign in using your GitHub account.
4. Connect your repository.
5. Select the repository:

   `Abhi5hekkumar/CampusConnect`

6. Select the deployment branch:

   `main`

7. Set the main application file:

   `app.py`

8. Configure application secrets under the app settings.
9. Deploy the application.

### 🌐 Live Application

**[https://campus-connectt.streamlit.app](https://campus-connectt.streamlit.app)**

---

## 🗄️ Database Management

The application uses a database layer designed to support both local and cloud database environments.

### SQLite
- Local storage
- Development environment support
- Database file: `students.db`

### Turso / libSQL
- Cloud-hosted database support
- Remote database connectivity
- Authentication through environment variables

The application uses schema initialization and database checks to support existing data while minimizing unnecessary database recreation.

> Always maintain a backup of your database before making significant updates.

---

## 🔐 Security Considerations

- Password
