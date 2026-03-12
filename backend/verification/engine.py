from typing import Dict, List, Any

class VerificationEngine:
    def __init__(self):
        # Predefined standards for materials
        self.standards = {
            "AISI 304": {
                "carbon": {"max": 0.08},
                "manganese": {"max": 2.00},
                "phosphorus": {"max": 0.045},
                "sulfur": {"max": 0.03},
                "silicon": {"max": 0.75},
                "tensile_strength": {"min": 515},
                "yield_strength": {"min": 205},
                "elongation": {"min": 40}
            }
        }

    def verify(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        material = extracted_data.get("material_grade", "AISI 304")
        if "316" in material: material = "AISI 316"
        elif "304" in material: material = "AISI 304"
        else: material = "AISI 304" # Default for demo

        rules = self.standards.get(material, self.standards["AISI 304"])
        
        results = []
        overall_status = "PASS"

        # Map display names
        display_names = {
            "carbon": "Carbon (C)",
            "manganese": "Manganese (Mn)",
            "phosphorus": "Phosphorus (P)",
            "sulfur": "Sulfur (S)",
            "silicon": "Silicon (Si)",
            "chromium": "Chromium (Cr)",
            "nickel": "Nickel (Ni)",
            "molybdenum": "Molybdenum (Mo)",
            "tensile_strength": "Tensile Strength",
            "yield_strength": "Yield Strength",
            "elongation": "Elongation"
        }

        # Check all categories
        all_props = {}
        all_props.update(extracted_data.get("chemical_composition", {}))
        all_props.update(extracted_data.get("mechanical_properties", {}))

        for key, value in all_props.items():
            if key in rules:
                rule = rules[key]
                spec_str = ""
                if "max" in rule and "min" in rule:
                    spec_str = f"{rule['min']} - {rule['max']}"
                    status = "PASS" if rule["min"] <= value <= rule["max"] else "FAIL"
                elif "max" in rule:
                    spec_str = f"< {rule['max']}"
                    status = "PASS" if value <= rule["max"] else "FAIL"
                elif "min" in rule:
                    spec_str = f"≥ {rule['min']}"
                    status = "PASS" if value >= rule["min"] else "FAIL"
                
                if status == "FAIL": overall_status = "FAIL"
                
                results.append({
                    "property": display_names.get(key, key.capitalize()),
                    "value": value,
                    "spec": spec_str,
                    "status": status,
                    "is_chemical": key in ["carbon", "manganese", "phosphorus", "sulfur", "silicon", "chromium", "nickel", "molybdenum"]
                })

        return {
            "status": overall_status,
            "details": results,
            "summary": {
                "passed": len([r for r in results if r["status"] == "PASS"]),
                "failed": len([r for r in results if r["status"] == "FAIL"])
            }
        }

if __name__ == "__main__":
    # Test script
    engine = VerificationEngine()
    test_data = {
        "material_grade": "AISI 304",
        "chemical_composition": {"carbon": 0.05, "manganese": 1.8},
        "mechanical_properties": {"tensile_strength": 550, "yield_strength": 190}
    }
    result = engine.verify(test_data)
    print(f"Verification Result: {result['status']}")
    for detail in result['details']:
        print(f" - {detail}")
