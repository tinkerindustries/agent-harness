package session

import (
	"encoding/json"
	"strings"
	"testing"
	"time"

	"github.com/mrgeoffrich/agent-harness/internal/store"
	"github.com/mrgeoffrich/agent-harness/internal/tools"
	"github.com/mrgeoffrich/agent-harness/internal/wire"
)

// zoomTool is a computer-use server's zoom tool as the MCP TypeScript SDK
// declares it: zod's z.tuple rendered under draft-07, the tuple form of
// `items` DeepSeek refuses.
func zoomTool() wire.Tool {
	return wire.Tool{Type: "function", Function: wire.ToolFunction{
		Name:       "mcp__computer_use__zoom",
		Parameters: json.RawMessage(`{"type":"object","properties":{"region":{"type":"array","items":[{"type":"number"},{"type":"number"},{"type":"number"},{"type":"number"}],"additionalItems":false,"minItems":4,"maxItems":4}},"required":["region"]}`),
	}}
}

// tupleItems is how the tuple form appears in a request body or a stored
// tool_schema: `items` opening an array.
const tupleItems = `"items":[`

// TestRunLowersTupleSchemasForDeepSeek pins that a DeepSeek run neither
// sends nor freezes a tuple. It fails if Run lowers for Gemini alone, which
// is the shape that let DeepSeek refuse a session's first request over one
// MCP tool.
func TestRunLowersTupleSchemasForDeepSeek(t *testing.T) {
	var bodies []string
	srv := recordingAnswerServer(t, "answer", &bodies)
	defer srv.Close()

	r := newTestRunner(t, srv.URL)
	r.MCP = &fakeMCPProvider{defs: []wire.Tool{zoomTool()}}

	res, err := r.Run(t.Context(), RunOptions{
		Model: "deepseek-flash", Effort: wire.EffortHigh, Thinking: true, MaxTokens: 4000,
		Workspace: t.TempDir(), PermissionMode: tools.ModeFull, Prompt: "look closer",
	})
	if err != nil {
		t.Fatalf("Run: %v", err)
	}
	if res.Status != store.StatusOK {
		t.Fatalf("expected status ok, got %s", res.Status)
	}
	if len(bodies) != 1 {
		t.Fatalf("expected 1 request, got %d", len(bodies))
	}
	if !strings.Contains(bodies[0], "mcp__computer_use__zoom") {
		t.Fatal("the request does not carry the MCP tool, so it proves nothing about its schema")
	}
	if strings.Contains(bodies[0], tupleItems) {
		t.Error("the request sent DeepSeek a tuple-form items")
	}

	sess, err := r.Store.GetSession(t.Context(), res.SessionID)
	if err != nil {
		t.Fatal(err)
	}
	if strings.Contains(string(sess.ToolSchema), tupleItems) {
		t.Error("the session row froze a tuple-form items")
	}
}

// TestResumeLowersATupleFrozenOnTheRow pins the resume half: a DeepSeek
// session frozen before DeepSeek refused tuples has one on its row, and the
// resume has to send it lowered or the session can never run again. It
// fails if Resume sends the stored array as it was written.
func TestResumeLowersATupleFrozenOnTheRow(t *testing.T) {
	var bodies []string
	srv := recordingAnswerServer(t, "after the resume", &bodies)
	defer srv.Close()
	r := newTestRunner(t, srv.URL)
	ctx := t.Context()

	stored, err := json.Marshal(tools.WithMCP(tools.DefinitionsFor("deepseek-flash"), []wire.Tool{zoomTool()}))
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(stored), tupleItems) {
		t.Fatal("the seeded row carries no tuple, so it proves nothing")
	}
	cancelledAt := time.Now().UTC()
	if err := r.Store.CreateSession(ctx, store.Session{
		ID: "sess-tuple-deepseek", Model: "deepseek-flash", Effort: wire.EffortHigh,
		Workspace: t.TempDir(), PermissionMode: string(tools.ModeFull),
		SystemPrompt: RenderSystemPrompt(), ToolSchema: stored,
		Status: store.StatusCancelled, FinishedAt: &cancelledAt,
	}); err != nil {
		t.Fatal(err)
	}

	resumed, err := r.Resume(ctx, ResumeOptions{
		SessionID: "sess-tuple-deepseek", Prompt: "carry on", MaxTokens: 4000,
	})
	if err != nil {
		t.Fatalf("Resume: %v", err)
	}
	if resumed.Status != store.StatusOK {
		t.Fatalf("expected the resumed run to finish ok, got %s", resumed.Status)
	}
	if len(bodies) != 1 {
		t.Fatalf("expected 1 request, got %d", len(bodies))
	}
	if !strings.Contains(bodies[0], "mcp__computer_use__zoom") {
		t.Fatal("the request does not carry the MCP tool, so it proves nothing about its schema")
	}
	if strings.Contains(bodies[0], tupleItems) {
		t.Error("the resumed request sent DeepSeek the tuple frozen on the row")
	}
}
