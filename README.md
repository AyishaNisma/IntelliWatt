# IntelliWatt - AI Powered Smart Campus Energy Management System

IntelliWatt is an AI-powered smart campus energy management platform designed to monitor, analyze, predict, and optimize energy consumption across university departments. It helps institutions track electricity usage, carbon emissions, sustainability performance, and ESG impact through a role-based web platform.

## Project Overview

Universities consume a large amount of electricity across classrooms, hostels, laboratories, libraries, auditoriums, and administrative blocks. Manual energy monitoring makes it difficult to identify high-consumption areas and reduce wastage.

IntelliWatt solves this problem by providing:

- Department-wise energy monitoring
- Machine learning based energy consumption prediction
- Carbon emission tracking
- ESG impact reporting
- Smart campus energy map
- Wattson AI assistant for sustainability insights
- Role-based access for Admin, Faculty, and Students

## Key Features

### 1. Role-Based Access System

IntelliWatt supports three user roles:

#### Admin / Sustainability Officer
- Access dashboard
- Access ML prediction
- Access analytics
- Access campus map
- Access ESG report
- Download PDF report
- Use Wattson AI assistant

#### Faculty
- Access dashboard
- Access ML prediction
- Access analytics
- Access campus map
- Use Wattson AI assistant

#### Student
- Access campus energy map
- Use Wattson AI assistant
- View sustainability awareness insights

### 2. Dashboard

The dashboard provides a real-time overview of campus energy data, including:

- Total energy consumption
- Carbon emissions
- Sustainability score
- Highest usage department
- Monthly energy trends
- Department-wise usage insights

### 3. Energy Prediction

The prediction module uses a trained machine learning model to estimate future energy consumption based on:

- Month
- Department
- Occupancy
- Working days
- Previous month consumption

### 4. Analytics

The analytics page provides visual insights such as:

- Department-wise energy consumption
- Carbon footprint analysis
- Occupancy patterns
- Sustainability trends
- High-consumption blocks

### 5. Campus Energy Map

The campus map acts as a digital twin of the university campus. It shows department-wise energy usage, carbon emissions, occupancy, and sustainability status.

### 6. ESG Impact Report

The ESG report summarizes:

- Energy usage
- Carbon emissions
- Sustainability score
- Department-wise findings
- Optimization recommendations
- Potential energy savings

Admins can also download the ESG report as a PDF.

### 7. Wattson AI Assistant

Wattson AI is an AI assistant that answers questions related to:

- Campus energy usage
- Carbon footprint
- Sustainability
- ESG reporting
- Department-wise optimization

It uses project data as context and generates clean sustainability insights.

## Tech Stack

### Frontend
- HTML
- CSS
- JavaScript
- Chart.js
- Lucide Icons

### Backend
- Python
- Flask

### Machine Learning
- Pandas
- Scikit-learn
- Random Forest Regressor
- Joblib

### AI Integration
- Groq API

### Report Generation
- FPDF

### Data Storage
- CSV dataset
- Local JSON file for prototype user authentication

## Project Structure

```text
IntelliWatt/
│
├── app.py
├── data_utils.py
├── train_model.py
├── expand_dataset.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── expanded_campus_energy_dataset.csv
│
├── model/
│   ├── energy_model.pkl
│   └── model_info.pkl
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
│
└── templates/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── prediction.html
    ├── analytics.html
    ├── campus.html
    ├── report.html
    ├── wattson.html
    └── access_denied.html