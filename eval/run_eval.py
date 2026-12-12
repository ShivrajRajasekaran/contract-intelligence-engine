import json
import time
from app.answer import answer
from app.store import client


def norm(s):
    return s.lower().replace(",", "").replace("-", " ")


cases = json.load(open("eval/questions.json"))
correct = verified = 0
total_time = 0.0

for c in cases:
    start = time.time()
    r = answer(c["q"])
    took = time.time() - start
    total_time += took

    ok = all(norm(e) in norm(r["answer"]) for e in c["expect"])
    correct += ok
    verified += r["verified"]

    print(f"{'PASS' if ok else 'FAIL'}  verified={r['verified']}  {took:.1f}s  {c['q']}")
    if not ok:
        print("    got:", r["answer"][:200])
    if not r["verified"]:
        for cit in r["citations"]:
            print(f"    quote p{cit['page']}: {cit['quote'][:150]}")

n = len(cases)
print(f"\nAccuracy {correct}/{n}   Verified {verified}/{n}   Avg latency {total_time/n:.1f}s")
client.close()