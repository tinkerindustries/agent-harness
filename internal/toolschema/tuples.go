package toolschema

import (
	"bytes"
	"encoding/json"
	"fmt"

	"github.com/mrgeoffrich/agent-harness/internal/provider"
	"github.com/mrgeoffrich/agent-harness/internal/wire"
)

// Package toolschema makes a tool array's JSON Schemas ones every provider
// this harness routes will accept.
//
// JSON Schema's tuple form, where `items` is an array of per-position
// schemas rather than one schema for every element:
//
//	"items": [{"type": "number"}, {"type": "number"}]
//
// is what zod's z.tuple renders to under draft-07, which is the draft the MCP
// TypeScript SDK emits, so an MCP server is where one arrives. Two providers
// refuse it, and either refusal takes every other tool in the request down
// with it, so the session dies on its first request:
//
//   - Google's Interactions API answers `400 invalid_request: Invalid JSON
//     payload: syntax error in request body`, naming no tool, no field and
//     no schema (docs/GEMINI-INTEGRATION.md §5.6). Measured against the live
//     API, it accepts every other keyword it has been given, `prefixItems`
//     included.
//   - DeepSeek answers `400 invalid_request_error: Invalid schema for
//     function '<name>': at '/properties/<p>/items': [...] is not of types
//     "boolean", "object"` (docs/OBSERVED.md, "DeepSeek refuses tuple-form
//     items").
//
// Nothing else is stripped. Rewriting constructs a provider accepts would
// change the frozen prefix for no gain, and a schema says what its author
// meant it to say.
//
// ForModel runs where the tool array is resolved and frozen
// (internal/session/lifecycle.go), and again where a resume reads the frozen
// array back, never per request. The rewrite is idempotent, so the second
// pass leaves an array the first already lowered byte-identical, and the
// request path never round-trips a schema through a map that could reorder
// its keys (docs/DESIGN.md §3.2).

// ForModel returns tools lowered for the provider model routes to: Gemini
// and DeepSeek get LowerTuples, and every other provider, including a model
// provider.ModelFor does not know, gets tools back unchanged: neither
// Anthropic nor Kimi has been seen to refuse a tuple.
func ForModel(model string, tools []wire.Tool) ([]wire.Tool, error) {
	name, err := provider.ModelFor(model)
	if err != nil {
		return tools, nil
	}
	switch name {
	case provider.Gemini, provider.DeepSeek:
		return LowerTuples(tools)
	default:
		return tools, nil
	}
}

// LowerTuples returns tools with every tuple-form `items` rewritten
// into the single-schema form both providers accept. A tool whose
// schema contains no tuple is returned with its parameter bytes untouched,
// so the overwhelming majority of a tool array is byte-identical to what the
// client declared.
func LowerTuples(tools []wire.Tool) ([]wire.Tool, error) {
	if len(tools) == 0 {
		return tools, nil
	}
	out := make([]wire.Tool, len(tools))
	copy(out, tools)
	for i, t := range out {
		if len(t.Function.Parameters) == 0 {
			continue
		}
		lowered, changed, err := lowerNode(t.Function.Parameters)
		if err != nil {
			return nil, fmt.Errorf("toolschema: lower schema for tool %q: %w", t.Function.Name, err)
		}
		if changed {
			out[i].Function.Parameters = lowered
		}
	}
	return out, nil
}

// lowerNode walks one schema node. It reports whether anything beneath it
// changed, and returns raw untouched when nothing did — so a node that
// contains no tuple keeps the exact bytes, key order included, that its
// author wrote. Only a node on the path to a real rewrite is re-marshalled.
func lowerNode(raw json.RawMessage) (json.RawMessage, bool, error) {
	trimmed := bytes.TrimSpace(raw)
	if len(trimmed) == 0 {
		return raw, false, nil
	}
	switch trimmed[0] {
	case '{':
		return lowerObject(raw)
	case '[':
		return lowerArray(raw)
	default:
		return raw, false, nil
	}
}

