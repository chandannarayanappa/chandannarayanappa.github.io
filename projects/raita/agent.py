"""Local LangGraph resource navigator. No model API or personal data required."""
import json
import sys
import re
from pathlib import Path
from typing import TypedDict
from langgraph.graph import START, END, StateGraph

DATA = json.loads(Path(__file__).with_name("resources.json").read_text(encoding="utf8"))


class State(TypedDict, total=False):
    question: str
    english: bool
    matches: list[str]
    cards: list[dict]
    status: str


def grams(text):
    return {text[i:i+3] for i in range(len(text)-2)}


def score(question, example):
    term = example.lower()
    if term.isascii():
        if re.search(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", question):
            return 1.0
        if len(term) < 6:
            return 0.0
    elif term in question:
        return 1.0
    # Character trigram overlap tolerates spelling variants without tokenizing Kannada.
    a, b = grams(question), grams(term)
    return len(a & b) / len(a | b) if a and b else 0.0


def retrieve(state):
    question = state["question"].lower().strip()
    if not 1 <= len(question) <= 300:
        raise ValueError("Use 1–300 characters")
    hits = [key for key, item in DATA.items()
            if max(score(question, term) for term in item["examples"]) >= .48]
    return {"matches": hits}


def resolve(state):
    language = int(state.get("english", False))
    return {"status": "matched", "cards": [
        {"title": DATA[k]["title"][language], "note": DATA[k]["note"][language],
         "url": DATA[k]["url"]} for k in state["matches"]]}


def clarify(state):
    return {"status": "choose_topic", "cards": [],
            "matches": list(DATA)}


graph = StateGraph(State)
graph.add_node("retrieve", retrieve)
graph.add_node("resolve", resolve)
graph.add_node("clarify", clarify)
graph.add_edge(START, "retrieve")
graph.add_conditional_edges("retrieve", lambda s: "resolve" if s["matches"] else "clarify",
                            ["resolve", "clarify"])
graph.add_edge("resolve", END)
graph.add_edge("clarify", END)
agent = graph.compile()


if __name__ == "__main__":
    result = agent.invoke({"question": " ".join(sys.argv[1:]), "english": False})
    result.pop("question")
    print(json.dumps(result, ensure_ascii=False, indent=2))
