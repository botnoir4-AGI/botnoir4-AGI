
def abstract_data(raw_input):
    # Mengubah data mentah menjadi representasi simbolik untuk efisiensi kognitif
    return { "key": hash(str(raw_input)), "type": type(raw_input).__name__ }
