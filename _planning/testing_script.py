# Tests the analysis engine against another local project

from collections import Counter
from pathlib import Path

from unfamiliar.analysis.orchestrator import analyze_repository

repo_path = Path("~/Documents/source/lifeLevel").expanduser()
result = analyze_repository(repo_path)

print(f"Files: {len(result.files)}")
print(f"Modules: {len(result.modules)}")
print(f"Entry points: {len(result.entry_points)}")
print("Top scored files:")
for sf in result.scored_files[:5]:
    print(f"  {sf.path}: {sf.score} ({', '.join(sf.reasons)})")

# Count module sizes
sizes = Counter(m.file_count for m in result.modules)
print(f"Module size distribution: {dict(sorted(sizes.items()))}")

# How many singletons?
singletons = sum(1 for m in result.modules if m.file_count == 1)
print(f"Singleton modules: {singletons}")

# How many import edges?
total_edges = sum(len(targets) for targets in result.import_graph.edges.values())
print(f"Total import edges: {total_edges}")
print(f"Edges per file: {total_edges / len(result.files):.2f}")
