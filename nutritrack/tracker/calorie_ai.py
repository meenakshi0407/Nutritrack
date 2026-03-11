food_db = {

    "roti":120,
    "rice":200,
    "dal":180,
    "egg":78,
    "apple":95,
    "banana":105,
    "milk":120,
    "bread":80,
    "chicken":250,
    "biryani":400
}


def estimate_calories(food_text):

    total = 0
    words = food_text.lower().split()

    for word in words:

        if word in food_db:
            total += food_db[word]

    return total