"""Offline incident recommendations with evidence and abstention."""
from pathlib import Path
import json
import sys
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.linear_model import LogisticRegression


def rows(name):
    return [line.split("\t", 1) for line in Path(__file__).with_name(name+".tsv").read_text().splitlines()]


def clean(text):
    text = re.sub(r"\S+@\S+|https?://\S+|\b\d{5,}\b", " ", text)
    return " ".join(w for w in re.findall("[a-z]+", text.lower()) if w not in ENGLISH_STOP_WORDS)


class Router:
    def __init__(self):
        self.data = rows("train")
        labels, texts = zip(*self.data)
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(map(clean, texts))
        self.model = LogisticRegression(C=8, max_iter=500).fit(self.matrix, labels)

    def predict(self, text, margin=.15):
        if not isinstance(text, str) or not text.strip() or len(text) > 2000:
            raise ValueError("Provide 1 to 2000 characters")
        tokens = clean(text).split()
        known = sum(t in self.vectorizer.vocabulary_ for t in tokens)
        overlap = known / max(1, len(tokens))
        query = self.vectorizer.transform([" ".join(tokens)])
        scores = self.model.predict_proba(query)[0]
        first, second = scores.argsort()[::-1][:2]
        candidate = str(self.model.classes_[first])
        gap = float(scores[first] - scores[second])
        similarity = (self.matrix @ query.T).toarray().ravel()
        evidence = [{"team": self.data[i][0], "example": self.data[i][1],
                     "similarity": round(float(similarity[i]), 3)}
                    for i in similarity.argsort()[::-1][:3] if similarity[i] > 0]
        if not evidence or evidence[0]["similarity"] < .25:
            reason = "weak match"
        elif known < 2 or overlap < .6:
            reason = "limited vocabulary coverage"
        elif gap < margin:
            reason = "ambiguous scores"
        elif evidence[0]["team"] != candidate:
            reason = "nearest example disagrees"
        else:
            reason = "supported"
        return {"team": candidate if reason == "supported" else "review",
                "reason": reason, "margin": round(gap, 4), "evidence": evidence}


def evaluate(model, margin=.15, dataset="eval"):
    cases = rows(dataset)
    decisions = [(label, model.predict(text, margin)["team"], text) for label, text in cases]
    routed = sum(pred != "review" for _, pred, _ in decisions)
    correct = sum(label == pred != "review" for label, pred, _ in decisions)
    return dict(margin=margin, total=len(cases), routed=routed, correct_routes=correct,
                coverage=round(routed/len(cases), 3),
                precision=round(correct/routed, 3) if routed else None,
                errors=[dict(expected=y, predicted=p, ticket=t) for y,p,t in decisions if y != p])


def serve(model, port=8200):
    class API(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != "/triage":
                return self.send_error(404)
            try:
                n = int(self.headers.get("Content-Length", 0))
                if not 0 < n <= 8192:
                    raise ValueError()
                payload = json.loads(self.rfile.read(n))
                result = model.predict(payload["text"])
                status = 200
            except (KeyError, TypeError, ValueError):
                status, result = 400, {"error": "Expected JSON with nonempty text up to 2000 characters"}
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
    return ThreadingHTTPServer(("127.0.0.1", port), API)


if __name__ == "__main__":
    router = Router()
    args = sys.argv[1:]
    if args == ["serve"]:
        serve(router).serve_forever()
    elif args == ["challenge"]:
        print(json.dumps(evaluate(router, dataset="challenge"), indent=2))
    elif args == ["evaluate"]:
        print(json.dumps([evaluate(router, m) for m in (.05, .15, .30)], indent=2))
    else:
        print(json.dumps(router.predict(" ".join(args) or "card charged twice"), indent=2))
