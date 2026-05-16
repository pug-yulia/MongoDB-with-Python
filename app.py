from pymongo import MongoClient
from bson.objectid import ObjectId

client = MongoClient("mongodb://localhost:27017/")
db = client["hsk_words"]

def add_level():
    level = int(input("Level number (1-6): "))
    name = input("Name (e.g. HSK 1): ")
    description = input("Description (e.g. Beginner): ")
    db.levels.insert_one({ "level": level, "name": name, "description": description })
    print("Level added!")

def list_levels():
    levels = db.levels.find()
    for l in levels:
        print(f"{l['_id']} | {l['name']} - {l['description']}")

def add_word():
    list_levels()
    level_id = input("Enter level ID: ")
    word = input("Word (e.g. 你好): ")
    pinyin = input("Pinyin: ")
    meaning = input("Meaning: ")
    example = input("Example sentence: ")
    db.words.insert_one({
        "level_id": ObjectId(level_id),
        "word": word,
        "pinyin": pinyin,
        "meaning": meaning,
        "example_sentence": example
    })
    print("Word added!")

def list_words():
    words = db.words.find()
    for w in words:
        print(f"{w['_id']} | {w['word']} ({w['pinyin']}) - {w['meaning']}")

def update_word():
    list_words()
    word_id = input("Enter word ID to update: ")
    meaning = input("New meaning: ")
    db.words.update_one({ "_id": ObjectId(word_id) }, { "$set": { "meaning": meaning } })
    print("Word updated!")

def delete_word():
    list_words()
    word_id = input("Enter word ID to delete: ")
    db.words.delete_one({ "_id": ObjectId(word_id) })
    print("Word deleted!")

while True:
    print("\n1. Add level\n2. List levels\n3. Add word\n4. List words\n5. Update word\n6. Delete word\n7. Exit")
    choice = input("Choose: ")
    if choice == "1": add_level()
    elif choice == "2": list_levels()
    elif choice == "3": add_word()
    elif choice == "4": list_words()
    elif choice == "5": update_word()
    elif choice == "6": delete_word()
    elif choice == "7": break