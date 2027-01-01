import copy
import json
import unittest

import draft8
import draft9
import run


class FourthEditionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = run.ROOT / "full/scorm2004.jsonl"
        cls.records = dict(map(json.loads, path.read_bytes().splitlines()))

    def test_sequencing_lexical_pairs(self):
        prefix = "scorm2004-lexical-"

        def source(case):
            return (run.ROOT / "fixtures" / (prefix + case) / "imsmanifest.xml").read_text()

        words = source("words")
        for field in (
            "choice", "choiceExit", "flow", "forwardOnly", "useCurrentAttemptObjectiveInfo",
            "useCurrentAttemptProgressInfo", "tracked", "completionSetByContent",
            "objectiveSetByContent", "rollupObjectiveSatisfied", "rollupProgressCompletion",
            "reorderChildren", "preventActivation", "constrainChoice", "measureSatisfactionIfActive",
        ):
            for value, digit in [("false", "0"), ("true", "1")]:
                attribute = f' {field}="{value}"'
                self.assertEqual(words.count(attribute), 1, attribute)
                words = words.replace(attribute, f' {field}="{digit}"')
        self.assertEqual(words, source("digits"))
        self.assertEqual(self.records[prefix + "words"], self.records[prefix + "digits"])

        for case, field in [("percent-space", "minimumPercent"),
                            ("weight-space", "objectiveMeasureWeight")]:
            xml = source("decimal").replace(f'{field}="0.50000"', f'{field}=" 0.50000 "')
            self.assertEqual(xml, source(case))
            expected = copy.deepcopy(self.records[prefix + "decimal"])
            org = expected["metadata"]["manifest"]["organizations"]["organizationList"][0]
            rules = org["items"][0]["sequencing"]["rollupRules"]
            if field == "minimumPercent":
                rules["rollupRuleList"][0]["authoredMinimumPercent"] = " 0.50000 "
            else:
                rules["authoredObjectiveMeasureWeight"] = " 0.50000 "
            self.assertEqual(expected, self.records[prefix + case])

    def test_schemas_reject_values_that_are_not_models(self):
        case = "scorm2004-intake-maps-digits"
        for entry in (None, False, 42, "x", []):
            record = copy.deepcopy(self.records[case])
            org = record["metadata"]["manifest"]["organizations"]["organizationList"][0]
            seq = org["items"][0]["sequencing"]
            seq["adlObjectives"]["objectiveList"][0]["mapInfoList"] = [entry]
            with self.assertRaises(ValueError):
                run.validate(run.validator("full"), record, "map")
            with self.assertRaises(ValueError):
                run.validate(run.validator("objective-groups"), seq, "map")
        record = copy.deepcopy(self.records["scorm2004-lexical-decimal"])
        org = record["metadata"]["manifest"]["organizations"]["organizationList"][0]
        org["items"][0]["sequencing"]["rollupRules"] = False
        with self.assertRaises(ValueError):
            run.validate(run.validator("full"), record, "rollup")

    def test_earlier_editions_omit_source_fields(self):
        for case, record in self.records.items():
            metadata = record.get("metadata") or {}
            if metadata.get("moduleEditionType") != "SCORM_2004_4TH_EDITION":
                text = json.dumps(record)
                self.assertNotRegex(text, r'"(authored|effective)[A-Z]', case)

    def test_pairs_differ_only_in_the_intended_source_attribute(self):
        folder = run.ROOT / "fixtures"

        def source(case):
            return (folder / ("scorm2004-facts-" + case) / "imsmanifest.xml").read_text()

        base = source("base")
        for name, old, new in [
            ("write-false", 'targetID="urn:demo:notes"', 'targetID="urn:demo:notes" writeSharedData="false"'),
            ("seq-any", "<imsss:ruleConditions>", '<imsss:ruleConditions conditionCombination="any">'),
            ("roll-all", "<imsss:rollupConditions>", '<imsss:rollupConditions conditionCombination="all">'),
            ("zero", "P1M", "PT0S"),
            ("absent", ' attemptAbsoluteDurationLimit="P1M"', ""),
            ("combined", "P1M", "P5Y6M4DT12H30M58.55S"),
        ]:
            with self.subTest(case=name):
                self.assertIn(old, base)
                self.assertEqual(base.replace(old, new), source(name))

    def test_missing_authored_keys_are_not_omissions(self):
        schema = run.validator("full")
        for key in ("authoredWriteSharedData", "authoredConditionCombination",
                    "authoredAttemptAbsoluteDurationLimit"):
            record = copy.deepcopy(self.records["scorm2004-facts-absent"])
            item = record["metadata"]["manifest"]["organizations"]["organizationList"][0]["items"][0]
            seq = item["sequencing"]
            group = seq["sequencingRules"]["preConditionRules"][0]["ruleConditions"]
            model = next(m for m in (item["data"]["mapList"][0], group, seq["limitConditions"])
                         if key in m)
            self.assertIsNone(model.pop(key))
            with self.assertRaisesRegex(ValueError, key):
                run.validate(schema, record, "missing")

    def test_legacy_projection_keeps_decimal_tokens_and_user_keys(self):
        wire = (b'{"metadata":{"dataFromLms":{"authoredWriteSharedData":"lesson"},'
                b'"manifest":{"limitConditions":{"attemptAbsoluteDurationLimit":1.200000000,'
                b'"authoredAttemptAbsoluteDurationLimit":"PT1.20S"}},'
                b'"moduleEditionType":"SCORM_2004_4TH_EDITION"}}\n')
        self.assertEqual(wire.replace(b',"authoredAttemptAbsoluteDurationLimit":"PT1.20S"', b''),
                         draft8.project(wire))

    def intake(self, suffix):
        return self.records["scorm2004-intake-" + suffix]["metadata"]["manifest"]

    def first(self, suffix):
        return self.intake(suffix)["organizations"]["organizationList"][0]["items"][0]

    def test_independent_group_replacements(self):
        baseline = self.intake("groups-absent")
        definition = baseline["sequencingCollection"]["sequencingList"][0]
        self.assertEqual("shared", definition["id"])
        expected = set(definition) - {"id", "idRef"}
        for variant in ("empty", "replace"):
            prefix = "scorm2004-intake-group-" + variant + "-"
            seen = set()
            for name, record in self.records.items():
                if not name.startswith(prefix):
                    continue
                manifest = record["metadata"]["manifest"]
                self.assertEqual(baseline["sequencingCollection"], manifest["sequencingCollection"])
                local, sibling = manifest["organizations"]["organizationList"][0]["items"]
                self.assertEqual("shared", sibling["sequencing"]["idRef"])
                self.assertEqual(self.first("groups-absent")["sequencing"], sibling["sequencing"])
                self.assertEqual("shared", local["sequencing"]["idRef"])
                changed = [k for k in expected if local["sequencing"][k] is not None]
                self.assertEqual(1, len(changed), name)
                key = changed[0]
                self.assertIsInstance(local["sequencing"][key], dict)
                self.assertNotEqual(definition[key], local["sequencing"][key])
                seen.add(key)
            excluded = {"objectives", "adlObjectives"} if variant == "empty" else set()
            self.assertEqual(expected - excluded, seen)

    def test_invalid_empty_objective_groups_have_structural_diagnostics(self):
        schema = run.validator("objective-groups")
        for case in ("absent", "empty", "replace"):
            run.validate(schema, self.first("groups-" + case)["sequencing"], case)
        for family, path in (("ims", "objectives.primaryObjective"),
                             ("adl", "adlObjectives.objectiveList")):
            seq = self.first("groups-invalid-" + family)["sequencing"]
            with self.assertRaises(ValueError) as exc:
                run.validate(schema, seq, family)
            self.assertIn("$." + path, str(exc.exception))

    def test_legacy_projections_preserve_number_tokens_and_draft9_facts(self):
        wire = (b'{"metadata":{"manifest":{"rollupRules":{"authoredObjectiveMeasureWeight":'
                b'"0.5000","objectiveMeasureWeight":0.5},"ruleConditions":'
                b'{"authoredConditionCombination":null,"conditionCombination":"any",'
                b'"effectiveConditionCombination":"all"}},"moduleEditionType":'
                b'"SCORM_2004_4TH_EDITION","weight":0.5000000000000000100}}\n')
        legacy = wire.replace(b'"authoredObjectiveMeasureWeight":"0.5000",', b'')
        self.assertEqual(legacy, draft9.project(wire))
        self.assertEqual(draft8.project(legacy), draft8.project(wire))
        self.assertEqual(draft9.project(legacy), legacy)

    def test_all_new_fields_are_required_at_their_source(self):
        schema = run.validator("full")
        record = self.records["scorm2004-intake-groups-replace"]
        seq = self.first("groups-replace")["sequencing"]
        rollup = seq["rollupRules"]
        primary = seq["objectives"]["primaryObjective"]
        condition = seq["sequencingRules"]["postConditionRules"][0]["ruleConditions"]
        models = [primary, primary["mapInfo"][0], rollup, rollup["rollupRuleList"][0],
                  condition["ruleConditionList"][0],
                  seq["adlObjectives"]["objectiveList"][0]["mapInfoList"][0]]
        threshold = self.first("threshold-empty")["completionThreshold"]
        seen = set()
        for model in models + [threshold]:
            source = self.records["scorm2004-intake-threshold-empty"] if model is threshold else record
            for key in draft8.DRAFT10.intersection(model):
                seen.add(key)
                value = model.pop(key)
                try:
                    with self.assertRaisesRegex(ValueError, key):
                        run.validate(schema, source, "missing")
                finally:
                    model[key] = value
        self.assertEqual(draft8.DRAFT10, seen)
