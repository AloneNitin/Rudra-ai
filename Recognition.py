# RUDRA - Awaaz Recognition - Sunega + Samjhega!

# Pehla - Eh Install Karna - Computer ch:
# pip install SpeechRecognition pyaudio

import speech_recognition as sr

def suno():
    r = sr.Recognizer()
    mic = sr.Microphone()

    print("Rudra Sun Reha Hai... Bolo!")
    with mic as source:
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)

    try:
        # Punjabi + Hindi + English - Sab Samjhega
        text = r.recognize_google(audio, language="pa-IN")
        print(f"Tusi Keha: {text}")

        if "sat sri akal" in text.lower():
            return "Sat Sri Akal Veere! Ki Haal Hai?"
        elif "sher" in text.lower():
            return "Sher - Jungle Da Raja Hai!"
        elif "gaana" in text.lower():
            return "Chal Gaana Sunane Aa!"
        else:
            return f"Main Samajh Gaya - Tusi Keha - {text}"

    except:
        return "Mainu Sunai Nahi Ditta - Dubara Bolo Veere!"

print(suno())
print("Rudra - Hun Sun Sakda Hai!")￼Enter
