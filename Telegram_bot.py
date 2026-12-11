# RUDRA - Telegram Bot
# Hun Tu - Telegram te - Rudra Naal Gall Kar Sakenga!

print("RUDRA - Telegram Bot - ON Hai!")

# Rudra da Telegram - Kaam
def rudra_reply(msg):
    msg = msg.lower()
    if "hi" in msg or "hello" in msg or "sat sri akal" in msg:
        return "Sat Sri Akal Veere! Main RUDRA Haan! Ki Haal Hai?"
    elif "sikh" in msg:
        return "Main Ajj 5 Gallan Sikhiya! Kal Hor Sikhunga!"
    elif "video" in msg:
        return "Meri Video - YouTube te Aa Rahi Hai! RUDRA AI Channel te!"
    else:
        return "Main Eh Yaad Kar Leya! Telegram Storage ch Save Kar Ditta!"

# Test
print(rudra_reply("Sat Sri Akal"))
print(rudra_reply("Ajj Ki Sikhya?"))
print(rudra_reply("Video Kado Aaugi?"))￼Enter
