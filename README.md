# Auto-Playwright Testing Framework

An intelligent, end-to-end testing framework built with Python and Playwright for automated web application testing and analysis.

## 🎯 Project Overview

This project provides a comprehensive suite of tools for automated web testing, including:
- **Intelligent Web Crawler & Analyzer** - Automatically discovers and captures all pages
- **Functional Button Tester** - Validates interactive elements are working
- **Authentication Handler** - Smart login detection and form filling
- **Screenshot Capture** - Full-page visual documentation

## 📁 Project Structure

```
auto-playwright/
├── app/
│   ├── app.py                  # Main test automation script
│   ├── executor.py             # Test execution engine
│   ├── test_case_writer.py     # Test case generation (placeholder)
│   └── analyzer/
│       ├── analyzer.py         # Intelligent website crawler
│       └── screenshots/        # Captured screenshots storage
├── test_page/                  # Sample email marketing portal (MailFlow)
│   ├── index.html              # Landing page
│   ├── login.html              # Authentication page
│   ├── dashboard.html          # Main dashboard
│   ├── campaigns.html          # Email campaigns management
│   ├── subscribers.html        # Subscriber list
│   └── assets/
│       ├── css/style.css       # Shared styles
│       └── js/main.js          # Shared JavaScript
└── venv/                       # Python virtual environment
```

## 🚀 Features

### 1. **Main Test Automation (`app.py`)**
The primary testing script that:
- Navigates through the complete user flow (Landing → Login → Dashboard)
- Fills login forms with test credentials
- Tests all navigation links and buttons for functionality
- Validates that buttons actually perform actions (not just clickable)
- Tests pages: Dashboard, Campaigns, Subscribers
- Logs detailed test results with ✓/✗ status indicators

**Key Capabilities:**
- Detects FUNCTIONAL vs INACTIVE buttons
- Tests navigation, forms, search, and export features
- Validates authentication flow
- Checks for modals, notifications, and URL changes

### 2. **Intelligent Website Analyzer (`analyzer/analyzer.py`)**
A zero-knowledge crawler that:
- **No Prior Knowledge Required** - Works with any website structure
- **Smart Authentication** - Automatically detects and handles login forms
- **Deep Crawling** - Discovers all pages by following links recursively
- **Full Screenshot Capture** - Documents every page state
- **Interaction Logging** - Tracks all authentication attempts

**How It Works:**
1. Starts from a given URL (no hardcoded knowledge)
2. Extracts all navigation elements (links, buttons)
3. Detects login forms automatically
4. Tries multiple generic credentials
5. Captures screenshots of all discovered pages
6. Recursively crawls to all linked pages

**Authentication Detection:**
- Identifies email/username + password fields
- Attempts login with test credentials:
  - `demo@mailflow.app / password123`
  - `admin / admin`
  - `test / test`
  - `demo / demo`
- Validates successful login by URL change

### 3. **Sample Web Application (test_page/)**
A complete email marketing analytics portal with:
- **Landing Page** - Marketing site with features and CTAs
- **Login Page** - Authenticated access with validation
- **Dashboard** - Email campaign metrics and statistics
- **Campaigns** - Email campaign management interface
- **Subscribers** - Subscriber list with search functionality

**Tech Stack:**
- Modern dark theme with glassmorphism effects
- CSS animations and transitions
- Responsive design
- Client-side form validation
- Page loader and button loading states

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Clone or navigate to the project directory:**
```bash
cd /Users/apple/Documents/projects/python/auto-playwright
```

