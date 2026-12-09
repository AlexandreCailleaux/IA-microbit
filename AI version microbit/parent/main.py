
from microbit import *


from microbit import *
import radio
import random
import music

radio.on()
radio.config(channel=1, address=0x12345689, group=3)
connexion_established = False
key = "KEYWORD"
connexion_key = None
used_nonce = set()
baby_state = 0
total_lait = 0
set_volume(100)

def hashing(string):
	def to_32(value):
		value = value % (2 ** 32)
		if value >= 2**31:
			value = value - 2 ** 32
		value = int(value)
		return value

	if string:
		x = ord(string[0]) << 7
		m = 1000003
		for c in string:
			x = to_32((x*m) ^ ord(c))
		x ^= len(string)
		if x == -1:
			x = -2
		return str(x)
	return ""
    
def vigenere(message, key, decryption=False):
    text = ""
    key_length = len(key)
    key_as_int = [ord(k) for k in key]

    for i, char in enumerate(str(message)):
        key_index = i % key_length
        #Letters encryption/decryption
        if char.isalpha():
            if decryption:
                modified_char = chr((ord(char.upper()) - key_as_int[key_index] + 26) % 26 + ord('A'))
            else : 
                modified_char = chr((ord(char.upper()) + key_as_int[key_index] - 26) % 26 + ord('A'))
            #Put back in lower case if it was
            if char.islower():
                modified_char = modified_char.lower()
            text += modified_char
        #Digits encryption/decryption
        elif char.isdigit():
            key_index = i % key_length
            if decryption:
                modified_char = str((int(char) - key_as_int[key_index]) % 10)
            else:  
                modified_char = str((int(char) + key_as_int[key_index]) % 10)
            text += modified_char
        else:
            text += char
    return text
    
def send_packet(key, type, content):
    nonce = str(random.randint(1, 50000)) #utilisation d'un nombre en 1 et 50000 pour pas utiliser les nonces du bébé
    while nonce in used_nonce:
        nonce = str(random.randint(1, 50000))
    used_nonce.add(nonce)
    content = str(nonce) +":"+ content
    content_chiffre = vigenere(content, key, decryption=False)
    paquet = str(type) + "|" + str(len(content))+ "|" +content_chiffre
    radio.send(paquet)
  
#Unpack the packet, check the validity and return the type, length and content
def unpack_data(encrypted_packet, key):
    encrypted_packet = encrypted_packet.split("|")
    type = encrypted_packet[0]
    longueur = int(encrypted_packet[1])
    contenu = vigenere(encrypted_packet[2], key, decryption=True)
    return type, longueur, contenu

def receive_packet(packet_received, key):
    try:
        global used_nonce
        type, longueur, contenu = unpack_data(packet_received, key)
        contenu_list = contenu.split(":")
        if contenu_list[0] not in used_nonce:
            used_nonce.add(contenu_list[0])
            contenu = contenu_list[1]
        else:
            return None, None, None
        return type, longueur, contenu
    except:
        return None, None, None

#Calculate the challenge response
def calculate_challenge_response(challenge):
    #utilisation d'un nombre aléatoire pour le challenge
    random.seed(int(challenge))
    return str(random.randint(1, 10000))


#Respond to a connexion request by sending the hash value of the number received
def respond_to_connexion_request(key):
    try:
        global connexion_key
        global connexion_established
        paquet = radio.receive()
        type, length, challenge = receive_packet(paquet, key)

        challenge_response = calculate_challenge_response(challenge)
        hashed_response = hashing(challenge_response)
        send_packet(key, 0x01, hashed_response)

        connexion_key = key + challenge_response
        connexion_established = True
    except:
        return None
#essaie de se conecter au micro bits enfant.
def connexion_with_baby():
    while not connexion_established:
        sleep(20)
        respond_to_connexion_request(key)



#attend qu'un message radio arrive
def get_message():
    while True:
        message = radio.receive()
        if message:
            return message
 #demande et retourne l'état actuel du bébé   
def get_actual_baby_state():
    send_packet(connexion_key, 0x02, "get")
    message = get_message()
    type, longeur, contenu = receive_packet(message, connexion_key)
    if type == "2":
        return str(contenu)
    return "Erreur"
#fonctions, pour le menu principale
def in_menu():
    menu_list = ["Etat du bebe", "Lait ingurgite", "Temperature", "Alarme", "Etat du bebe IA"]
    actual_text = 0
    while True:
        display.scroll(menu_list[actual_text], wait=False)
        while True:
            if button_b.was_pressed():
                actual_text = (actual_text + 1) % len(menu_list)
                break
            if button_a.was_pressed():
                return actual_text
# fonction pour le menu secondaire, pour le lait, premt d'ajouter/retirer/voir le total de lait ingergité/quiter le menu.            
def menu_lait():
    global total_lait
    menu_list = ["Ajouter du lait", "Retirer du lait", "Re-initialiser le lait", "Total de lait", "Quitter"]
    actual_text = 0
    while True:
        display.scroll(menu_list[actual_text], wait=False)
        selected = False
        while not selected:
            get_alarm()
            if button_b.was_pressed():
                actual_text = (actual_text + 1) % len(menu_list)
                break
            if button_a.was_pressed():
                selected = True
        if not selected:
            continue
        if actual_text == 0:
            total_lait += 1
            display.scroll("Lait bien ajouter")
        elif actual_text == 1:
            if total_lait > 0:
                total_lait -= 1
                display.scroll("Lait bien retirer")
            else:
                display.scroll("Lait deja a 0")
        elif actual_text == 2:
            total_lait = 0
            display.scroll("Lait bien re-initialiser")
        elif actual_text == 3:
            display.scroll(total_lait)
        elif actual_text == 4:
            return
        send_packet(connexion_key, 0x05, str(total_lait))
#demande la température à la carte de l'enfant et renvois ca reponse
def get_temperature():
    send_packet(connexion_key, 0x04, "get_temp")
    type, longueur, message = receive_packet(get_message(), connexion_key)
    
    if type == "4":
        return str(message)
    return "Erreur"


#joue l'alarme si une alerte sonor proviens du micro bit de l'enfant.
def get_alarm():
    message = radio.receive()
    type, longeur, content = receive_packet(message, connexion_key)
    if type == "3" and ((content == "LOUD") or (content == "FALL")):
        music.play(music.RINGTONE)
# Recupere l'etat du bebe predit par l'ia
def get_ai_baby_state(): 
    send_packet(connexion_key, 0x06, "get")
    message = get_message()
    type, longueur, contenu = receive_packet(message, connexion_key)

    if type == "6":
        return str(contenu)
    return "Erreur"

display.show(Image.GIRAFFE)
sleep(2000)
while True:
    if connexion_established == False:
        connexion_with_baby()
		# animation
        display.show(Image("00000:"
                           "00000:"
                           "00000:"
                           "00000:"
                           "00900:"))
        sleep(500)
    
        display.show(Image("00000:"
                           "00000:"
                           "09990:"
                           "90009:"
                           "00900:"))
        sleep(800)
    
        display.show(Image("09990:"
                           "90009:"
                           "09990:"
                           "90009:"
                           "00900:"))
        sleep(800)
    result = in_menu()
    if result == 0:
        display.scroll(get_actual_baby_state())
    elif result == 1:
        menu_lait()
    elif result == 2:
        display.scroll(get_temperature())
    elif result == 3: 
        while True:
            get_alarm()
            sleep(200)
            display.scroll("Detection en cours")
            if button_b.was_pressed():
                break
    elif result == 4: 
        display.scroll(get_ai_baby_state())
        