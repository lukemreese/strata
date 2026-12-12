"""Unit tests for tools/strata/localmodel against a fake OpenAI-compatible server.

They check the plumbing (transport, JSON repair, schema retries, format fallback, cache,
grading, text extraction). They can't check how good a real model's answers are.

    python3 -m unittest discover -s tools/strata/tests
"""

import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from localmodel import claims, climb, shots, sprites  # noqa: E402
from localmodel.client import read_bytes, Client, LocalModelError, extract_json, run_batch, strict_schema, validate  # noqa: E402


class FakeServer:
    """Serves /v1/models and /v1/chat/completions. `replies` is a list of strings (or
    callables taking the request body) consumed in order; the last one repeats."""

    def __init__(self, replies, models=("fake-vl",), refuse_formats=()):
        self.replies, self.models, self.refuse = list(replies), list(models), set(refuse_formats)
        self.requests = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def send(self, code, obj):
                data = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                self.send(200, {"data": [{"id": m} for m in outer.models]})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                fmt = (body.get("response_format") or {}).get("type")
                if fmt in outer.refuse:
                    return self.send(400, {"error": f"response_format {fmt} not supported"})
                outer.requests.append(body)
                reply = outer.replies.pop(0) if len(outer.replies) > 1 else outer.replies[0]
                text = reply(body) if callable(reply) else reply
                if isinstance(text, dict):  # a full choice (e.g. with logprobs)
                    return self.send(200, {"choices": [text], "usage": {"prompt_tokens": 10, "completion_tokens": 1}})
                self.send(200, {"choices": [{"message": {"content": text}}],
                                "usage": {"prompt_tokens": 10, "completion_tokens": 5}})

        self.httpd = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.httpd.server_port}/v1"

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


SCHEMA = {"type": "object", "required": ["n", "tags"],
          "properties": {"n": {"type": "integer"}, "tags": {"type": "array", "items": {"type": "string"}}}}


class ClientTest(unittest.TestCase):
    def serve(self, *replies, **kw):
        server = FakeServer(replies, **kw)
        self.addCleanup(server.close)
        return server, Client(url=server.url, cache="off")

    def test_extract_json_from_prose_fences_and_reasoning(self):
        self.assertEqual(extract_json('Sure!\n```json\n{"a": [1, 2]}\n```\nDone.'), {"a": [1, 2]})
        self.assertEqual(extract_json('<think>{"a": 0}</think> {"a": 1}'), {"a": 1})
        self.assertEqual(extract_json('reasoning with {braces} </think>{"a": 2}'), {"a": 2})
        with self.assertRaises(ValueError):
            extract_json("no json here")

    def test_validate(self):
        self.assertEqual(validate({"n": 1, "tags": ["x"]}, SCHEMA), [])
        self.assertTrue(validate({"n": "1", "tags": []}, SCHEMA))
        self.assertTrue(validate({"n": True, "tags": []}, SCHEMA))  # a bool is not an integer
        self.assertTrue(validate({"tags": []}, SCHEMA))
        self.assertTrue(validate({"n": 1, "tags": [3]}, SCHEMA))
        self.assertTrue(validate("x", {"type": "string", "enum": ["a", "b"]}))
        self.assertFalse(strict_schema(SCHEMA)["additionalProperties"])

    def test_single_model_is_picked_and_two_need_a_choice(self):
        _, client = self.serve("hi")
        self.assertEqual(client.model(), "fake-vl")
        _, client = self.serve("hi", models=("a", "b"))
        with self.assertRaisesRegex(LocalModelError, "STRATA_LLM_MODEL.*a, b"):
            client.model()

    def test_ask_json_retries_with_the_error(self):
        server, client = self.serve("I think the answer is five.", '{"n": "5", "tags": []}', '{"n": 5, "tags": ["ok"]}')
        self.assertEqual(client.ask_json("count", SCHEMA), {"n": 5, "tags": ["ok"]})
        self.assertEqual(len(server.requests), 3)
        self.assertIn("rejected", server.requests[2]["messages"][-1]["content"])
        self.assertIn("n must be integer", server.requests[2]["messages"][-1]["content"])

    def test_ask_json_gives_up(self):
        _, client = self.serve("never json")
        with self.assertRaisesRegex(LocalModelError, "did not give valid JSON"):
            client.ask_json("count", SCHEMA, retries=1)

    def test_response_format_falls_back_once(self):
        server, client = self.serve('{"n": 1, "tags": []}', refuse_formats=("json_schema",))
        client.ask_json("a", SCHEMA)
        client.ask_json("b", SCHEMA)
        self.assertEqual([r["response_format"]["type"] for r in server.requests], ["json_object", "json_object"])
        self.assertEqual(client.formats, ["json_object", None])

    def test_images_are_sent_as_data_urls_to_the_vision_model(self):
        server = FakeServer(["ok"], models=("text", "vl"))
        self.addCleanup(server.close)
        client = Client(url=server.url, model="text", vision_model="vl", cache="off")
        client.chat("look", images=[b"\x89PNG fake"])
        client.chat("read")
        self.assertEqual([r["model"] for r in server.requests], ["vl", "text"])
        part = server.requests[0]["messages"][0]["content"][1]
        self.assertTrue(part["image_url"]["url"].startswith("data:image/png;base64,"))

    def test_cache_skips_the_server(self):
        server = FakeServer(["first", "second"])
        self.addCleanup(server.close)
        with tempfile.TemporaryDirectory() as d:
            client = Client(url=server.url, cache=d)
            self.assertEqual(client.chat("q"), "first")
            self.assertEqual(client.chat("q"), "first")
            self.assertEqual(client.chat("other"), "second")
            self.assertEqual((client.calls, client.cache_hits), (2, 1))

    def test_unreachable_server_says_how_to_fix_it(self):
        client = Client(url="http://127.0.0.1:1/v1", cache="off", timeout=2)
        with self.assertRaisesRegex(LocalModelError, "no local model at.*STRATA_LLM_URL"):
            client.models()

    def test_batch_keeps_going_after_one_bad_item_but_not_without_a_server(self):
        def fn(i):
            if i == 2:
                raise LocalModelError("fake did not give valid JSON")
            return {"v": i}
        self.assertEqual(run_batch([1, 2, 3], fn, quiet=True), [{"v": 1}, {"error": "fake did not give valid JSON"}, {"v": 3}])
        dead = Client(url="http://127.0.0.1:1/v1", cache="off", timeout=2)
        with self.assertRaises(LocalModelError):
            run_batch([1], lambda i: {"m": dead.models()}, quiet=True)


