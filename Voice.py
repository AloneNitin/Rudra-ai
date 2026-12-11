# RUDRA - Speaking Awaaz - Bolega Punjabi ch!

# Pehla - Eh Install Karna:
# pip install pyttsx3

import pyttsx3

def bolo(gall):
    engine = pyttsx3.init()
    # Awaaz - Thodi Slow - Taake Samajh Aave
    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1.0)
    print(f"Rudra Keh Reha Hai: {gall}")
    engine.say(gall)
    engine.runAndWait()

# Test Karo!
bolo("Sat Sri Akal Veere! Main Rudra Haan!")
bolo("Main Amritsar To Haan! Tuhada Ki Haal Hai?")
bolo("Main Tuhadi Har Gal Sun Sakda Haan - Te Jawaab De Sakda Haan!")

print("Rudra - Hun Bol Sakda Hai!")￼Enter
