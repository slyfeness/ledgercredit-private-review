import json
import unittest

from run_reader_test import execute, validate


def reply(content,finish="stop"):
    return 200,json.dumps({"choices":[{"finish_reason":finish,"message":{"content":content,"reasoning":"synthetic"}}],
                           "usage":{"prompt_tokens":12,"completion_tokens":4}})


class ReaderTest(unittest.TestCase):
    def test_whole_needs_exactly_all_steps_without_reordering(self):
        first={"step":1,"labels":[],"tier":"无进展"}
        second={"step":2,"labels":["改正"],"tier":"有进展"}
        self.assertEqual(validate({"steps":[second,first]},2),[])
        self.assertTrue(validate({"steps":[first,first]},2))
        self.assertTrue(validate({"steps":[{**first,"step":True},second]},2))
        self.assertTrue(validate({"steps":[first,{**second,"labels":["bad"]}]},2))
        self.assertTrue(validate({"steps":[first,{**second,"tier":"bad"}]},2))

    def test_send_user_verbatim_and_retry_length_with_exact_same_request(self):
        seen=[]
        responses=[reply('{"labels":[],"tier":"bad"}'),reply("unfinished","length"),reply('{"labels":[],"tier":"无进展"}')]
        def send(url,wire):
            seen.append(wire)
            return responses[len(seen)-1]
        item={"id":"fake","user":"first\nsecond\n"}
        result=execute(item,"system\n","http://127.0.0.1:42/v1",send)
        self.assertTrue(result["passed"])
        self.assertEqual(seen[0]["messages"][0]["content"],"system\n")
        self.assertEqual(seen[0]["messages"][1]["content"],item["user"])
        self.assertTrue(seen[1]["messages"][0]["content"].startswith("system\n"))
        self.assertIn("tier",seen[1]["messages"][0]["content"])
        self.assertEqual(seen[1],seen[2])
        self.assertEqual(result["attempts"][-1]["kind"],"truncation_retry")

    def test_second_truncation_is_terminal_even_if_parseable(self):
        seen=[]
        def send(url,wire):
            seen.append(wire)
            return reply('{"labels":[],"tier":"无进展"}',"length")
        result=execute({"id":"fake","user":"question"},"prompt","http://127.0.0.1:42/v1",send)
        self.assertFalse(result["passed"])
        self.assertEqual(len(seen),2)
        self.assertEqual(seen[0],seen[1])
        self.assertIsNone(result["parsed"])
        self.assertEqual(result["attempts"][-1]["parsed"]["tier"],"无进展")
