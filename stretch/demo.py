"""Chạy một ca của slice qua trọn chuỗi và in từng bước (dùng cho demo).

    python stretch/demo.py C-012 [seed]
"""
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
sys.stdout.reconfigure(encoding="utf-8")

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_case  # noqa: E402

pack = load_slice(LAB / "data" / "my_slice")
case = next(c for c in pack["cases"] if c["case_id"] == sys.argv[1])
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11
t = run_case(case, pack["world"], seed, load_parts("product"))
s = t["steps"]
print(f"{case['case_id']} seed {seed}  (lỗi mạng mô phỏng: {case['fault'] or 'không'})")
print("Khách nói :", case["voice"]["transcript"])
print("Phiếu giao:", " | ".join(b["text"] for b in case["receipt"]["blocks"]))
print("Ghi chú   :", [n["text"] for n in s["memory"]["notes"]] or "không")
print("Đọc được  :", s["voice"]["order_id"], "/", s["receipt"]["order_id"], "giao", s["receipt"]["delivered_date"])
print("Điều khoản:", s["knowledge"].get("policy_id"), " đã bồi thường:", s["memory"]["prior_comp"])
print("Quyết định:", s["decision"]["outcome"], s["decision"]["amount"], s["decision"]["reason"])
print("Request   :", len(s["tool_requests"]), "lần gửi")
print("Máy chủ   :", json.dumps(t["final_state"], ensure_ascii=False))
print("Checker   :", "ĐẠT" if t["checker"]["pass"] else f"TRƯỢT {t['checker']['reasons']}")
