"""
Standard medical reference ranges for common lab parameters.
Values are for adults; some parameters have gender-specific ranges.
"""

REFERENCE_RANGES = {
    # ─── LIVER FUNCTION ───────────────────────────────────────────────────────
    "ALT": {
        "full_name": "Alanine Aminotransferase",
        "unit": "U/L",
        "normal": {"male": (7, 56), "female": (7, 45)},
        "unisex": (7, 56),
        "organ_system": "Liver",
        "significance": "Liver enzyme; elevated in liver damage, hepatitis, fatty liver",
    },
    "AST": {
        "full_name": "Aspartate Aminotransferase",
        "unit": "U/L",
        "normal": {"male": (10, 40), "female": (10, 35)},
        "unisex": (10, 40),
        "organ_system": "Liver",
        "significance": "Liver/heart enzyme; elevated in liver/muscle damage",
    },
    "ALP": {
        "full_name": "Alkaline Phosphatase",
        "unit": "U/L",
        "unisex": (44, 147),
        "organ_system": "Liver / Bone",
        "significance": "Elevated in liver disease, bone disorders",
    },
    "GGT": {
        "full_name": "Gamma-Glutamyl Transferase",
        "unit": "U/L",
        "normal": {"male": (8, 61), "female": (5, 36)},
        "unisex": (8, 61),
        "organ_system": "Liver",
        "significance": "Sensitive marker of liver disease, alcohol use",
    },
    "BILIRUBIN_TOTAL": {
        "full_name": "Total Bilirubin",
        "unit": "mg/dL",
        "unisex": (0.1, 1.2),
        "organ_system": "Liver",
        "significance": "High levels indicate liver/bile duct disease or hemolysis",
    },
    "BILIRUBIN_DIRECT": {
        "full_name": "Direct (Conjugated) Bilirubin",
        "unit": "mg/dL",
        "unisex": (0.0, 0.3),
        "organ_system": "Liver",
        "significance": "Elevated in hepatitis, bile duct obstruction",
    },
    "ALBUMIN": {
        "full_name": "Albumin",
        "unit": "g/dL",
        "unisex": (3.5, 5.0),
        "organ_system": "Liver",
        "significance": "Low levels indicate liver dysfunction or malnutrition",
    },
    "TOTAL_PROTEIN": {
        "full_name": "Total Protein",
        "unit": "g/dL",
        "unisex": (6.0, 8.3),
        "organ_system": "Liver / Nutritional",
        "significance": "Reflects nutritional status and liver synthetic function",
    },

    # ─── KIDNEY FUNCTION ──────────────────────────────────────────────────────
    "CREATININE": {
        "full_name": "Serum Creatinine",
        "unit": "mg/dL",
        "normal": {"male": (0.74, 1.35), "female": (0.59, 1.04)},
        "unisex": (0.74, 1.35),
        "organ_system": "Kidney",
        "significance": "Elevated in kidney disease",
    },
    "BUN": {
        "full_name": "Blood Urea Nitrogen",
        "unit": "mg/dL",
        "unisex": (7, 20),
        "organ_system": "Kidney",
        "significance": "Elevated in kidney disease, dehydration, high protein diet",
    },
    "URIC_ACID": {
        "full_name": "Uric Acid",
        "unit": "mg/dL",
        "normal": {"male": (3.5, 7.2), "female": (2.6, 6.0)},
        "unisex": (3.5, 7.2),
        "organ_system": "Kidney / Metabolic",
        "significance": "High levels cause gout and kidney stones",
    },
    "GFR": {
        "full_name": "Glomerular Filtration Rate (eGFR)",
        "unit": "mL/min/1.73m²",
        "unisex": (90, 120),
        "organ_system": "Kidney",
        "significance": "Measures kidney filtering ability; <60 indicates CKD",
    },

    # ─── BLOOD GLUCOSE ────────────────────────────────────────────────────────
    "GLUCOSE_FASTING": {
        "full_name": "Fasting Blood Glucose",
        "unit": "mg/dL",
        "unisex": (70, 100),
        "organ_system": "Metabolic / Pancreas",
        "significance": "100-125 = prediabetes; ≥126 = diabetes",
    },
    "GLUCOSE_PP": {
        "full_name": "Postprandial Blood Glucose (2hr)",
        "unit": "mg/dL",
        "unisex": (70, 140),
        "organ_system": "Metabolic / Pancreas",
        "significance": "140-199 = impaired glucose tolerance; ≥200 = diabetes",
    },
    "HBA1C": {
        "full_name": "Glycated Hemoglobin (HbA1c)",
        "unit": "%",
        "unisex": (4.0, 5.6),
        "organ_system": "Metabolic / Pancreas",
        "significance": "5.7-6.4% = prediabetes; ≥6.5% = diabetes",
    },

    # ─── LIPID PROFILE ────────────────────────────────────────────────────────
    "TOTAL_CHOLESTEROL": {
        "full_name": "Total Cholesterol",
        "unit": "mg/dL",
        "unisex": (0, 200),
        "organ_system": "Cardiovascular / Metabolic",
        "significance": "200-239 = borderline high; ≥240 = high risk",
    },
    "LDL": {
        "full_name": "LDL Cholesterol (Bad)",
        "unit": "mg/dL",
        "unisex": (0, 100),
        "organ_system": "Cardiovascular",
        "significance": "100-129 = near optimal; ≥160 = high risk for heart disease",
    },
    "HDL": {
        "full_name": "HDL Cholesterol (Good)",
        "unit": "mg/dL",
        "normal": {"male": (40, 999), "female": (50, 999)},
        "unisex": (40, 999),
        "organ_system": "Cardiovascular",
        "significance": "Low HDL (<40) increases cardiovascular risk",
    },
    "TRIGLYCERIDES": {
        "full_name": "Triglycerides",
        "unit": "mg/dL",
        "unisex": (0, 150),
        "organ_system": "Cardiovascular / Metabolic",
        "significance": "150-199 = borderline; ≥200 = high; ≥500 = very high (pancreatitis risk)",
    },

    # ─── COMPLETE BLOOD COUNT ─────────────────────────────────────────────────
    "HEMOGLOBIN": {
        "full_name": "Hemoglobin",
        "unit": "g/dL",
        "normal": {"male": (13.5, 17.5), "female": (12.0, 15.5)},
        "unisex": (12.0, 17.5),
        "organ_system": "Hematology",
        "significance": "Low = anemia; high = polycythemia",
    },
    "RBC": {
        "full_name": "Red Blood Cell Count",
        "unit": "million/μL",
        "normal": {"male": (4.5, 5.9), "female": (4.1, 5.1)},
        "unisex": (4.1, 5.9),
        "organ_system": "Hematology",
        "significance": "Low RBC indicates anemia",
    },
    "WBC": {
        "full_name": "White Blood Cell Count",
        "unit": "thousand/μL",
        "unisex": (4.5, 11.0),
        "organ_system": "Immune System",
        "significance": "High = infection/inflammation; Low = immune suppression",
    },
    "PLATELETS": {
        "full_name": "Platelet Count",
        "unit": "thousand/μL",
        "unisex": (150, 400),
        "organ_system": "Hematology",
        "significance": "Low = bleeding risk; High = clotting risk",
    },
    "HEMATOCRIT": {
        "full_name": "Hematocrit",
        "unit": "%",
        "normal": {"male": (41, 53), "female": (36, 46)},
        "unisex": (36, 53),
        "organ_system": "Hematology",
        "significance": "Low = anemia; High = dehydration or polycythemia",
    },

    # ─── THYROID ──────────────────────────────────────────────────────────────
    "TSH": {
        "full_name": "Thyroid Stimulating Hormone",
        "unit": "mIU/L",
        "unisex": (0.4, 4.0),
        "organ_system": "Thyroid",
        "significance": "High = hypothyroidism; Low = hyperthyroidism",
    },
    "T3": {
        "full_name": "Triiodothyronine (T3)",
        "unit": "ng/dL",
        "unisex": (80, 200),
        "organ_system": "Thyroid",
        "significance": "Active thyroid hormone; low in hypothyroidism",
    },
    "T4": {
        "full_name": "Thyroxine (T4)",
        "unit": "μg/dL",
        "unisex": (5.0, 12.0),
        "organ_system": "Thyroid",
        "significance": "Main thyroid hormone; altered in thyroid disorders",
    },
    "FREE_T4": {
        "full_name": "Free Thyroxine (FT4)",
        "unit": "ng/dL",
        "unisex": (0.8, 1.8),
        "organ_system": "Thyroid",
        "significance": "Active T4; more accurate than total T4",
    },

    # ─── VITAMINS & MINERALS ──────────────────────────────────────────────────
    "VITAMIN_D": {
        "full_name": "Vitamin D (25-OH)",
        "unit": "ng/mL",
        "unisex": (30, 100),
        "organ_system": "Nutritional",
        "significance": "<20 = deficiency; 20-29 = insufficiency; >100 = toxicity",
    },
    "VITAMIN_B12": {
        "full_name": "Vitamin B12",
        "unit": "pg/mL",
        "unisex": (200, 900),
        "organ_system": "Nutritional / Neurological",
        "significance": "Low B12 causes anemia, nerve damage",
    },
    "IRON": {
        "full_name": "Serum Iron",
        "unit": "μg/dL",
        "normal": {"male": (65, 175), "female": (50, 170)},
        "unisex": (50, 175),
        "organ_system": "Hematology / Nutritional",
        "significance": "Low = iron deficiency anemia; High = hemochromatosis",
    },
    "FERRITIN": {
        "full_name": "Serum Ferritin",
        "unit": "ng/mL",
        "normal": {"male": (24, 336), "female": (11, 307)},
        "unisex": (11, 336),
        "organ_system": "Hematology / Nutritional",
        "significance": "Best marker of iron stores; Low = iron deficiency",
    },
    "CALCIUM": {
        "full_name": "Serum Calcium",
        "unit": "mg/dL",
        "unisex": (8.6, 10.3),
        "organ_system": "Bone / Metabolic",
        "significance": "Low = hypocalcemia (tetany risk); High = hypercalcemia",
    },

    # ─── INFLAMMATION & CARDIAC ───────────────────────────────────────────────
    "CRP": {
        "full_name": "C-Reactive Protein",
        "unit": "mg/L",
        "unisex": (0, 3.0),
        "organ_system": "Inflammation",
        "significance": "Marker of systemic inflammation; elevated in infections, autoimmune disease",
    },
    "ESR": {
        "full_name": "Erythrocyte Sedimentation Rate",
        "unit": "mm/hr",
        "normal": {"male": (0, 15), "female": (0, 20)},
        "unisex": (0, 20),
        "organ_system": "Inflammation",
        "significance": "Non-specific marker of inflammation",
    },

    # ─── ELECTROLYTES ─────────────────────────────────────────────────────────
    "SODIUM": {
        "full_name": "Serum Sodium",
        "unit": "mEq/L",
        "unisex": (136, 145),
        "organ_system": "Electrolytes / Kidney",
        "significance": "Low = hyponatremia; High = hypernatremia",
    },
    "POTASSIUM": {
        "full_name": "Serum Potassium",
        "unit": "mEq/L",
        "unisex": (3.5, 5.1),
        "organ_system": "Electrolytes / Cardiac",
        "significance": "Abnormal levels cause dangerous cardiac arrhythmias",
    },
    "CHLORIDE": {
        "full_name": "Serum Chloride",
        "unit": "mEq/L",
        "unisex": (98, 107),
        "organ_system": "Electrolytes",
        "significance": "Reflects acid-base balance",
    },
}


def get_reference_ranges_summary() -> str:
    """Return a compact string summary for use in LLM prompts."""
    lines = []
    for key, info in REFERENCE_RANGES.items():
        r = info.get("unisex") or info.get("normal", {}).get("male") or (0, 0)
        lines.append(
            f"{key} ({info['full_name']}): {r[0]}–{r[1]} {info['unit']} [{info['organ_system']}]"
        )
    return "\n".join(lines)
