import os
import random
import pandas as pd


ORIGINAL_DATASET = "data/campus_energy_dataset.xlsx"
EXPANDED_DATASET = "data/expanded_campus_energy_dataset.csv"

random.seed(42)


MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

TARGET_DEPARTMENTS = [
    "AI & ML Block",
    "Computer Science Block",
    "ECE Block",
    "EEE Block",
    "Mechanical Block",
    "Civil Block",
    "Library",
    "Admin Block",
    "Hostel",
    "Laboratory Block",
    "Auditorium",
]

WORKING_DAYS = {
    "January": 22,
    "February": 20,
    "March": 23,
    "April": 22,
    "May": 23,
    "June": 22,
    "July": 23,
    "August": 22,
    "September": 21,
    "October": 23,
    "November": 21,
    "December": 20,
}

DEFAULT_PROFILES = {
    "AI & ML Block": {"energy": 6200, "occupancy": 260},
    "Computer Science Block": {"energy": 6900, "occupancy": 300},
    "ECE Block": {"energy": 6100, "occupancy": 240},
    "EEE Block": {"energy": 5900, "occupancy": 220},
    "Mechanical Block": {"energy": 7200, "occupancy": 250},
    "Civil Block": {"energy": 4700, "occupancy": 180},
    "Library": {"energy": 3800, "occupancy": 160},
    "Admin Block": {"energy": 2600, "occupancy": 110},
    "Hostel": {"energy": 7600, "occupancy": 360},
    "Laboratory Block": {"energy": 6500, "occupancy": 230},
    "Auditorium": {"energy": 3400, "occupancy": 140},
}

BUILDING_TYPES = {
    "AI & ML Block": "Academic Block",
    "Computer Science Block": "Academic Block",
    "ECE Block": "Academic Block",
    "EEE Block": "Academic Block",
    "Mechanical Block": "Workshop Block",
    "Civil Block": "Academic Block",
    "Library": "Learning Space",
    "Admin Block": "Administrative Block",
    "Hostel": "Residential Block",
    "Laboratory Block": "Lab Block",
    "Auditorium": "Event Space",
}


def clean_department_name(department):
    department = str(department).strip()
    lower = department.lower()

    if "aiml" in lower or "ai" in lower and "ml" in lower:
        return "AI & ML Block"
    if "computer" in lower or "cse" in lower or lower == "cs":
        return "Computer Science Block"
    if "ece" in lower or "electronics" in lower:
        return "ECE Block"
    if "eee" in lower or "electrical" in lower:
        return "EEE Block"
    if "mechanical" in lower or "mech" in lower:
        return "Mechanical Block"
    if "civil" in lower:
        return "Civil Block"
    if "library" in lower:
        return "Library"
    if "admin" in lower:
        return "Admin Block"
    if "hostel" in lower:
        return "Hostel"
    if "lab" in lower or "laboratory" in lower:
        return "Laboratory Block"
    if "auditorium" in lower:
        return "Auditorium"

    return department


def get_peak_hours(department):
    department_lower = department.lower()

    if "hostel" in department_lower:
        return "7 PM - 10 PM"
    if "library" in department_lower:
        return "10 AM - 4 PM"
    if "admin" in department_lower:
        return "10 AM - 5 PM"
    if "mechanical" in department_lower:
        return "9 AM - 4 PM"
    if "civil" in department_lower:
        return "10 AM - 4 PM"
    if "ece" in department_lower or "eee" in department_lower:
        return "9 AM - 5 PM"
    if "lab" in department_lower or "computer" in department_lower or "ai" in department_lower:
        return "9 AM - 5 PM"
    if "auditorium" in department_lower:
        return "Event Based"

    return "9 AM - 4 PM"


def get_temperature(month):
    temp_map = {
        "January": 25,
        "February": 27,
        "March": 30,
        "April": 32,
        "May": 33,
        "June": 28,
        "July": 27,
        "August": 27,
        "September": 28,
        "October": 27,
        "November": 26,
        "December": 24,
    }

    return temp_map.get(month, 28) + random.uniform(-1.5, 1.5)


