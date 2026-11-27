from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Demo reference values only. Replace with locally validated crop coefficients,
# soil-test interpretation and irrigation-efficiency data before real deployment.
CROP_KC = {
    "Rice": 1.15, "Wheat": 1.00, "Maize": 1.05,
    "Groundnut": 0.85, "Cotton": 1.10, "Vegetables": 1.00
}
SOIL_FACTOR = {"Sandy": 1.15, "Loamy": 1.00, "Clay": 0.90}
IRRIGATION_EFFICIENCY = {"Flood": 0.45, "Furrow": 0.60, "Sprinkler": 0.75, "Drip": 0.90}

def clamp(value, low, high):
    return max(low, min(value, high))

def calculate(data):
    area = float(data.get("area", 1))
    moisture = float(data.get("moisture", 25))
    rainfall = float(data.get("rainfall", 0))
    et0 = float(data.get("et0", 4))
    water_price = float(data.get("water_price", 10))
    energy_cost = float(data.get("energy_cost", 0))
    pH = float(data.get("ph", 6.5))
    n = float(data.get("nitrogen", 40))
    p = float(data.get("phosphorus", 25))
    k = float(data.get("potassium", 40))
    crop = data.get("crop", "Maize")
    soil = data.get("soil", "Loamy")
    method = data.get("method", "Drip")
    organic_cost = float(data.get("organic_cost", 1800))
    conventional_cost = float(data.get("conventional_cost", 2400))

    if area <= 0:
        raise ValueError("Farm area must be greater than zero.")
    if not 0 <= moisture <= 100:
        raise ValueError("Soil moisture must be between 0 and 100%.")
    if not 0 <= rainfall <= 200:
        raise ValueError("Rainfall must be between 0 and 200 mm.")
    if not 0 <= pH <= 14:
        raise ValueError("Soil pH must be between 0 and 14.")

    # Transparent demo estimate: daily crop ET minus effective rainfall.
    # 1 mm over 1 hectare = 10,000 litres.
    kc = CROP_KC.get(crop, 1.0)
    soil_factor = SOIL_FACTOR.get(soil, 1.0)
    efficiency = IRRIGATION_EFFICIENCY.get(method, 0.75)
    crop_et = et0 * kc * soil_factor
    effective_rain = rainfall * 0.8
    moisture_adjustment = clamp((35 - moisture) / 25, 0, 1)
    net_need_mm = max(0, crop_et - effective_rain) * moisture_adjustment
    gross_need_mm = net_need_mm / efficiency if efficiency else 0
    recommended_litres = gross_need_mm * area * 10000
    baseline_litres = (crop_et / 0.45) * area * 10000
    saved_litres = max(0, baseline_litres - recommended_litres)
    water_cost_saved = (saved_litres / 1000) * water_price
    energy_saved = energy_cost * (saved_litres / baseline_litres) if baseline_litres else 0
    irrigation_savings = water_cost_saved + energy_saved

    if moisture < 20:
        water_status = "Low moisture"
        water_advice = "Soil moisture is low. Check the crop stage and root-zone moisture, then irrigate if the crop water balance confirms a deficit."
    elif moisture > 65:
        water_status = "High moisture"
        water_advice = "Moisture is high. Pause routine irrigation and check drainage and root-zone conditions to avoid waterlogging."
    else:
        water_status = "Moderate moisture"
        water_advice = "Moisture is in the demo target band. Continue monitoring and use rainfall and crop-stage data before the next irrigation."

    nutrient_flags = []
    if n < 40: nutrient_flags.append("Nitrogen reading is low relative to this demo threshold.")
    if p < 20: nutrient_flags.append("Phosphorus reading is low relative to this demo threshold.")
    if k < 40: nutrient_flags.append("Potassium reading is low relative to this demo threshold.")
    if not nutrient_flags: nutrient_flags.append("No low NPK values detected against the demo thresholds.")
    if pH < 5.5:
        nutrient_flags.append("Soil is acidic; confirm with a laboratory soil test before considering lime.")
    elif pH > 7.5:
        nutrient_flags.append("Soil is alkaline; confirm pH and micronutrient status with a laboratory test.")

    organic_recommendations = []
    conventional_recommendations = []
    if n < 40:
        organic_recommendations.append("Consider mature compost, suitable green manure or legume rotation; confirm nutrient contribution before application.")
        conventional_recommendations.append("Use a soil-test-based nitrogen recommendation from local agricultural guidance.")
    if p < 20:
        organic_recommendations.append("Consider locally suitable phosphorus-rich organic amendments after checking their nutrient analysis.")
        conventional_recommendations.append("Use a soil-test-based phosphorus source and placement recommendation.")
    if k < 40:
        organic_recommendations.append("Consider suitable crop residues or approved organic amendments with known potassium content.")
        conventional_recommendations.append("Use a soil-test-based potassium source and rate.")
    if not organic_recommendations:
        organic_recommendations.append("Maintain organic matter with suitable compost, residue return and crop rotation; avoid unnecessary inputs.")
    if not conventional_recommendations:
        conventional_recommendations.append("Avoid adding fertilizer without evidence of deficiency; follow the next soil-test result.")

    treatment_saving = conventional_cost - organic_cost
    treatment_choice = "Organic option has a lower entered estimated cost." if treatment_saving > 0 else (
        "Conventional option has a lower entered estimated cost." if treatment_saving < 0 else
        "Both entered treatment options have the same estimated cost."
    )

    return {
        "crop": crop, "area": area, "water_status": water_status,
        "water_advice": water_advice, "crop_et_mm": round(crop_et, 2),
        "net_need_mm": round(net_need_mm, 2),
        "recommended_litres": round(recommended_litres),
        "baseline_litres": round(baseline_litres),
        "saved_litres": round(saved_litres),
        "water_cost_saved": round(water_cost_saved, 2),
        "energy_saved": round(energy_saved, 2),
        "irrigation_savings": round(irrigation_savings, 2),
        "nutrient_flags": nutrient_flags,
        "organic_recommendations": organic_recommendations,
        "conventional_recommendations": conventional_recommendations,
        "organic_cost": round(organic_cost, 2),
        "conventional_cost": round(conventional_cost, 2),
        "treatment_saving": round(abs(treatment_saving), 2),
        "treatment_choice": treatment_choice,
        "estimated_total_savings": round(irrigation_savings + max(0, treatment_saving), 2),
        "disclaimer": "Prototype estimate only. Sensor readings, NPK units, crop coefficients, soil thresholds, costs and irrigation rates must be locally validated. Not an agronomic prescription."
    }

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/analyze", methods=["POST"])
def analyze():
    try:
        result = calculate(request.get_json(force=True))
        return jsonify({"ok": True, "result": result})
    except (ValueError, TypeError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

if __name__ == "__main__":
    app.run(debug=True)
