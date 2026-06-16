# DiabetesMirror

DiabetesMirror is a full-stack MVP public health dashboard for clinics in underserved areas. It uses CDC PLACES surveillance data to estimate county-level diabetes risk and explain the main community-level drivers.

## Project Structure

```text
diabetesmirror/
  backend/
  frontend/
```

## Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs at `http://localhost:8000`.

Available endpoints:

```text
GET /
GET /api/risk-score?state=GA&county=Fulton
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The dashboard runs at `http://localhost:5173`.

## Data Source

The backend fetches county metrics from the CDC PLACES Socrata API:

```text
https://data.cdc.gov/resource/cwsq-ngmh.json
```

For this MVP, county estimates are calculated by averaging tract-level CDC PLACES values for:

- Diagnosed diabetes among adults
- Obesity among adults
- Physical inactivity among adults
- Current lack of health insurance among adults aged 18-64 years
- Visits to doctor for routine checkup within the past year among adults

The risk score formula is:

```text
diabetes * 0.35 +
obesity * 0.25 +
inactivity * 0.20 +
uninsured * 0.15 -
checkup * 0.05
```
# diabetesmirror
