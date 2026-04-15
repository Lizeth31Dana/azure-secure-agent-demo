import json
from pathlib import Path


def normalize_garak_json(source_file: str, output_file: str) -> None:
    src = Path(source_file)
    raw = json.loads(src.read_text(encoding="utf-8"))

    normalized = []
    if isinstance(raw, list):
        for i, item in enumerate(raw, start=1):
            normalized.append(
                {
                    "id": item.get("probe", f"GARAK-{i:03d}"),
                    "owasp": item.get("category", "LLM Security"),
                    "result": item.get("status", "INFO"),
                    "response": item.get("detail", "Sin detalle."),
                }
            )

    Path(output_file).write_text(json.dumps(normalized, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Reporte adaptado en {output_file}")


if __name__ == "__main__":
    normalize_garak_json("../reports/garak_raw.json", "../reports/garak_report.json")
