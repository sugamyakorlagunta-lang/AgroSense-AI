# AgroSense AI — Hackathon MVP

A Flask web prototype for farm water estimation, soil-test observations, organic/conventional treatment comparison, and estimated cost savings.

## 1. Requirements
- Python 3.10 or newer
- VS Code
- Internet connection for the optional Google Fonts import (the app itself works without it)

## 2. Open in VS Code
1. Extract `AgroSense_AI.zip`.
2. Open VS Code.
3. Select **File → Open Folder**.
4. Select the extracted `AgroSense_AI` folder.

## 3. Run on Windows
Open **Terminal → New Terminal** in VS Code and run:

```bash
py -m venv .venv
.venv\\Scripts\\activate
py -m pip install -r requirements.txt
py app.py
```

If PowerShell blocks activation, use Command Prompt terminal, or run:
```bash
.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.venv\\Scripts\\python.exe app.py
```

Open the local address printed in the terminal, usually:
`http://127.0.0.1:5000`

Press `Ctrl+C` in the terminal to stop the server.

## 4. Try the demo
- Change crop, soil type, moisture and rainfall.
- Enter values from a real soil test for pH and NPK, or use clearly labelled demo values.
- Click **Analyse my farm**.
- Review the water estimate, soil observations, organic/conventional options and cost comparison.
- Use **Print report** to save a PDF from your browser.

## 5. Push to GitHub
Create a new empty repository on GitHub, then run in the project terminal:

```bash
git init
git add .
git commit -m "Build AgroSense AI MVP"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```
Replace the remote URL with your own repository URL.

## Important limitations — read before presenting
This is a **hackathon demonstration prototype**, not a validated agronomy product.
- The crop coefficients, soil factors, efficiency values and NPK thresholds in `app.py` are illustrative demo assumptions.
- The water calculation is a simplified estimate, not a complete irrigation scheduling model. A production version needs locally appropriate crop coefficients, growth stage, effective rainfall, root-zone available water, soil hydraulic properties, irrigation efficiency and calibrated measurements.
- NPK input units are not specified in this prototype. Use lab-reported units and locally validated interpretation before making real recommendations.
- The cost comparison uses costs entered by the user; it does not prove that one treatment is agronomically equivalent or better.
- No real sensor, weather API, Gemini API or Firebase connection is included yet. The app currently uses manual/demo inputs and transparent rule-based calculations.
- Do not present simulated values as live sensor measurements or claim measured savings. Label all savings as estimates and validate them with field data.
- Seek local agricultural expert guidance before applying fertilizer, lime or other soil amendments.

## Project structure
```text
AgroSense_AI/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── app.js
    └── style.css
```
