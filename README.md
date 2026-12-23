# AI-Powered Mechanical Design Assistant

An interactive mechanical engineering application built with Python and Streamlit. It performs preliminary shaft calculations, compares illustrative material options, visualizes a shaft in 3D, and exports technical specifications.

## Features

- Solid cylindrical shaft volume calculation
- Material mass, weight, and estimated cost comparison
- Rule-based material recommendation
- Torsional shear stress and preliminary factor-of-safety calculation
- Interactive 3D shaft visualization
- CSV and PDF technical report downloads

## Technologies

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- ReportLab

## Run locally

```bash
git clone https://github.com/akashtf2009-byte/AI-Mechanical-Design-Assistant.git
cd AI-Mechanical-Design-Assistant
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project status

Educational prototype under development. The material recommendation is rule-based; it is not a trained AI/ML model.

## Engineering disclaimer

Material properties and prices are illustrative assumptions, not certified grade-specific data. The stress calculation considers torsion only and does not establish shaft safety. Real engineering design requires validated material data and evaluation of combined loading, fatigue, deflection, stress concentrations, and applicable standards. Do not use this prototype as a substitute for professional engineering validation.