2. **Create and activate virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows
```

3. **Install dependencies:**
```bash
pip install playwright
playwright install chromium
```

## 📖 Usage

### Run Main Test Suite
Tests the complete user flow with functional button validation:
```bash
python app/app.py
```

**Output includes:**
- Login flow validation
- Dashboard element testing
- Navigation link functionality
- Button interaction testing
- Detailed pass/fail logs

### Run Website Analyzer
Crawls entire website and captures screenshots:
```bash
python app/analyzer/analyzer.py
```

**Features:**
- Automatically handles authentication
- Discovers all pages dynamically
- Captures full-page screenshots
- Saves to `app/analyzer/screenshots/`

**Customize the target URL:**
Edit `analyzer.py` line 258:
```python
website_url = "file:///path/to/your/website/index.html"
# or
website_url = "https://example.com"
```

## 🧪 Testing Approach

### Button Functionality Testing
The framework distinguishes between:
- **FUNCTIONAL** ✓ - Button performs an action (navigation, modal, state change)
- **INACTIVE** ✗ - Button is clickable but does nothing

**Detection Methods:**
- URL change after click
- Modal/dialog appearance
- Notification/toast messages
- Content changes in DOM

### Test Coverage
- ✓ Navigation links (Dashboard, Campaigns, Subscribers, Analytics, Settings)
- ✓ Action buttons (Create Campaign, Add Subscriber, Export CSV)
- ✓ Form submissions (Login, Search)
- ✓ Table interactions (Report, Edit, Pause actions)
- ✓ Sign Out functionality

## 📸 Screenshot Capture

Screenshots are saved with organized naming:
```
001_index_fullpage_20251126_143022.png
002_login_fullpage_20251126_143025.png
003_dashboard_fullpage_20251126_143028.png
```

Format: `{count}_{page_name}_fullpage_{timestamp}.png`

## 🔧 Configuration

### Headless Mode
Toggle browser visibility for debugging:
```python
# In analyzer.py
analyzer = WebsiteAnalyzer(website_url, headless=False)  # Visible
analyzer = WebsiteAnalyzer(website_url, headless=True)   # Headless
```

### Slow Motion
Adjust automation speed:
```python
browser = p.chromium.launch(headless=False, slow_mo=500)  # 500ms delay
```

### Test Credentials
Customize in `analyzer.py`:
```python
self.test_credentials = [
    {"username": "your_email@example.com", "password": "your_password"},
    # Add more credentials
]
```

## 📊 Output Examples

### Test Execution Output
```
✓ Successfully logged in and navigated to dashboard!

TESTING DASHBOARD FUNCTIONAL BUTTONS
============================================================

Testing Sidebar Navigation:
  ✓ Campaigns link: FUNCTIONAL (navigated to campaigns page)
  ✓ Subscribers link: FUNCTIONAL (navigated to subscribers page)
  ✗ Analytics link: INACTIVE (clicked but no action/navigation)
  ✗ Settings link: INACTIVE (clicked but no action/navigation)

Testing Action Buttons:
  ✗ '+ New Campaign' button: INACTIVE (no action)
  ✓ 'View All' link: FUNCTIONAL (navigated to campaigns.html)
```

### Analyzer Output
```
🚀 INTELLIGENT WEBSITE ANALYZER STARTED
============================================================
Target URL: file:///.../test_page/index.html

🌐 Visiting: file:///.../test_page/index.html
  📸 Capturing screenshots for: index
     Page height: 1200px, Viewport: 1080px
     ✓ Saved: 001_index_fullpage_20251126_143022.png

  🔍 Discovering navigation elements...
  Found 5 navigation elements, 2 new pages

🔐 Login form detected! Attempting to authenticate...
     ✓ Filled username: demo@mailflow.app
     ✓ Filled password: ********
     ✓ Clicked submit button
     ✅ Login successful! Navigated to dashboard.html

✅ ANALYSIS COMPLETE
Total pages visited: 5
Total screenshots captured: 5
```

## 🎨 Sample Application Features

### MailFlow Email Marketing Portal
- **Modern UI** - Dark theme with gradient accents
- **Responsive Design** - Works on all screen sizes
- **Interactive Elements** - Buttons, forms, and navigation
- **Analytics Dashboard** - Email campaign metrics
- **Campaign Management** - Create and track email blasts
- **Subscriber Management** - View and manage audience

## 🔒 Security Note

This is a testing framework with hardcoded test credentials. **Do not use in production or with real credentials.**

## 🐛 Troubleshooting

### Browser not launching
```bash
playwright install chromium
```

### Import errors
```bash
pip install --upgrade playwright
```

### Screenshots not saving
Ensure the analyzer directory exists:
```bash
mkdir -p app/analyzer/screenshots
```

## 📝 Development Notes

- **app.py & executor.py** are currently identical - executor.py is prepared for future test execution enhancements
- **test_case_writer.py** is a placeholder for future test case generation features
- The framework is designed to work with any website, not just the included sample

## 🚧 Future Enhancements

- [ ] Test case auto-generation
- [ ] HTML test reports
- [ ] Performance metrics capture
- [ ] CI/CD integration
- [ ] Parallel test execution
- [ ] Visual regression testing
- [ ] API testing integration

## 📄 License

This is a testing framework for educational and development purposes.

## 🤝 Contributing

This is a personal project. Feel free to fork and customize for your needs.

---

**Built with Python & Playwright** 🎭
