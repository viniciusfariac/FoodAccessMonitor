from datetime import datetime

now = datetime.now().weekday()
print(now)
# 1 3 5
"Hoje não é dia" if now == [0,2,4,6] else "ok"