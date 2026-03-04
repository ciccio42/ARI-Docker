from gtts import gTTS
import pygame
import os

def speak(text, lang='en'):
    # Generate MP3 from text
    tts = gTTS(text=text, lang=lang)
    tts.save("speech.mp3")

    # Play through speakers
    pygame.mixer.init()
    pygame.mixer.music.load("speech.mp3")
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    os.remove("speech.mp3")  # Cleanup

speak("Hello, I am ARI!")
speak("RICETTA DELLA PIZZA INGREDIENTI (per 2-3 pizze medie) Per l’impasto: 500 g di farina 00 (oppure farina per pizza) 325 ml di acqua tiepida 10 g di sale 3 g di lievito di birra secco (oppure 10 g di lievito fresco) 1 cucchiaio di olio extravergine d’oliva Per il condimento base: 300 g di passata di pomodoro 250 g di mozzarella 2 cucchiai di olio extravergine d’oliva Sale q.b. Basilico fresco (facoltativo) PROCEDIMENTO Sciogli il lievito nell’acqua tiepida. 2. In una ciotola metti la farina, aggiungi l’acqua con il lievito e inizia a mescolare. 3. Aggiungi il sale e l’olio, poi impasta per circa 10 minuti fino a ottenere un impasto liscio ed elastico. 4. Forma una palla, copri con un canovaccio e lascia lievitare per 2-3 ore, finché raddoppia di volume. 5. Dividi l’impasto in panetti e stendili su una superficie infarinata. 6. Condisci con la passata di pomodoro, un filo d’olio e un pizzico di sale. 7. Cuoci in forno preriscaldato al massimo (250°C) per 10-12 minuti. Aggiungi la mozzarella a metà cottura. 8. Sforna e aggiungi il basilico fresco. Buon appetito!", lang='it')  