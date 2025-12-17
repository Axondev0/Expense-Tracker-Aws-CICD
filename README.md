#  Expense Tracker

A desktop expense tracking application built with Python and Flet, featuring budget management, visual analytics, and data export capabilities.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Flet](https://img.shields.io/badge/Flet-GUI-purple.svg)

## 📸 Features

- **Track Expenses**: Add, categorize, and manage personal expenses
- **Budget Management**: Set monthly budgets with visual progress tracking and alerts
- **Data Visualization**: Interactive pie charts and bar graphs for spending analysis
- **CSV Export**: Export expense data for external analysis
- **Dark/Light Theme**: Toggle between themes for comfortable viewing
- **Data Persistence**: Automatic saving to local JSON files
- **Month Filtering**: View expenses by specific months

## 🛠️ Tech Stack

- **Language**: Python 3.10+
- **GUI Framework**: Flet (Flutter-based UI for Python)
- **Data Storage**: JSON files (local persistence)
- **Charts**: Flet's built-in charting components

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/Axondev0/Expense-tracker.git
cd Expense-tracker
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python main.py
```

## 📊 Usage

### Adding Expenses
1. Enter expense title, amount, and category
2. Pick a date using the date picker
3. Click "Add" to save

### Budget Tracking
1. Set your monthly budget in the budget input field
2. Click "Save Budget"
3. Monitor your spending with the progress bar
4. Get visual alerts when approaching or exceeding budget

### Filtering & Analysis
- Use the month dropdown to filter expenses
- View spending distribution in pie chart
- Analyze category trends with bar chart

### Exporting Data
- Click "📊 Export to CSV" to download expense data

## 📁 Project Structure
```
Expense-tracker/
├── main.py              # Main application file
├── expenses.json        # Expense data (auto-generated)
├── budget.json          # Budget settings (auto-generated)
└── requirements.txt     # Python dependencies
```

## 🎓 What I Learned

- Building cross-platform desktop GUIs with Flet
- Managing application state and data persistence
- Creating responsive, interactive data visualizations
- Handling user input validation and error management
- Working with JSON for data storage
- Implementing budget tracking logic with visual feedback

## 🔮 Future Improvements

- [ ] Add database support (SQLite/PostgreSQL)
- [ ] Implement user authentication
- [ ] Add recurring expense tracking
- [ ] Create mobile app version
- [ ] Fix and enable email reporting feature
- [ ] Multi-currency support
- [ ] Receipt image attachments

## 📝 Requirements
```
flet>=0.10.0
```

## 📄 License

This project is open source and available under the MIT License.

---

**Note**: This is a learning project built while exploring Python GUI development and data management. It demonstrates practical skills in desktop application development and user interface design.
