#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from std_msgs.msg import String
import json

class GuiTester(object):
    def __init__(self):
        rospy.loginfo("GuiTester::Avvio nodo infinito")
        self.gui_pub = rospy.Publisher('/ari/display/gui_command', String, queue_size=10)
        
        # Variabile per tenere traccia dello stato del ciclo
        self.step = 0

    def send_command(self, action, params):
        """Prepara il JSON e lo pubblica sul topic"""
        payload = {
            "action": action,
            "params": params
        }
        self.gui_pub.publish(json.dumps(payload))
        rospy.loginfo(f"Inviato comando: {action}")

    def timer_callback(self, event):
        """
        Questa funzione viene chiamata automaticamente dal Timer.
        Gestisce una macchina a stati molto semplice per ciclare i comandi.
        """
        if self.step == 0:
            self.send_command("addUserMessage", {"text": "Ciao, stai funzionando in loop?"})
            
        elif self.step == 1:
            self.send_command("updateState", {"icon": "thinking", "text": "Sto verificando..."})
            
        elif self.step == 2:
            # Sfruttiamo la tua funzione addPepperMessage per far rispondere il robot
            self.send_command("addPepperMessage", {"text": "Sì, il loop infinito tramite Timer e spin è attivo!"})
            
        elif self.step == 3:
            self.send_command("updateState", {"icon": "idle", "text": "In ascolto..."})
            
        # Incrementa il passo e riazzera arrivato a 4 (creando il loop)
        self.step = (self.step + 1) % 4

if __name__ == '__main__':
    try:
        # Inizializza il nodo ROS
        rospy.init_node('ari_gui_tester_infinito')
        
        # Crea l'istanza della nostra classe
        tester = GuiTester()
        
        # Aspetta 1 secondo per permettere al rosbridge di agganciare il publisher
        rospy.sleep(1.0)
        
        # --- LA MAGIA DEL TIMER ---
        # Crea un timer che scatta ogni 3 secondi e chiama tester.timer_callback
        rospy.Timer(rospy.Duration(3.0), tester.timer_callback)
        
        rospy.loginfo("Nodo avviato. rospy.spin() manterrà lo script in esecuzione...")
        
        # --- SPIN ---
        # Blocca il thread principale qui, ma lascia che i callback (come il Timer) 
        # vengano eseguiti in background all'infinito finché non premi CTRL+C.
        rospy.spin()
        
    except rospy.ROSInterruptException:
        rospy.loginfo("Chiusura del nodo in corso.")