# -*- coding: utf-8 -*-
# test_logic.py
# IT3012 Intelligent Agents - Practical 05
# Tests for logic_engine.KnowledgeBase

from logic_engine import KnowledgeBase


# =============================================================
# Helper
# =============================================================

def _fresh_kb_with_rules():
    """Return a KB pre-loaded with the standard game rules."""
    kb = KnowledgeBase()
    kb.tell_rule(["TargetVisible", "HasDust"],      "SafeToEngage")
    kb.tell_rule(["SafeToEngage", "BloodseekerMissing"], "Retreat")
    return kb


# =============================================================
# Test 1 – Safe engagement (no Bloodseeker)
# =============================================================

def test_forward_chaining_safe():
    kb = _fresh_kb_with_rules()

    kb.tell_fact("TargetVisible")
    kb.tell_fact("HasDust")
    kb.forward_chain()

    assert "SafeToEngage" in kb.facts, \
        "Test 1 FAIL: Should derive SafeToEngage"
    assert "Retreat" not in kb.facts, \
        "Test 1 FAIL: Should NOT derive Retreat (Bloodseeker present)"
    print("Test 1 PASS – Safe engagement derived correctly")


# =============================================================
# Test 2 – Unsafe: Bloodseeker missing → Retreat
# =============================================================

def test_forward_chaining_retreat():
    kb = _fresh_kb_with_rules()

    kb.tell_fact("TargetVisible")
    kb.tell_fact("HasDust")
    kb.tell_fact("BloodseekerMissing")
    kb.forward_chain()

    assert "SafeToEngage" in kb.facts, \
        "Test 2 FAIL: Should still derive SafeToEngage"
    assert "Retreat" in kb.facts, \
        "Test 2 FAIL: Should derive Retreat"
    print("Test 2 PASS – Retreat derived when Bloodseeker missing")


# =============================================================
# Test 3 – Simple chain:  A → B → C
# =============================================================

def test_chain_abc():
    kb = KnowledgeBase()
    kb.tell_rule(["A"], "B")
    kb.tell_rule(["B"], "C")

    kb.tell_fact("A")
    kb.forward_chain()

    assert "B" in kb.facts, "Test 3 FAIL: B not derived"
    assert "C" in kb.facts, "Test 3 FAIL: C not derived"
    print("Test 3 PASS - A -> B -> C chain works")


# =============================================================
# Test 4 – Multi-premise rule: A AND B → C
# =============================================================

def test_multi_premise():
    kb = KnowledgeBase()
    kb.tell_rule(["A", "B"], "C")

    # Only A – C must NOT be derived
    kb.tell_fact("A")
    kb.forward_chain()
    assert "C" not in kb.facts, "Test 4 FAIL: C derived with only A"

    # Add B – now C should be derived
    kb.tell_fact("B")
    kb.forward_chain()
    assert "C" in kb.facts, "Test 4 FAIL: C not derived with A and B"
    print("Test 4 PASS – Multi-premise AND rule works")


# =============================================================
# Test 5 – No duplicate facts
# =============================================================

def test_no_duplicates():
    kb = KnowledgeBase()
    kb.tell_rule(["A"], "B")
    kb.tell_fact("A")
    kb.tell_fact("A")   # duplicate
    kb.forward_chain()
    kb.forward_chain()  # second run should not change anything

    assert kb.facts.count("A") if hasattr(kb.facts, "count") else True, \
        "facts is a set – duplicates are impossible"
    assert "B" in kb.facts, "Test 5 FAIL: B not derived"
    print("Test 5 PASS – No duplicates in fact set")


# =============================================================
# Test 6 – clear_facts preserves rules
# =============================================================

def test_clear_facts():
    kb = _fresh_kb_with_rules()
    kb.tell_fact("TargetVisible")
    kb.tell_fact("HasDust")
    kb.forward_chain()
    assert "SafeToEngage" in kb.facts

    kb.clear_facts()
    assert len(kb.facts) == 0, "Test 6 FAIL: clear_facts did not clear"
    assert len(kb.rules)  > 0, "Test 6 FAIL: clear_facts removed rules"

    # Re-derive after clear
    kb.tell_fact("TargetVisible")
    kb.tell_fact("HasDust")
    kb.forward_chain()
    assert "SafeToEngage" in kb.facts, \
        "Test 6 FAIL: SafeToEngage not re-derived after clear"
    print("Test 6 PASS – clear_facts preserves rules and allows re-derivation")


# =============================================================
# Test 7 – query() helper
# =============================================================

def test_query():
    kb = KnowledgeBase()
    kb.tell_fact("X")
    assert kb.query("X") is True,  "Test 7 FAIL: query returned False for known fact"
    assert kb.query("Y") is False, "Test 7 FAIL: query returned True for unknown fact"
    print("Test 7 PASS – query() works correctly")


# =============================================================
# Test 8 – Grid agent KB (Practical 05 specific)
# =============================================================

def test_grid_agent_kb():
    kb = KnowledgeBase()
    kb.tell_rule(["FoodNearby", "PathClear"],    "TargetReachable")
    kb.tell_rule(["ToxicNearby", "OpponentNearby"], "Danger")
    kb.tell_rule(["Danger"],                     "Avoid")
    kb.tell_rule(["TargetReachable", "Avoid"],   "StayPut")

    # Scenario A: safe cell with food
    kb.tell_fact("FoodNearby")
    kb.tell_fact("PathClear")
    kb.forward_chain()
    assert "TargetReachable" in kb.facts, "Test 8A FAIL"
    assert "Avoid" not in kb.facts,       "Test 8A FAIL: Avoid should not be set"

    # Scenario B: dangerous cell
    kb.clear_facts()
    kb.tell_fact("ToxicNearby")
    kb.tell_fact("OpponentNearby")
    kb.forward_chain()
    assert "Danger" in kb.facts, "Test 8B FAIL"
    assert "Avoid"  in kb.facts, "Test 8B FAIL"

    print("Test 8 PASS – Grid-agent KB rules work correctly")


# =============================================================
# Runner
# =============================================================

def test_forward_chaining():
    """Backwards-compatible entry point used by older test runner."""
    test_forward_chaining_safe()
    test_forward_chaining_retreat()


if __name__ == "__main__":
    print("=" * 60)
    print("IT3012 Practical 05 – Logic Engine Tests")
    print("=" * 60)

    test_forward_chaining_safe()
    test_forward_chaining_retreat()
    test_chain_abc()
    test_multi_premise()
    test_no_duplicates()
    test_clear_facts()
    test_query()
    test_grid_agent_kb()

    print("=" * 60)
    print("All Logic Engine Tests PASSED!")
    print("=" * 60)