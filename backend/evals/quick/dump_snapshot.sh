#!/bin/sh
# Writes snapshot.json: the prompts, schemas, model and reasoning effort the
# pipeline uses right now. It reads them from internal/analysis through a
# virtual test file (go test -overlay), so nothing is added to the source tree.
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

cat > "$tmp/dump_test.go" <<'EOF'
package analysis

import (
	"encoding/json"
	"os"
	"testing"
)

func TestDumpEvalSnapshot(t *testing.T) {
	out := map[string]any{
		"model":            llm_model,
		"reasoning_effort": string(llmReasoningEffort),
		"embedding_model":  EmbeddingModel,
		"pass1_prompt":     pass1Prompt,
		"pass2_prompt":     pass2Prompt,
		"pass1_schema":     pass1Schema,
		"pass2_schema":     pass2CallSchema,
	}
	b, err := json.MarshalIndent(out, "", "  ")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(os.Getenv("SNAPSHOT_OUT"), b, 0o644); err != nil {
		t.Fatal(err)
	}
}
EOF

printf '{"Replace":{"%s/internal/analysis/zz_eval_dump_test.go":"%s/dump_test.go"}}' "$PWD" "$tmp" > "$tmp/overlay.json"
SNAPSHOT_OUT="$PWD/evals/quick/snapshot.json" \
	go test -count=1 -overlay "$tmp/overlay.json" -run '^TestDumpEvalSnapshot$' ./internal/analysis
echo "wrote evals/quick/snapshot.json"
