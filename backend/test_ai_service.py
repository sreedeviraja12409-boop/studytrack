import json
from backend import ai_service

# Helper to canonical JSON

def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",",":"), ensure_ascii=False)

# 1. summarize_notes determinism
text = "Binary search requires a sorted array and repeatedly halves the search range using a midpoint comparison."
res1 = ai_service.summarize_notes(text)
res2 = ai_service.summarize_notes(text)
assert canon(res1) == canon(res2), "summarize_notes not deterministic"

# 2. non-empty input produces non-empty key_points
assert isinstance(res1.get("key_points"), list) and len(res1["key_points"]) > 0, "key_points should be non-empty for non-empty input"

# 3. empty input behavior
empty = ai_service.summarize_notes("")
assert set(empty.keys()) == {"topic","key_points","difficulty"}
assert empty["key_points"] == []
assert empty["difficulty"] == "easy"
assert empty["topic"] == "untitled"

# 4. mock_embed length and empty zeros
v_empty = ai_service.mock_embed("")
assert isinstance(v_empty, list) and len(v_empty) == 12
assert all(x == 0.0 for x in v_empty), "mock_embed("") should be all zeros"

# 5. cosine properties
v_binary = ai_service.mock_embed("binary search")
# identical non-zero vector -> similarity ~1.0
sim_self = ai_service.cosine_similarity(v_binary, v_binary)
assert abs(sim_self - 1.0) < 1e-9, f"cosine_similarity(v,v) should be 1.0 but got {sim_self}"
# zero vector on one side -> 0.0
sim_zero = ai_service.cosine_similarity(v_empty, v_binary)
assert sim_zero == 0.0
# non-overlap -> 0.0 (e.g., 'sort' vs 'sql')
v_sort = ai_service.mock_embed("sort")
v_sql = ai_service.mock_embed("sql")
sim_none = ai_service.cosine_similarity(v_sort, v_sql)
assert sim_none == 0.0

# 6. search_notes ranking for 'binary search algorithm' -> id 1 first
results = ai_service.search_notes('binary search algorithm')
assert results[0]['id'] == 1, f"Expected note id 1 first, got {results[0]['id']}"

# 7. search empty query -> all scores 0.0 and original id order
results_empty = ai_service.search_notes('')
assert all(r['score'] == 0.0 for r in results_empty), "Expected all zero scores for empty query"
ids = [r['id'] for r in results_empty]
assert ids == sorted(ids), "Expected original id order for zero-score tie"

print('ALL TESTS PASSED')
