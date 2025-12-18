from datetime import datetime, timedelta
date = datetime.now()
correct_day = date - timedelta(days=1)
print(correct_day)