class SpritesTest(unittest.TestCase):
    def test_every_species_has_keywords(self):
        self.assertEqual(sprites.missing_keywords(), [])

    def test_keyword_tables_name_real_plans_and_species(self):
        import sprites as art
        self.assertEqual(set(sprites.PLAN_ACCEPT), set(art.TAXONOMY))
        self.assertEqual(set(sprites.SPECIES_ACCEPT) - set(art.SPECIES_PLAN), set())

    def test_grading(self):
        horse = sprites.accept("equus")
        self.assertEqual(sprites.grade(["Horse", "donkey"], horse), "top1")
        self.assertEqual(sprites.grade(["deer", "a small horses", "dog"], horse), "top3")
        self.assertEqual(sprites.grade(["seahorse", "cow"], horse), "miss")
        self.assertEqual(sprites.grade(["cattle"], sprites.accept("panthera")), "miss")  # "cat" is a whole word
        self.assertEqual(sprites.grade(["saber-toothed cat"], sprites.accept("hoplophoneus")), "top1")
        self.assertEqual(sprites.grade(["deer"], sprites.accept("eohippus")), "top1")  # dawn horses only
        self.assertEqual(sprites.grade([], horse), "miss")

    def test_review_renders_asks_and_reports(self):
        server = FakeServer(['{"guesses": ["rat", "squirrel"], "sees": "small furry body"}'])
        self.addCleanup(server.close)
        with tempfile.TemporaryDirectory() as out:
            rows = sprites.review(Client(url=server.url, cache="off"), out, ["mesodma", "knightia"], quiet=True)
            self.assertEqual({r["folder"]: r["grade"] for r in rows}, {"mesodma": "top1", "knightia": "miss"})
            png = read_bytes(os.path.join(out, "sprites", "mesodma.png"))
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(png[16:24], (384).to_bytes(4, "big") * 2)
            text = sprites.report(rows, "fake-vl")
            self.assertIn("1 missed", text)
            self.assertIn("*Mesodma*", text)


