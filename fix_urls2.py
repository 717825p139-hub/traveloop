files = [
    "templates/trips.html",
    "templates/dashboard.html",
]

for filepath in files:
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    content = content.replace("packing_bp.packing_list", "packing.packing_list")
    content = content.replace("notes_bp.trip_notes", "notes.trip_notes")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Fixed {filepath}")

print("All done!")