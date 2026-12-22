# 58도 근처의 온도 세 개로 checker.py를 돌려 보고, 경보를 맞게 세는지 확인합니다.
import pathlib
import subprocess
import sys
import tempfile

CASES = [("57.9", "넘지 않음"), ("58.0", "넘지 않음"), ("58.1", "넘음")]
EXPECTED = "초과 횟수: 1회"

checker = pathlib.Path(__file__).resolve().with_name("checker.py")
with tempfile.TemporaryDirectory() as folder:
    rows = "".join(f"0{hour}:00,{value}\n" for hour, (value, _) in enumerate(CASES))
    pathlib.Path(folder, "sensor_log.csv").write_text("시간,온도\n" + rows, encoding="utf-8")
    result = subprocess.run([sys.executable, "-X", "utf8", str(checker)], cwd=folder, capture_output=True, encoding="utf-8")

print("넣어 본 온도:", ", ".join(f"{value}도({word})" for value, word in CASES))
print("checker.py가 낸 결과:")
print(result.stdout or result.stderr)

if EXPECTED in result.stdout:
    print("통과: 58도를 넘은 기록 1개만 경보로 셌습니다.")
else:
    print(f"실패: 「{EXPECTED}」가 나와야 합니다. 58.0도는 58도를 넘은 것이 아닙니다.")
    sys.exit(1)