class ClaimsTest(unittest.TestCase):
    def test_absolutes_need_no_hedge(self):
        text = ("It was the largest predator of its time. It was probably the first true dog. "
                "Among the oldest known bats. It never climbed. The last of the raptors.")
        self.assertEqual([w.lower() for _, w in claims.absolutes(text)], ["the largest", "the last of"])

    def test_codex_and_map_texts(self):
        codex = dict(claims.codex_texts())
        self.assertEqual(len(codex), len(claims.SPECIES))
        self.assertIn("Site:", codex["codex:Mesodma"])
        maps = dict(claims.map_texts())
        text = maps["map:StrataLevee_Text_ReturnToCamp"]
        self.assertEqual(text, "The air shimmers at the edge of the reconstruction. Return to camp?")

    def test_extract_and_report(self):
        server = FakeServer([json.dumps({"claims": [
            {"claim": "Mesodma weighed 50 g", "kind": "size", "hedged": False, "risk": "high"},
            {"claim": "Mesodma probably ate seeds", "kind": "ecology", "hedged": True, "risk": "low"}]})])
        self.addCleanup(server.close)
        items = [("codex:Mesodma", "It was the first. It probably ate seeds.")]
        extracted = claims.extract(Client(url=server.url, cache="off"), items, quiet=True)
        text = claims.report(items, extracted, "fake")
        self.assertIn('"It was the first." (**the first**)', text)
        self.assertLess(text.index("weighed 50 g"), text.index("probably ate seeds"))
        self.assertIn("None.", claims.report([("x", "It may be old.")], None, None))


class ShotsTest(unittest.TestCase):
    def test_flagged_first(self):
        server = FakeServer([
            '{"screen": "A battle.", "text": "", "faults": [], "note": ""}',
            '{"screen": "A sign.", "text": "The lev", "faults": ["text_cut_off"], "note": "second line"}'])
        self.addCleanup(server.close)
        with tempfile.TemporaryDirectory() as d:
            for name in ("001_a.png", "002_b.png"):
                with open(os.path.join(d, name), "wb") as f:
                    f.write(b"\x89PNG" + name.encode())
            files = shots.find([d])
            rows = shots.review(Client(url=server.url, cache="off"), files, quiet=True)
            text = shots.report(rows, "fake", d)
            self.assertIn("2 screenshots, **1 to look at**", text)
            self.assertIn("| `002_b.png` | text_cut_off | second line |", text)

    def test_invalid_fault_is_rejected_then_retried(self):
        server = FakeServer(['{"screen": "x", "text": "", "faults": ["ugly"], "note": ""}',
                             '{"screen": "x", "text": "", "faults": [], "note": ""}'])
        self.addCleanup(server.close)
        with tempfile.NamedTemporaryFile(suffix=".png") as f:
            rows = shots.review(Client(url=server.url, cache="off"), [f.name], quiet=True)
        self.assertEqual(rows[0]["faults"], [])
        self.assertEqual(len(server.requests), 2)


if __name__ == "__main__":
    unittest.main()


def logprob_choice(probs):
    """A chat choice whose first token has these top log-probabilities."""
    import math
    top = [{"token": t, "logprob": math.log(p)} for t, p in probs.items()]
    return {"message": {"content": top[0]["token"]}, "logprobs": {"content": [{"token": top[0]["token"],
            "logprob": top[0]["logprob"], "top_logprobs": top}]}}


class OptionProbsTest(unittest.TestCase):
    def test_letters_are_renormalised_and_noise_tokens_ignored(self):
        server = FakeServer([logprob_choice({"B": 0.6, " A": 0.2, "The": 0.15, "C)": 0.05})])
        self.addCleanup(server.close)
        probs = Client(url=server.url, cache="off").option_probs("q", "ABC")
        self.assertAlmostEqual(probs["B"], 0.6 / 0.85)
        self.assertAlmostEqual(probs["A"], 0.2 / 0.85)
        self.assertAlmostEqual(sum(probs.values()), 1.0)
        body = server.requests[0]
        self.assertTrue(body["logprobs"])
        self.assertEqual(body["reasoning_effort"], "none")
        self.assertEqual(body["max_tokens"], 1)

    def test_a_server_without_logprobs_says_so(self):
        server = FakeServer(["B"])
        self.addCleanup(server.close)
        with self.assertRaisesRegex(LocalModelError, "no logprobs"):
            Client(url=server.url, cache="off").option_probs("q", "AB")


