from typing import Any

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


CDC_PLACES_URL = "https://data.cdc.gov/resource/cwsq-ngmh.json"

MEASURE_IDS = {
    "diabetes": {
        "id": "DIABETES",
        "label": "Diagnosed diabetes among adults",
        "risk_factor": True,
    },
    "obesity": {
        "id": "OBESITY",
        "label": "Obesity among adults",
        "risk_factor": True,
    },
    "inactivity": {
        "id": "LPA",
        "label": "Physical inactivity among adults",
        "source_label": "No leisure-time physical activity among adults",
        "risk_factor": True,
    },
    "uninsured": {
        "id": "ACCESS2",
        "label": "Current lack of health insurance among adults aged 18-64 years",
        "risk_factor": True,
    },
    "checkup": {
        "id": "CHECKUP",
        "label": "Visits to doctor for routine checkup within the past year among adults",
        "risk_factor": False,
    },
}

RISK_WEIGHTS = {
    "diabetes": 0.35,
    "obesity": 0.25,
    "inactivity": 0.20,
    "uninsured": 0.15,
    "checkup": -0.05,
}


app = FastAPI(title="DiabetesMirror API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def api_status() -> dict[str, str]:
    return {"status": "ok", "service": "DiabetesMirror API"}


@app.get("/api/risk-score")
def risk_score(
    state: str = Query(..., min_length=2, max_length=2, description="Two-letter state abbreviation"),
    county: str = Query(..., min_length=1, description="County name, for example Fulton"),
) -> dict[str, Any]:
    state_abbr = state.strip().upper()
    county_name = normalize_county_name(county)
    rows = fetch_county_metrics(state_abbr, county_name)

    if not rows:
        raise HTTPException(
            status_code=404,
            detail=f"No CDC PLACES data found for {county_name} County, {state_abbr}.",
        )

    metrics = build_metrics(rows)
    missing_metrics = [key for key, value in metrics.items() if value["value"] is None]
    if missing_metrics:
        missing = ", ".join(missing_metrics)
        raise HTTPException(
            status_code=502,
            detail=f"CDC PLACES response was missing required metric(s): {missing}.",
        )

    values = {key: metric["value"] for key, metric in metrics.items()}
    score = (
        values["diabetes"] * RISK_WEIGHTS["diabetes"]
        + values["obesity"] * RISK_WEIGHTS["obesity"]
        + values["inactivity"] * RISK_WEIGHTS["inactivity"]
        + values["uninsured"] * RISK_WEIGHTS["uninsured"]
        + values["checkup"] * RISK_WEIGHTS["checkup"]
    )

    return {
        "county": f"{county_name} County",
        "state": state_abbr,
        "metrics": metrics,
        "risk_score": round(score, 2),
        "risk_level": risk_level(score),
        "key_drivers": key_drivers(metrics),
        "recommendations": recommendations(metrics),
    }


def normalize_county_name(county: str) -> str:
    cleaned = " ".join(county.strip().split())
    if cleaned.lower().endswith(" county"):
        cleaned = cleaned[:-7].strip()
    return cleaned.title()


def fetch_county_metrics(state: str, county: str) -> list[dict[str, Any]]:
    measure_ids = ",".join(f'"{config["id"]}"' for config in MEASURE_IDS.values())
    params = {
        "$select": "measureid,measure,avg(data_value)",
        "$where": f'stateabbr="{state}" AND countyname="{county}" AND measureid in({measure_ids})',
        "$group": "measureid,measure",
        "$limit": 5000,
    }

    try:
        response = requests.get(CDC_PLACES_URL, params=params, timeout=12)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail="Unable to fetch CDC PLACES data.") from exc

    return response.json()


def build_metrics(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    rows_by_measure_id = {row.get("measureid"): row for row in rows}
    metrics: dict[str, dict[str, Any]] = {}

    for key, config in MEASURE_IDS.items():
        row = rows_by_measure_id.get(config["id"], {})
        raw_value = row.get("avg_data_value")
        metrics[key] = {
            "label": config["label"],
            "source_label": config.get("source_label", row.get("measure", config["label"])),
            "value": round(float(raw_value), 1) if raw_value is not None else None,
            "unit": "%",
        }

    return metrics


def risk_level(score: float) -> str:
    if score >= 20:
        return "High"
    if score >= 12:
        return "Medium"
    return "Low"


def key_drivers(metrics: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    driver_scores = []
    for key, config in MEASURE_IDS.items():
        if not config["risk_factor"]:
            continue
        metric = metrics[key]
        driver_scores.append(
            {
                "name": metric["label"],
                "metric": key,
                "value": metric["value"],
                "unit": metric["unit"],
                "weighted_impact": round(metric["value"] * RISK_WEIGHTS[key], 2),
            }
        )

    return sorted(driver_scores, key=lambda item: item["weighted_impact"], reverse=True)[:3]


def recommendations(metrics: dict[str, dict[str, Any]]) -> list[str]:
    drivers = [driver["metric"] for driver in key_drivers(metrics)]
    recs = []

    if "obesity" in drivers or "diabetes" in drivers:
        recs.append("Expand diabetes screening, nutrition counseling, and referral pathways through clinics and community partners.")
    if "inactivity" in drivers:
        recs.append("Support walkable activity programs such as clinic-led walking groups, parks partnerships, and exercise prescriptions.")
    if "uninsured" in drivers:
        recs.append("Offer insurance navigation, sliding-scale care information, and outreach during community health events.")

    recs.append("Use routine checkup reminders and follow-up calls to keep high-risk adults connected to preventive care.")
    recs.append("Prioritize culturally relevant education on A1C testing, healthy food access, and early symptom recognition.")

    return recs[:3]
