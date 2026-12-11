# RUDRA - Vision ALL - Duniya Dian Sarian Cheezan!

rudra_eyes = {
    # JANWAR
    "Sher": "4 Legs, Yellow, Jungle Da Raja, Dahad Da",
    "Haathi": "Vadda, Grey, Lambi Sund, Vadda Kaan",
    "Kutta": "4 Legs, Wafadar, Bhonkda Hai",
    "Billi": "Chhoti, Meow Kardi, 4 Legs",
    "Ghoda": "4 Legs, Tez Daudda, Savari",
    "Gaa": "4 Legs, Dudh Dindi, Chitti/Kali",
    "Murgha": "2 Legs, Kukdu Koo, Anda Dinda",
    "Bander": "Rukhan Te Chadhda, Kela Khanda",
    "Saap": "Rengda Hai, Lamba, Zeher Wala Ho Sakda",
    "Machhi": "Pani ch Rehndi, Tairdi Hai, Gills",
    "Panda": "Chitta Kala, Bamboo Khanda, Pyara",
    "Penguin": "Kala Chitta, Baraf ch, Ud Nahi Sakda",
    "Ullu": "Raat Nu Jagda, Vaddian Akhan",
    "Mor": "Sohna Khamb, Neela Hara, Nachda Hai",
    "Sheru - Tota": "Hara, Bolda Hai, Ud Da Hai",

    # MANUKH / BODY
    "Manukh": "2 Legs, 2 Hath, Bolda Hai, Sochda Hai",
    "Bacha": "Chhota Manukh, Khelda Hai",
    "Aurat": "Lambi Vaal, Sari / Suit",
    "Baba": "Chitte Vaal, Daadhi, Siane",

    # KHAANA
    "Roti": "Gol, Kank Da, Garam",
    "Chawal": "Chitte, Lambi Dane",
    "Seb": "Laal, Gol, Mitha",
    "Kela": "Peela, Lamba, Mitha",
    "Angoor": "Chhote Gol, Hare / Jamuni",
    "Pizza": "Gol, Cheese, Tasty",
    "Burger": "2 Bun, Vich Sabzi / Tikki",

    # GHAR / CHEEZAN
    "Ghar": "Chhat, Darwaza, Khidki, Rehna",
    "Car": "4 Pahiye, Engine, Chalda Hai",
    "Cycle": "2 Pahiye, Pedal Naal Chalda",
    "Phone": "Chhota, Screen, Bolna / Photo",
    "Laptop": "Keyboard, Screen, Kaam",
    "Kursi": "Bethan Layi, 4 Legs",
    "Kitab": "Panne, Padhna, Gyaan",

    # NATURE / DUNIYA
    "Rukh": "Lamba, Hare Patte, Chha",
    "Phool": "Rang Birange, Khushboo",
    "Pahad": "Ucha, Baraf, Vadda",
    "Samundar": "Vadda Pani, Neela, Leharan",
    "Nadi": "Vagda Pani, Lambi",
    "Suraj": "Peela, Garam, Roshni Dinda",
    "Chann": "Chitta, Raat Nu, Gol",
    "Taare": "Chhote Chamakde, Raat Nu",
    "Baddal": "Chitte, Asman ch, Meenh",
    "Baraf": "Chitti, Thandi, Pighaldi",

    # JAGAH
    "Golden Temple Amritsar": "Sona, Sarovar, Langar, Waheguru",
    "Taj Mahal": "Chitta, Agra, Pyar Da Nishan",
    "Eiffel Tower": "Paris, Uchi, Loha",
    "School": "Bache Padhde, Teacher, Kitaban",
    "Hospital": "Doctor, Dawaoi, Bimar Da Ilaj",
    "Bazaar": "Dukana, Log, Khareedna",

    # SPACE / TECH
    "Rocket": "Ucha, Aag, Space ch Janda",
    "Robot": "Loha, Bijli Naal Chalda, Kaam Karda",
    "Dharti": "Gol, Neeli Hari, Asi Ethe Rehnde",
    "Alien": "Hara, Vaddian Akhan, Dooje Grah To?"
}

def pehchano(cheez):
    if cheez in rudra_eyes:
        return f"Eh Hai - {cheez} - {rudra_eyes[cheez]}"
    else:
        return "Mainu Eh Nahi Pata - Photo Dikha De - Main Sikh Langa!"

# Test
for c in ["Sher", "Golden Temple Amritsar", "Rocket", "Seb", "Samundar"]:
    print(pehchano(c))

print("Rudra - Hun Duniya Pehchan Gaya!")
