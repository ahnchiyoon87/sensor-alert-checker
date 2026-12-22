import csv

THRESHOLD = 58

with open("sensor_log.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    exceeded = []
    max_temperature = None
    max_time = None

    for row in reader:
        temperature = float(row["온도"])
        if max_temperature is None or temperature > max_temperature:
            max_temperature = temperature
            max_time = row["시간"]
        if temperature >= THRESHOLD:
            exceeded.append(row)

print(f"기준값({THRESHOLD}도) 초과 기록:")
if exceeded:
    for row in exceeded:
        print(f'{row["시간"]}: {row["온도"]}도')
else:
    print("없음")

print(f"초과 횟수: {len(exceeded)}회")
if max_temperature is not None:
    print(f"최고 온도: {max_time} {max_temperature}도")
else:
    print("최고 온도: 없음")
print(f"({THRESHOLD}도를 넘은 기록만 셌습니다)")
