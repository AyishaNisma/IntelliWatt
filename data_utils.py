import os
import pandas as pd


DATASET_PATH = "data/expanded_campus_energy_dataset.csv"


def load_energy_data():
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")

    df = pd.read_csv(DATASET_PATH)
    df.columns = df.columns.str.strip()

    numeric_columns = [
        "Year",
        "Month_Number",
        "Occupancy",
        "Working_Days",
        "Previous_Month_Consumption",
        "Energy_Consumption_kWh",
        "Carbon_Emission_kg",
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["Energy_Consumption_kWh", "Carbon_Emission_kg"])

    return df


def format_number(value):
    return f"{value:,.0f}"


def calculate_sustainability_score(total_energy):
    return round(max(60, min(96, 100 - (total_energy / 2500))))


def get_latest_month_data(df):
    latest_year = int(df["Year"].max())
    latest_year_df = df[df["Year"] == latest_year]

    latest_month_number = int(latest_year_df["Month_Number"].max())
    latest_month_df = latest_year_df[
        latest_year_df["Month_Number"] == latest_month_number
    ]

    return latest_year, latest_month_number, latest_year_df, latest_month_df


def get_dashboard_data():
    df = load_energy_data()

    latest_year, latest_month_number, latest_year_df, latest_month_df = get_latest_month_data(df)

    previous_month_df = latest_year_df[
        latest_year_df["Month_Number"] == latest_month_number - 1
    ]

    total_energy = latest_month_df["Energy_Consumption_kWh"].sum()
    total_carbon = latest_month_df["Carbon_Emission_kg"].sum()

    if len(previous_month_df) > 0:
        previous_energy = previous_month_df["Energy_Consumption_kWh"].sum()
        energy_saved_percent = ((previous_energy - total_energy) / previous_energy) * 100
    else:
        energy_saved_percent = 0

    predicted_next_month_usage = total_energy * 1.06
    sustainability_score = calculate_sustainability_score(total_energy)

    department_usage = (
        latest_month_df.groupby("Department")["Energy_Consumption_kWh"]
        .sum()
        .sort_values(ascending=False)
    )

    highest_department = department_usage.index[0]
    highest_usage = department_usage.iloc[0]
    best_department = department_usage.index[-1]

    monthly_trend_df = (
        latest_year_df.groupby(["Month_Number", "Month"])["Energy_Consumption_kWh"]
        .sum()
        .reset_index()
        .sort_values("Month_Number")
    )

    department_chart_df = (
        latest_month_df.groupby("Department")["Energy_Consumption_kWh"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    carbon_chart_df = (
        latest_month_df.groupby("Department")["Carbon_Emission_kg"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    alerts = []

    for department, usage in department_usage.head(3).items():
        if usage > 8500:
            status = "High consumption"
        elif usage > 6000:
            status = "Moderate consumption"
        else:
            status = "Efficient"

        alerts.append({
            "department": department,
            "usage": format_number(usage),
            "status": status
        })

    insights = [
        f"{highest_department} recorded the highest energy usage this month.",
        f"{best_department} showed the most efficient energy performance.",
        "Hostel and laboratory-based blocks should be monitored during peak hours."
    ]

    return {
        "latest_year": latest_year,
        "latest_month": monthly_trend_df.iloc[-1]["Month"],
        "total_energy": format_number(total_energy),
        "total_carbon_tons": round(total_carbon / 1000, 2),
        "sustainability_score": sustainability_score,
        "energy_saved_percent": round(abs(energy_saved_percent), 1),
        "energy_saved_direction": "saved" if energy_saved_percent > 0 else "increase",
        "predicted_next_month": format_number(predicted_next_month_usage),
        "highest_department": highest_department,
        "highest_usage": format_number(highest_usage),
        "best_department": best_department,
        "monthly_labels": monthly_trend_df["Month"].tolist(),
        "monthly_values": monthly_trend_df["Energy_Consumption_kWh"].round(2).tolist(),
        "department_labels": department_chart_df["Department"].tolist(),
        "department_values": department_chart_df["Energy_Consumption_kWh"].round(2).tolist(),
        "carbon_labels": carbon_chart_df["Department"].tolist(),
        "carbon_values": carbon_chart_df["Carbon_Emission_kg"].round(2).tolist(),
        "alerts": alerts,
        "insights": insights,
    }


def get_analytics_data():
    df = load_energy_data()

    latest_year, latest_month_number, latest_year_df, latest_month_df = get_latest_month_data(df)

    latest_month_name = latest_month_df["Month"].iloc[0]

    department_usage_df = (
        latest_month_df.groupby("Department")["Energy_Consumption_kWh"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    carbon_df = (
        latest_month_df.groupby("Department")["Carbon_Emission_kg"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    occupancy_df = (
        latest_month_df.groupby("Department")
        .agg({
            "Occupancy": "sum",
            "Energy_Consumption_kWh": "sum"
        })
        .reset_index()
    )

    monthly_df = (
        latest_year_df.groupby(["Month_Number", "Month"])["Energy_Consumption_kWh"]
        .sum()
        .reset_index()
        .sort_values("Month_Number")
    )

    monthly_df["Sustainability_Score"] = monthly_df["Energy_Consumption_kWh"].apply(
        calculate_sustainability_score
    )

    highest_department = department_usage_df.iloc[0]["Department"]
    highest_usage = department_usage_df.iloc[0]["Energy_Consumption_kWh"]

    best_department = department_usage_df.iloc[-1]["Department"]
    best_usage = department_usage_df.iloc[-1]["Energy_Consumption_kWh"]

    peak_occupancy_row = occupancy_df.sort_values("Occupancy", ascending=False).iloc[0]
    peak_occupancy_department = peak_occupancy_row["Department"]

    total_carbon = latest_month_df["Carbon_Emission_kg"].sum()
    carbon_reduction_potential = total_carbon * 0.08

    occupancy_points = []

    for _, row in occupancy_df.iterrows():
        occupancy_points.append({
            "x": round(row["Occupancy"], 2),
            "y": round(row["Energy_Consumption_kWh"], 2),
        })

    insights = [
        {
            "title": f"{highest_department} has the highest usage",
            "description": f"{highest_department} consumed {format_number(highest_usage)} kWh in {latest_month_name}. This block needs priority monitoring."
        },
        {
            "title": f"{peak_occupancy_department} has the highest occupancy load",
            "description": "High occupancy strongly influences energy demand, especially in hostels and academic blocks."
        },
        {
            "title": f"{best_department} is the most efficient",
            "description": f"{best_department} recorded only {format_number(best_usage)} kWh, showing better energy performance."
        }
    ]

    return {
        "latest_year": latest_year,
        "latest_month": latest_month_name,

        "highest_department": highest_department,
        "highest_usage": format_number(highest_usage),

        "best_department": best_department,
        "best_usage": format_number(best_usage),

        "peak_occupancy_department": peak_occupancy_department,
        "carbon_reduced": round(carbon_reduction_potential / 1000, 2),

        "department_labels": department_usage_df["Department"].tolist(),
        "department_values": department_usage_df["Energy_Consumption_kWh"].round(2).tolist(),

        "carbon_labels": carbon_df["Department"].tolist(),
        "carbon_values": carbon_df["Carbon_Emission_kg"].round(2).tolist(),

        "occupancy_points": occupancy_points,

        "sustainability_labels": monthly_df["Month"].tolist(),
        "sustainability_values": monthly_df["Sustainability_Score"].round(2).tolist(),

        "insights": insights,
    }

def get_report_data():
    df = load_energy_data()

    latest_year, latest_month_number, latest_year_df, latest_month_df = get_latest_month_data(df)

    latest_month_name = latest_month_df["Month"].iloc[0]

    total_energy = latest_month_df["Energy_Consumption_kWh"].sum()
    total_carbon = latest_month_df["Carbon_Emission_kg"].sum()

    sustainability_score = calculate_sustainability_score(total_energy)
    potential_saving_percent = 14
    potential_energy_saving = total_energy * (potential_saving_percent / 100)
    potential_carbon_reduction = total_carbon * (potential_saving_percent / 100)

    department_df = (
        latest_month_df.groupby("Department")
        .agg({
            "Energy_Consumption_kWh": "sum",
            "Carbon_Emission_kg": "sum",
            "Occupancy": "sum"
        })
        .reset_index()
        .sort_values("Energy_Consumption_kWh", ascending=False)
    )

    department_findings = []

    for _, row in department_df.iterrows():
        usage = row["Energy_Consumption_kWh"]

        if usage > 8500:
            status = "High"
        elif usage > 6000:
            status = "Moderate"
        else:
            status = "Efficient"

        department_findings.append({
            "department": row["Department"],
            "usage": format_number(usage),
            "carbon": round(row["Carbon_Emission_kg"] / 1000, 2),
            "occupancy": int(row["Occupancy"]),
            "status": status
        })

    high_usage_departments = department_findings[:3]
    best_department = department_findings[-1]["department"]
    highest_department = department_findings[0]["department"]

    energy_efficiency = max(60, min(95, sustainability_score + 8))
    carbon_performance = max(60, min(95, sustainability_score + 3))
    occupancy_utilization = 88
    student_engagement = 91

    recommendations = [
        f"Prioritize energy monitoring in {highest_department}, as it has the highest monthly consumption.",
        "Schedule automatic shutdown for unused lab systems after 5 PM.",
        "Reduce hostel evening energy peaks through student awareness campaigns.",
        "Shift heavy workshop and lab equipment usage away from peak electricity hours.",
        "Use daylight-based lighting control in classrooms, library spaces, and admin areas."
    ]

    impact_highlights = [
        f"{round(potential_carbon_reduction / 1000, 2)} tons CO₂ reduction potential",
        f"{format_number(potential_energy_saving)} kWh estimated energy saving opportunity",
        "Lower operational cost through AI-based energy optimization",
        "Improved student awareness and green campus participation"
    ]

    return {
        "latest_year": latest_year,
        "latest_month": latest_month_name,

        "total_energy": format_number(total_energy),
        "total_carbon_tons": round(total_carbon / 1000, 2),
        "sustainability_score": sustainability_score,
        "potential_saving_percent": potential_saving_percent,

        "highest_department": highest_department,
        "best_department": best_department,

        "department_findings": department_findings,
        "high_usage_departments": high_usage_departments,

        "energy_efficiency": energy_efficiency,
        "carbon_performance": carbon_performance,
        "occupancy_utilization": occupancy_utilization,
        "student_engagement": student_engagement,

        "recommendations": recommendations,
        "impact_highlights": impact_highlights,
    }

def get_campus_data():
    df = load_energy_data()

    latest_year, latest_month_number, latest_year_df, latest_month_df = get_latest_month_data(df)
    latest_month_name = latest_month_df["Month"].iloc[0]

    building_order = [
        "Library",
        "Admin Block",
        "Computer Science Block",
        "AI & ML Block",
        "ECE Block",
        "EEE Block",
        "Mechanical Block",
        "Civil Block",
        "Laboratory Block",
        "Hostel",
        "Auditorium",
    ]

    position_map = {
        "Library": "pos-library",
        "Admin Block": "pos-admin",
        "Computer Science Block": "pos-cs",
        "AI & ML Block": "pos-aiml",
        "ECE Block": "pos-ece",
        "EEE Block": "pos-eee",
        "Mechanical Block": "pos-mech",
        "Civil Block": "pos-civil",
        "Laboratory Block": "pos-lab",
        "Hostel": "pos-hostel",
        "Auditorium": "pos-auditorium",
    }

    icon_map = {
        "Library": "book-open",
        "Admin Block": "building-2",
        "Computer Science Block": "monitor",
        "AI & ML Block": "brain",
        "ECE Block": "radio-tower",
        "EEE Block": "circuit-board",
        "Mechanical Block": "cog",
        "Civil Block": "hard-hat",
        "Laboratory Block": "flask-conical",
        "Hostel": "home",
        "Auditorium": "presentation",
    }

    display_name_map = {
        "Library": "Library",
        "Admin Block": "Admin",
        "Computer Science Block": "CS Block",
        "AI & ML Block": "AI & ML",
        "ECE Block": "ECE",
        "EEE Block": "EEE",
        "Mechanical Block": "Mechanical",
        "Civil Block": "Civil",
        "Laboratory Block": "Lab Block",
        "Hostel": "Hostel",
        "Auditorium": "Auditorium",
    }

    department_df = (
        latest_month_df.groupby("Department")
        .agg({
            "Energy_Consumption_kWh": "sum",
            "Carbon_Emission_kg": "sum",
            "Occupancy": "sum"
        })
        .reset_index()
    )

    department_lookup = {
        row["Department"]: row
        for _, row in department_df.iterrows()
    }

    buildings = []

    for department in building_order:
        if department not in department_lookup:
            continue

        row = department_lookup[department]

        energy = row["Energy_Consumption_kWh"]
        carbon = row["Carbon_Emission_kg"]
        occupancy = row["Occupancy"]

        if energy > 8500:
            status = "High Usage"
            status_class = "high"
            building_class = "high-building"
            recommendation = (
                f"{department} shows high energy usage. Prioritize equipment shutdown, "
                "peak-hour monitoring, and awareness actions to reduce wastage."
            )
        elif energy > 6000:
            status = "Moderate Usage"
            status_class = "moderate"
            building_class = "moderate-building"
            recommendation = (
                f"{department} has moderate energy demand. Optimize lighting schedules, "
                "monitor equipment usage, and avoid unnecessary standby power."
            )
        else:
            status = "Efficient"
            status_class = "efficient"
            building_class = "efficient-building"
            recommendation = (
                f"{department} is performing efficiently. Continue current energy-saving "
                "practices and monitor monthly usage trends."
            )

        buildings.append({
            "name": department,
            "display_name": display_name_map.get(department, department),
            "icon": icon_map.get(department, "building"),
            "position_class": position_map.get(department, ""),
            "building_class": building_class,
            "status": status,
            "status_class": status_class,
            "energy": f"{format_number(energy)} kWh",
            "carbon": f"{format_number(carbon)} kg CO₂",
            "occupancy": int(occupancy),
            "recommendation": recommendation,
        })

    default_building = buildings[0] if buildings else None

    return {
        "latest_year": latest_year,
        "latest_month": latest_month_name,
        "buildings": buildings,
        "default_building": default_building,
    }

def get_home_data():
    df = load_energy_data()

    latest_year, latest_month_number, latest_year_df, latest_month_df = get_latest_month_data(df)

    latest_month_name = latest_month_df["Month"].iloc[0]

    total_energy = latest_month_df["Energy_Consumption_kWh"].sum()
    total_carbon = latest_month_df["Carbon_Emission_kg"].sum()

    previous_month_df = latest_year_df[
        latest_year_df["Month_Number"] == latest_month_number - 1
    ]

    if len(previous_month_df) > 0:
        previous_energy = previous_month_df["Energy_Consumption_kWh"].sum()
        energy_saved_percent = ((previous_energy - total_energy) / previous_energy) * 100
    else:
        energy_saved_percent = 0

    sustainability_score = calculate_sustainability_score(total_energy)

    carbon_reduction_potential = total_carbon * 0.08

    department_usage = (
        latest_month_df.groupby("Department")["Energy_Consumption_kWh"]
        .sum()
        .sort_values(ascending=False)
    )

    highest_department = department_usage.index[0]
    highest_usage = department_usage.iloc[0]

    if highest_usage > 8500:
        insight = (
            f"{highest_department} energy usage is higher than expected. "
            "Optimize equipment shutdown and monitor peak-hour consumption."
        )
    elif highest_usage > 6000:
        insight = (
            f"{highest_department} has moderate energy usage. "
            "Lighting schedules and equipment standby power should be optimized."
        )
    else:
        insight = (
            f"{highest_department} is currently within an efficient range. "
            "Continue monitoring monthly trends."
        )

    return {
        "latest_year": latest_year,
        "latest_month": latest_month_name,
        "total_energy": format_number(total_energy),
        "green_score": sustainability_score,
        "carbon_reduced": round(carbon_reduction_potential / 1000, 2),
        "energy_saved_percent": round(abs(energy_saved_percent), 1),
        "energy_saved_direction": "saved" if energy_saved_percent > 0 else "increase",
        "highest_department": highest_department,
        "wattson_insight": insight,
    }