class ClimbTest(unittest.TestCase):
    def test_knobs_skip_presentation_and_bound_each_value(self):
        k = climb.knobs({"front": 1.0, "ramps": {}, "spots": ((1, 2),), "tail": 20.0, "n": 4,
                         "spine": (0.3, 4.0), "bank": -100, "flag": True, "zero": 0.0})
        self.assertEqual(set(k), {"tail", "n", "spine[0]", "spine[1]", "bank"})
        self.assertEqual(k["tail"], (15.0, 25.0, False))
        self.assertEqual(k["bank"], (-125.0, -75.0, True))
        self.assertEqual(climb.put({"spine": (0.3, 4.0)}, {}, "spine[1]", 5.0), {"spine": (0.3, 5.0)})

    def test_nested_knobs_keep_their_siblings(self):
        params = {"leg": {"h": 15.0, "fr": (2.3, 1.5), "foot": "cloven"}, "head": {"ml": 8.6}}
        k = climb.knobs(params)
        self.assertEqual(set(k), {"leg.h", "leg.fr[0]", "leg.fr[1]", "head.ml"})
        self.assertEqual(climb.get(params, "leg.fr[1]"), 1.5)
        spec = climb.put({"leg": {"h": 15.0}}, params, "leg.fr[0]", 2.0)
        self.assertEqual(spec["leg"], {"h": 15.0, "fr": (2.0, 1.5), "foot": "cloven"})
        self.assertEqual(climb.put({}, params, "head.ml", 9.0)["head"], {"ml": 9.0})

    def test_rules_reject_a_wrong_animal(self):
        self.assertEqual(climb.broken("heliobatis", {"disc_w": 14.0, "disc_l": 12.5, "tail": 26.0}), [])
        self.assertTrue(climb.broken("heliobatis", {"disc_w": 11.0, "disc_l": 12.5, "tail": 26.0}))

    def test_decoys_drop_right_answers_and_fill_up(self):
        d = climb.decoys("lepisosteus", {"guesses": ["lizard", "fish", "salamander"]})
        self.assertEqual(d[:2], ["lizard", "salamander"])
        self.assertNotIn("fish", d)
        self.assertEqual(len(d), 4)

    def test_score_rotates_the_right_answer_through_every_letter(self):
        def reply(body):  # the model always likes the option named "stingray"
            text = body["messages"][0]["content"][0]["text"]
            letter = next(l[0] for l in text.splitlines() if l.endswith(") stingray"))
            return logprob_choice({letter: 0.7, **{x: 0.1 for x in "ABC" if x != letter}})
        server = FakeServer([reply])
        self.addCleanup(server.close)
        s = climb.score(Client(url=server.url, cache="off"), b"png", "stingray", ["dog", "hedgehog"])
        self.assertAlmostEqual(s, 0.7 / 0.9)
        letters = {next(l[0] for l in r["messages"][0]["content"][0]["text"].splitlines() if "stingray" in l)
                   for r in server.requests}
        self.assertEqual(letters, {"A", "B", "C"})

    def test_climb_keeps_only_improvements_and_writes_a_report(self):
        calls = {"n": 0}

        def reply(body):
            if "logprobs" not in body:  # the holdout blind question
                return json.dumps({"guesses": ["stingray"], "sees": "a flat disc"})
            calls["n"] += 1
            return logprob_choice({"A": 0.5, "B": 0.5})
        server = FakeServer([reply])
        self.addCleanup(server.close)
        with tempfile.TemporaryDirectory() as out:
            r = climb.climb(Client(url=server.url, cache="off"), "heliobatis", out, steps=3, wrong=["dog"],
                            log=lambda *a: None)
            self.assertEqual(r["changed"], {})  # a flat score never beats the start
            self.assertEqual(r["holdout"]["after"]["grade"], "top1")
            self.assertTrue(os.path.exists(os.path.join(out, "climb", "heliobatis", "best.png")))
            self.assertIn("No change beat the start", climb.report([r], "fake"))
        self.assertGreater(calls["n"], 2)

    def test_a_candidate_that_overflows_a_view_is_not_scored(self):
        spec = dict(climb.load_species("antilocapra").spec, ow_end=dict(head=1.8, legs=0.72, horn=1.4))
        with tempfile.TemporaryDirectory() as out, self.assertRaises(SystemExit):
            climb.render("antilocapra", spec, os.path.join(out, "x.png"))
