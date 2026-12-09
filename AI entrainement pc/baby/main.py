from microbit import *
import radio
import random
import music

from baby.features import calculate_features
from baby.predictor import predict

#Can be used to filter the communication, only the ones with the same parameters will receive messages
#radio.config(group=23, channel=2, address=0x11111111)
#default : channel=7 (0-83), address = 0x75626974, group = 0 (0-255)

#Initialisation des variables du micro:bit
radio.on()
radio.config(channel=1, address=0x12345689, group=3)
connexion_established = False
connexion_key = None
used_nonce = set()
baby_actual_state = "Pas mis a jour"
ai_baby_state = "Pas mis a jour"
mesures = []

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
            if decryption:
                modified_char = str((int(char) - key_as_int[key_index]) % 10)
            else:  
                modified_char = str((int(char) + key_as_int[key_index]) % 10)
            text += modified_char
        else:
            text += char
    return text
    
def send_packet(key, type, content):
    nonce = str(random.randint(50001, 100000)) #utilisation d'un nombre en 50001 et 100000 pour pas utiliser les nonces du parent
    while nonce in used_nonce:
        nonce = str(random.randint(50001, 100000))
    used_nonce.add(nonce)
    content = str(nonce) + ":"+ content
    content_chiffre = vigenere(content, key, decryption=False)
    paquet = str(type) + "|" + str(len(content))+ "|" + str(content_chiffre)
    radio.send(paquet)

#Decrypt and unpack the packet received and return the fields value
def unpack_data(encrypted_packet, key):
    encrypted_packet = encrypted_packet.split("|")
    type = encrypted_packet[0]
    longueur = int(encrypted_packet[1])
    contenu = vigenere(encrypted_packet[2], key, decryption=True)

    return type, longueur, contenu

#Unpack the packet, check the validity and return the type, length and content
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
    
#Ask for a new connection with a micro:bit of the same group
def establish_connexion(key):
    try:
        global connexion_key
        global connexion_established
        challenge = str(random.randint(1, 10000))
        send_packet(key, 0x01, challenge)

        challenge_response = calculate_challenge_response(challenge)
        hashed_response = hashing(str(challenge_response))
        sleep(500)
        reponse = radio.receive()
        while reponse is None:
            reponse = radio.receive()
        type, length, message = receive_packet(reponse, key)
        
        if type == "1" and message == hashed_response:
            connexion_key = key + challenge_response
            connexion_established = True
    except:
        return
 # renvois l'état du bébé lorque le micro bit parent le demande  
def change_baby_state():
    global baby_actual_state
    son = microphone.sound_level()
    temp = temperature()
    x, y, z = accelerometer.get_values()
    acceleration = abs(x) + abs(y) + abs(z - 1000)
    score_son = min(100, son * 100 / 255)
    score_temp = max(0, 100 - abs(temp - 25) * 10)
    score_acceleration = min(100, acceleration * 100 / 1000)
    score = (
        score_son +
        score_temp +
        score_acceleration
    ) / 3
    if score <= 25:
        baby_actual_state = "Endormi"
    elif score <= 50:
        baby_actual_state = "Calme"
    elif score <= 75:
        baby_actual_state = "Agite"
    else:
        baby_actual_state = "Tres agite"

    if accelerometer.was_gesture("freefall"):
        baby_actual_state = "Tres agite"
        send_packet(connexion_key, 0x03, "FALL")
def collectes_mesures():
    sound = microphone.sound_level()
    x, y, z = accelerometer.get_values()

    mesures.append((sound, x, y, z))

    if len(mesures) == 10:
        features = calculate_features(mesures)

        etat, probabilites = predict(features)

        global ai_baby_state
        ai_baby_state = etat

        mesures.clear()

        return etat

    return None

def main():
    if connexion_established == False:
        while not connexion_established:
            sleep(20)
            establish_connexion("KEYWORD")
	#Animation lorsque les deux micro bits sont connectè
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
    
    def get_baby_state():
        return baby_actual_state
    #Si y a beaucoup de bruit envois un message au mico bit parent qui declanche l'alarme.
    def alarm():
        if microphone.current_event() == SoundEvent.LOUD:
            send_packet(connexion_key, 0X03, "LOUD")
    last_measure = running_time()
    last_state_update = running_time()

    #fontion permertant de jouer de la musique pour rassurer le bébé
    def rassurer_bebe():
        if (baby_actual_state == "Agite") or (baby_actual_state == "Tres agite"):
            music.play(music.PRELUDE, wait=False, loop=True)
            set_volume(30)
        else:
            music.stop()
            set_volume(100)

    quantite = 0
    while(True):
        display.show(Image.BUTTERFLY)
        if running_time() - last_measure >= 500:
            collectes_mesures()
            last_measure = running_time()
        if running_time() - last_state_update >= 5000:
            ancien_baby_state = baby_actual_state
            change_baby_state()

            #condition pour eviter de relance la musique tous les 5 secondes
            if ancien_baby_state != baby_actual_state:
                rassurer_bebe()

            last_state_update = running_time()
        type, lenght, message = receive_packet(radio.receive(), connexion_key)
        alarm()
        if message:
            if type == "2" and message == "get":
                send_packet(connexion_key, 0X02, baby_actual_state)
            elif type == "4" and message == "get_temp":
                temp = temperature()
                if temp > 23:
                    message_temp = "chaud"
                elif temp < 17:
                    message_temp = "froid"
                else:
                    message_temp = "normal"
                send_packet(connexion_key, 0X04, message_temp + " (" + str(temp) + "°C)")
                display.scroll(str(temp) + "°C")
            elif type == "5":
                quantite = message
            elif type == "6": 
                send_packet(connexion_key, 0x06, ai_baby_state)
                
        if button_b.was_pressed():
            display.scroll(get_baby_state())
        if button_a.was_pressed():
            display.scroll(str(quantite))

main()