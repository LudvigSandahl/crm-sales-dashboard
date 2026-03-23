# CRM Sales Dashboard

A Flask web application that integrates with a CRM system via REST API 
to visualize sales data.

## About
This project was built as a technical case for Lime Technologies, showcasing how CRM data can be extracted, processed and visualized in a web application.

## Features
- **Average Deal Value** — Calculates and displays the average value of won deals for the previous calendar year, along with total revenue and number of deals
- **Deals per Month** — Bar chart showing the number of won deals per month for the previous calendar year
- **Value per Customer** — Horizontal bar chart and table showing total deal value per customer for the previous calendar year
- **Customer Classification** — Classifies all companies as Active, Prospect, Ex-customer or Not Interested based on their purchase history, visualized with a doughnut chart and color-coded table

## Tech Stack
- Python 3.12
- Flask
- Lime CRM REST API
- Chart.js
- Bootstrap 4

## Setup
1. Clone the repository
2. Create a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
3. Install dependencies:
```bash
pip install .
```
4. Add your Lime CRM API key in `app.py`:
```python
"x-api-key": "YOUR_API_KEY_HERE"
```
5. Run the application:
```bash
python3 app.py
```
6. Open `http://localhost:5000` in your browser

## Notes
This app requires a valid Lime CRM API key to fetch data. The application was built and tested against the Lime CRM REST API.