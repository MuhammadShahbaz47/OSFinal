data = list(range(10000, 0, -1))
for i in range(len(data)):
    for j in range(len(data)-1):
        if data[j] > data[j+1]:
            data[j], data[j+1] = data[j+1], data[j]