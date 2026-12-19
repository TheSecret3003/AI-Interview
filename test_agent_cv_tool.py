"""Check: the interview agent calls get_candidate_cv and feeds the CV back to the LLM.

Uses a stub LLM (no OpenRouter key needed) but the real DB for the CV lookup.
Needs DATABASE_URL and a CV row for EMAIL. Run: python test_agent_cv_tool.py
"""
from dotenv import load_dotenv

load_dotenv()

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, ToolMessage

import ai_interview
from main import app

EMAIL = "siti@email.com"


class StubLLM:
    """Turn 1: ask for the CV. Turn 2: answer with a question, recording what it saw."""

    seen_tool_result = None

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        tool_msgs = [m for m in messages if isinstance(m, ToolMessage)]
        if not tool_msgs:
            return AIMessage("", tool_calls=[{"name": "get_candidate_cv", "args": {}, "id": "c1"}])
        StubLLM.seen_tool_result = tool_msgs[0].content
        return AIMessage('{"done": false, "question": "Ceritakan pengalaman mengajar Anda."}')


ai_interview.get_llm = lambda **kw: StubLLM()

client = TestClient(app)
body = {"role": "Guru", "name": "Siti", "qa_pairs": [{"question": "Perkenalkan diri.", "answer": "Saya Siti."}]}

client.cookies.set("user_email", EMAIL)
res = client.post("/interview-agent/next", json=body).json()
assert res == {**res, "done": False, "question": "Ceritakan pengalaman mengajar Anda."}, res
cv = StubLLM.seen_tool_result
assert cv and cv not in ("No CV found for this candidate.", "CV could not be loaded."), cv

# The CV is resolved from the login cookie: another user's cookie must not see Siti's CV.
client.cookies.set("user_email", "nobody@example.com")
client.post("/interview-agent/next", json=body)
assert StubLLM.seen_tool_result == "No CV found for this candidate.", StubLLM.seen_tool_result

print("OK - agent read", len(cv), "chars of CV via tool")
