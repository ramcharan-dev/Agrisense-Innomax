"""
Generate advisory messages in Telugu and English
"""
from typing import Optional, Dict


def generate_disease_advisory(disease: str, confidence: float, language: str = "en") -> str:
    """Generate disease management advisory"""

    advisories = {
        "en": {
            "Bacterial_Blight": "Bacterial blight detected. Apply copper-based fungicide. Ensure proper drainage.",
            "Brown_Spot": "Brown spot disease found. Spray Mancozeb. Maintain field hygiene.",
            "Leaf_Blast": "Leaf blast detected. Apply Tricyclazole immediately. Remove infected leaves.",
            "Healthy": "Your crop appears healthy. Continue regular monitoring."
        },
        "te": {
            "Bacterial_Blight": "బ్యాక్టీరియల్ బ్లైట్ కనిపించింది. రాగి ఆధారిత శిలీంద్ర నాశిని వేయండి.",
            "Brown_Spot": "గోధుమ మచ్చ వ్యాధి కనిపించింది. మాంకోజెబ్ స్ప్రే చేయండి.",
            "Leaf_Blast": "ఆకు పేలుడు కనుగొనబడింది. ట్రైసైక్లాజోల్ వెంటనే వర్తించండి.",
            "Healthy": "మీ పంట ఆరోగ్యంగా ఉంది. క్రమం తప్పకుండా పర్యవేక్షించండి."
        }
    }

    lang_advisories = advisories.get(language, advisories["en"])
    return lang_advisories.get(disease, "Consult agricultural officer")


def generate_nutrient_advisory(
        primary_deficiency: Optional[str],
        deficiencies: Dict[str, float],
        language: str = "en"
) -> str:
    """Generate nutrient management advisory"""

    if not primary_deficiency:
        return "No significant nutrient deficiency detected" if language == "en" else "ముఖ్యమైన పోషక లోపం కనుగొనబడలేదు"

    advisories = {
        "en": {
            "nitrogen": "Nitrogen deficiency detected. Apply Urea @ 50kg/acre or organic manure.",
            "phosphorus": "Phosphorus deficiency found. Apply DAP @ 30kg/acre.",
            "potassium": "Potassium deficiency detected. Apply MOP @ 25kg/acre.",
            "zinc": "Zinc deficiency visible. Spray Zinc Sulfate @ 5g/L.",
            "iron": "Iron deficiency detected. Apply Ferrous Sulfate @ 10kg/acre.",
            "magnesium": "Magnesium deficiency found. Apply Magnesium Sulfate @ 20kg/acre."
        },
        "te": {
            "nitrogen": "నత్రజని లోపం కనుగొనబడింది. యూరియా @ 50కేజీ/ఎకరా వేయండి.",
            "phosphorus": "ఫాస్పరస్ లోపం కనుగొనబడింది. DAP @ 30కేజీ/ఎకరా వేయండి.",
            "potassium": "పొటాషియం లోపం కనుగొనబడింది. MOP @ 25కేజీ/ఎకరా వేయండి.",
            "zinc": "జింక్ లోపం కనిపిస్తుంది. జింక్ సల్ఫేట్ @ 5గ్రా/లీ స్ప్రే చేయండి.",
            "iron": "ఇనుము లోపం కనుగొనబడింది. ఫెర్రస్ సల్ఫేట్ @ 10కేజీ/ఎకరా వేయండి.",
            "magnesium": "మెగ్నీషియం లోపం కనుగొనబడింది. మెగ్నీషియం సల్ఫేట్ @ 20కేజీ/ఎకరా వేయండి."
        }
    }

    lang_advisories = advisories.get(language, advisories["en"])
    return lang_advisories.get(primary_deficiency, "Consult soil testing lab")
