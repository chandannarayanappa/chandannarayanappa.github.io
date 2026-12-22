from relay import server, dispatch, post, snapshot
from tempfile import TemporaryDirectory
from threading import Thread
from contextlib import contextmanager


@contextmanager
def running(path, replica=False):
    with server(path, 0, replica) as app:
        thread = Thread(target=app.serve_forever, daemon=True)
        thread.start()
        try:
            yield "http://127.0.0.1:" + str(app.server_port)
        finally:
            app.shutdown()
            thread.join()


def lose_ack(url, event):
    post(url, event)
    raise TimeoutError("Lost acknowledgement")


def demo():
    with TemporaryDirectory() as root:
        a, b = root+"/a", root+"/b"
        with running(a) as source, running(b, True) as replica:
            for i, qty in enumerate([8, 11, 14], 1):
                post(source+"/inventory", {"id": str(i), "sku": "tea", "qty": qty})
            url = replica+"/events"
            for tick, send in [(0, lose_ack), (0, post), (0, post), (3, post)]:
                result = dispatch(a, url, lambda: tick, send)
                print(result, snapshot(b)["inventory"])
            return snapshot(a), snapshot(b)


if __name__ == "__main__":
    source, replica = demo()
    assert source["inventory"] == replica["inventory"]
    print("Converged after", sum(r["attempts"] for r in source["outbox"]), "attempts")
