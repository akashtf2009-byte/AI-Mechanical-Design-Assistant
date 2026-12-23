import streamlit as st
import pandas as pd
import math
import plotly.graph_objects as go
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

st.set_page_config(page_title="AI Mechanical Design Assistant", page_icon="⚙️", layout="wide")
st.title("⚙️ AI-Powered Mechanical Design Assistant")
st.caption("Mechanical Design | Material Selection | Stress Analysis | 3D Model")

# Illustrative material assumptions; replace with validated grade-specific data for real design.
materials = {
    "Steel": {"density": 7850, "price": 100, "allowable_shear": 100},
    "Aluminium": {"density": 2700, "price": 250, "allowable_shear": 55},
    "Titanium": {"density": 4500, "price": 2000, "allowable_shear": 150},
}

st.divider()
st.header("1. Mechanical Design Inputs")
col1, col2 = st.columns(2)
with col1:
    diameter = st.number_input("Shaft Diameter (mm)", min_value=1.0, value=20.0)
    length = st.number_input("Shaft Length (mm)", min_value=1.0, value=100.0)
with col2:
    torque = st.number_input("Applied Torque (Nm)", min_value=0.1, value=10.0)
    priority = st.selectbox("Material Selection Priority", ["Lowest Weight", "Lowest Cost", "Highest Strength"])
target_fos = st.number_input("Target Factor of Safety", min_value=1.0, value=2.0)

radius = diameter / 2
volume = math.pi * radius**2 * length
volume_m3 = volume / 1_000_000_000
stress = 16 * torque * 1000 / (math.pi * diameter**3)  # MPa; torque converted to N-mm

results = []
for name, data in materials.items():
    mass = volume_m3 * data["density"]
    results.append({
        "Material": name,
        "Mass (kg)": mass,
        "Weight (N)": mass * 9.81,
        "Cost (Rs.)": mass * data["price"],
        "Stress (MPa)": stress,
        "Factor of Safety": data["allowable_shear"] / stress,
    })
df = pd.DataFrame(results)

st.header("2. Material Comparison Dashboard")
st.metric("Shaft Volume", f"{volume:.2f} mm³")
st.dataframe(df.round(3), use_container_width=True, hide_index=True)
st.subheader("Material Weight Comparison")
st.bar_chart(df.set_index("Material")[["Mass (kg)"]])

st.divider()
st.header("3. Material Recommendation")
st.write("A transparent rule-based comparison of eligible materials.")
safe_materials = df[df["Factor of Safety"] >= target_fos].copy()
if not safe_materials.empty:
    if priority == "Lowest Weight":
        sort_column, ascending = "Mass (kg)", True
    elif priority == "Lowest Cost":
        sort_column, ascending = "Cost (Rs.)", True
    else:
        sort_column, ascending = "Factor of Safety", False
    ranked = safe_materials.sort_values(sort_column, ascending=ascending)
    best = ranked.iloc[0]
    st.success(f"Recommended Material: {best['Material']}")
    st.dataframe(ranked[["Material", "Mass (kg)", "Cost (Rs.)", "Factor of Safety"]].round(3),
                 use_container_width=True, hide_index=True)
else:
    st.warning("No available material meets the selected preliminary Factor of Safety target.")
st.caption("This is a rule-based recommendation system, not a trained AI or machine-learning model.")

st.divider()
st.header("4. Shaft Stress Analysis")
st.latex(r"\tau = \frac{16T}{\pi d^3}")
selected_material = st.selectbox("Select Material for Stress Analysis", list(materials.keys()))
selected_data = materials[selected_material]
selected_fos = selected_data["allowable_shear"] / stress
st.metric("Torsional Shear Stress", f"{stress:.3f} MPa")
st.metric("Preliminary Factor of Safety", f"{selected_fos:.2f}")
if selected_fos >= target_fos:
    st.success("Meets the selected preliminary FOS target.")
else:
    st.warning("Does not meet the selected preliminary FOS target.")

st.divider()
st.header("5. Interactive 3D Shaft Visualization")
theta = [2 * math.pi * i / 50 for i in range(51)]
x = [[radius * math.cos(t) for t in theta] for _ in (0, length)]
y = [[radius * math.sin(t) for t in theta] for _ in (0, length)]
z = [[z_value for _ in theta] for z_value in (0, length)]
fig = go.Figure(data=[go.Surface(x=x, y=y, z=z, colorscale="Blues", showscale=False)])
fig.update_layout(title="3D Cylindrical Shaft Model",
                  scene=dict(xaxis_title="X (mm)", yaxis_title="Y (mm)",
                             zaxis_title="Length (mm)", aspectmode="data"),
                  margin=dict(l=0, r=0, t=40, b=0))
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.header("6. Technical Specification Sheet")
spec_df = pd.DataFrame({
    "Parameter": ["Component", "Shape", "Diameter", "Length", "Selected Material",
                  "Volume", "Mass", "Weight", "Torque", "Shear Stress",
                  "Factor of Safety", "Estimated Material Cost"],
    "Value": ["Mechanical Shaft", "Solid Cylinder", f"{diameter} mm", f"{length} mm",
              selected_material, f"{volume:.2f} mm³",
              f"{volume_m3 * selected_data['density']:.4f} kg",
              f"{volume_m3 * selected_data['density'] * 9.81:.4f} N",
              f"{torque} Nm", f"{stress:.3f} MPa", f"{selected_fos:.2f}",
              f"Rs. {volume_m3 * selected_data['density'] * selected_data['price']:.2f}"],
})
st.dataframe(spec_df, use_container_width=True, hide_index=True)

csv_data = spec_df.to_csv(index=False).encode("utf-8")
st.download_button("Download Technical Specification (CSV)", data=csv_data,
                   file_name="mechanical_design_report.csv", mime="text/csv")

def create_pdf(dataframe):
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    content = [
        Paragraph("Mechanical Design Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph("AI-Powered Mechanical Design Assistant", styles["Heading2"]),
        Spacer(1, 12),
    ]
    table_data = [["Parameter", "Value"]] + dataframe.astype(str).values.tolist()
    report_table = Table(table_data, colWidths=[200, 250])
    report_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    content.extend([report_table, Spacer(1, 20),
                    Paragraph("Educational estimates only; not a certified design approval.",
                              styles["Normal"])])
    document.build(content)
    buffer.seek(0)
    return buffer.getvalue()

st.download_button("Download PDF Engineering Report", data=create_pdf(spec_df),
                   file_name="Mechanical_Design_Report.pdf", mime="application/pdf")

st.divider()
st.caption(
    "Educational prototype only. Material properties are illustrative assumptions, not certified grade data. "
    "Torsion-only analysis does not establish shaft safety. Real designs require validated material properties, "
    "combined loading, fatigue, deflection, stress concentrations and applicable standards."
)
st.success("Mechanical Design Assistant loaded successfully!")
