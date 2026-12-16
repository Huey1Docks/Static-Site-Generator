text = "Hello_world `code` *important*"

delimiter = ["**", "`", "_"]

text_list = []
for n in delimiter:
    text_list.append(text.split(n))


n = text.split("*")
print(text)