def get_department_factor(department):
    factors = {
        "AI & ML Block": 1.12,
        "Computer Science Block": 1.18,
        "ECE Block": 1.10,
        "EEE Block": 1.08,
        "Mechanical Block": 1.20,
        "Civil Block": 0.95,
        "Library": 0.88,
        "Admin Block": 0.82,
        "Hostel": 1.22,
        "Laboratory Block": 1.15,
        "Auditorium": 0.90,
    }

    return factors.get(department, 1.0)


def expand_dataset():
    print("Loading original internship dataset...")

    df = pd.read_excel(ORIGINAL_DATASET)
    df.columns = df.columns.str.strip()

    required_columns = [
        "Month",
        "Department",
        "Energy_Consumption_kWh",
        "Occupancy",
        "Carbon_Emission_kg",
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(f"Missing columns in original dataset: {missing}")

    df = df.dropna(subset=required_columns)

    df["Department"] = df["Department"].apply(clean_department_name)

    df["Energy_Consumption_kWh"] = pd.to_numeric(
        df["Energy_Consumption_kWh"],
        errors="coerce"
    )

    df["Occupancy"] = pd.to_numeric(
        df["Occupancy"],
        errors="coerce"
    )

    df = df.dropna(subset=["Energy_Consumption_kWh", "Occupancy"])

    expanded_rows = []

    for department in TARGET_DEPARTMENTS:
        department_data = df[df["Department"] == department]

        if len(department_data) > 0:
            base_energy = department_data["Energy_Consumption_kWh"].mean()
            base_occupancy = department_data["Occupancy"].mean()
        else:
            base_energy = DEFAULT_PROFILES[department]["energy"]
            base_occupancy = DEFAULT_PROFILES[department]["occupancy"]

        previous_month_consumption = base_energy

        for year in range(2024, 2027):
            for month in MONTHS:
                month_number = MONTHS.index(month) + 1

                seasonal_factor = 1.0

                if month in ["March", "April", "May"]:
                    seasonal_factor += 0.08
                elif month in ["June", "July", "August"]:
                    seasonal_factor += 0.03
                elif month in ["November", "December"]:
                    seasonal_factor -= 0.04

                department_factor = get_department_factor(department)

                event_factor = random.choice([0, 0, 0, 0.04, 0.06, 0.08])
                noise = random.uniform(-0.07, 0.07)

                occupancy = int(base_occupancy * random.uniform(0.85, 1.18))

                energy = (
                    base_energy
                    * seasonal_factor
                    * department_factor
                    * (1 + event_factor)
                    * (1 + noise)
                )

                energy += occupancy * random.uniform(1.2, 2.8)
                energy = round(max(energy, 500), 2)

                carbon = round(energy * 0.82, 2)

                row = {
                    "Year": year,
                    "Month": month,
                    "Month_Number": month_number,
                    "Department": department,
                    "Building_Type": BUILDING_TYPES[department],
                    "Occupancy": occupancy,
                    "Working_Days": WORKING_DAYS[month],
                    "Previous_Month_Consumption": round(previous_month_consumption, 2),
                    "Temperature_C": round(get_temperature(month), 2),
                    "Peak_Usage_Hours": get_peak_hours(department),
                    "Energy_Consumption_kWh": energy,
                    "Carbon_Emission_kg": carbon,
                }

                expanded_rows.append(row)

                previous_month_consumption = energy

    expanded_df = pd.DataFrame(expanded_rows)

    os.makedirs("data", exist_ok=True)
    expanded_df.to_csv(EXPANDED_DATASET, index=False)

    print("\nExpanded dataset created successfully!")
    print("--------------------------------------")
    print(f"Original rows: {len(df)}")
    print(f"Expanded rows: {len(expanded_df)}")
    print(f"Departments included: {len(TARGET_DEPARTMENTS)}")
    print(f"Saved at: {EXPANDED_DATASET}")
    print("\nDepartments:")
    print(expanded_df["Department"].unique())
    print("\nSample data:")
    print(expanded_df.head())


if __name__ == "__main__":
    expand_dataset()