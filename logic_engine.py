# logic_engine.py
# IT3012 Intelligent Agents – Practical 05
# Propositional Logic Engine with Forward Chaining


class KnowledgeBase:
    """
    A simple propositional knowledge base that supports:
    - Storing facts (ground atoms)
    - Storing rules (Horn clauses: premises -> conclusion)
    - Forward chaining to derive new facts until fixpoint
    """

    def __init__(self):
        # Set of unique fact strings
        self.facts = set()

        # List of (premises: list[str], conclusion: str) tuples
        self.rules = []

    # ----------------------------------------------------------
    # Tell a fact
    # ----------------------------------------------------------

    def tell_fact(self, fact_string):
        """Add a ground fact to the knowledge base."""
        self.facts.add(str(fact_string))

    # ----------------------------------------------------------
    # Tell a rule
    # ----------------------------------------------------------

    def tell_rule(self, premise_list, conclusion_string):
        """
        Add an implication rule.

        Accepts:
          tell_rule(['A', 'B'], 'C')    =>  A AND B -> C
          tell_rule('A AND B', 'C')     =>  A AND B -> C
          tell_rule('A', 'C')           =>  A -> C
        """
        if isinstance(premise_list, str):
            premises = [
                part.strip()
                for part in premise_list.split("AND")
                if part.strip()
            ]
        else:
            premises = [
                str(premise).strip()
                for premise in premise_list
                if str(premise).strip()
            ]

        if not premises:
            premises = [str(premise_list).strip()]

        self.rules.append((premises, str(conclusion_string)))

    # ----------------------------------------------------------
    # Clear facts (keep rules)
    # ----------------------------------------------------------

    def clear_facts(self):
        """Remove all facts (rules are preserved)."""
        self.facts.clear()

    # ----------------------------------------------------------
    # Forward Chaining
    # ----------------------------------------------------------

    def forward_chain(self):
        """
        Perform forward chaining until no new facts can be derived.

        Algorithm:
          Repeat:
            For each rule (premises -> conclusion):
              If all premises are in facts and conclusion is NOT yet known:
                Add conclusion to facts
                Mark changed = True
          Until no new facts are added.

        Returns the final fact set.
        """
        changed = True

        while changed:
            changed = False

            for premises, conclusion in self.rules:
                if conclusion in self.facts:
                    # Already derived – skip
                    continue

                if all(premise in self.facts for premise in premises):
                    self.facts.add(conclusion)
                    changed = True

        return set(self.facts)

    # ----------------------------------------------------------
    # Query
    # ----------------------------------------------------------

    def query(self, fact_string):
        """Return True if fact_string is currently known."""
        return str(fact_string) in self.facts