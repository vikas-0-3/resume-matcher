import re

text = "Contact me at manan@gmail.com for more information."

pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

email = re.search(pattern, text)

if email:
    print(email.group())
else:
    print("No email found")