func lowerObject(raw json.RawMessage) (json.RawMessage, bool, error) {
	var obj map[string]json.RawMessage
	if err := json.Unmarshal(raw, &obj); err != nil {
		return nil, false, err
	}
	changed := false
	for key, value := range obj {
		// `items` holding an array is the tuple form. Every other key —
		// including `prefixItems`, which Google accepts and DeepSeek has not
		// been measured against — is walked as an
		// ordinary node.
		if key == "items" && isJSONArray(value) {
			lowered, count, err := lowerTupleItems(value)
			if err != nil {
				return nil, false, err
			}
			obj["items"] = lowered
			// The bound the tuple expressed by its length. Only supplied
			// when the author did not already say, so an explicit bound is
			// never overwritten.
			if _, ok := obj["minItems"]; !ok {
				obj["minItems"] = json.RawMessage(fmt.Sprintf("%d", count))
			}
			if _, ok := obj["maxItems"]; !ok {
				obj["maxItems"] = json.RawMessage(fmt.Sprintf("%d", count))
			}
			changed = true
			continue
		}
		lowered, subChanged, err := lowerNode(value)
		if err != nil {
			return nil, false, err
		}
		if subChanged {
			obj[key] = lowered
			changed = true
		}
	}
	if !changed {
		return raw, false, nil
	}
	out, err := json.Marshal(obj)
	if err != nil {
		return nil, false, err
	}
	return out, true, nil
}

func lowerArray(raw json.RawMessage) (json.RawMessage, bool, error) {
	var arr []json.RawMessage
	if err := json.Unmarshal(raw, &arr); err != nil {
		return nil, false, err
	}
	changed := false
	for i, value := range arr {
		lowered, subChanged, err := lowerNode(value)
		if err != nil {
			return nil, false, err
		}
		if subChanged {
			arr[i] = lowered
			changed = true
		}
	}
	if !changed {
		return raw, false, nil
	}
	out, err := json.Marshal(arr)
	if err != nil {
		return nil, false, err
	}
	return out, true, nil
}

// lowerTupleItems turns the tuple's member schemas into the one schema every
// element is held to, and reports how many members there were.
//
// Members that all say the same thing — which is every tuple the harness has
// actually been given, since a tuple of coordinates is a tuple of numbers —
// collapse to that one schema, and the rewrite loses nothing but the
// per-position addressing, which the length bounds restore. Members that
// differ become an `anyOf` over the distinct ones: weaker than the tuple,
// because it no longer says which member belongs in which position, but it
// is the closest this surface can express and it keeps every member's own
// constraints. Order of first appearance is kept, so the result is stable.
func lowerTupleItems(raw json.RawMessage) (json.RawMessage, int, error) {
	var members []json.RawMessage
	if err := json.Unmarshal(raw, &members); err != nil {
		return nil, 0, err
	}
	if len(members) == 0 {
		return json.RawMessage(`{}`), 0, nil
	}

	distinct := make([]json.RawMessage, 0, len(members))
	seen := make([]string, 0, len(members))
	for _, m := range members {
		lowered, _, err := lowerNode(m)
		if err != nil {
			return nil, 0, err
		}
		var compact bytes.Buffer
		if err := json.Compact(&compact, lowered); err != nil {
			return nil, 0, err
		}
		key := compact.String()
		if containsString(seen, key) {
			continue
		}
		seen = append(seen, key)
		distinct = append(distinct, lowered)
	}

	if len(distinct) == 1 {
		return distinct[0], len(members), nil
	}
	out, err := json.Marshal(map[string]json.RawMessage{"anyOf": mustMarshalArray(distinct)})
	if err != nil {
		return nil, 0, err
	}
	return out, len(members), nil
}

func mustMarshalArray(items []json.RawMessage) json.RawMessage {
	out, err := json.Marshal(items)
	if err != nil {
		// Every element came out of json.Marshal or json.Compact above, so
		// this cannot fail on well-formed input.
		return json.RawMessage(`[]`)
	}
	return out
}

func isJSONArray(raw json.RawMessage) bool {
	trimmed := bytes.TrimSpace(raw)
	return len(trimmed) > 0 && trimmed[0] == '['
}

func containsString(haystack []string, needle string) bool {
	for _, s := range haystack {
		if s == needle {
			return true
		}
	}
	return false
}
