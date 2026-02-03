class Data(object):
    def __iter__(self):
        yield 1
        yield 2
        yield 3


data = Data()
for d in data:
    print(d)
