# ARI: cosa gira, dove sono i sorgenti, a cosa serve la Jetson

Stato rilevato il 2026-11-05 su `ari-39c` (ARI v2, serial 39, distribuzione PAL `gallium`, ROS 1 Noetic). I dati su nodi attivi e carico vengono da un controllo fatto 6-9 minuti dopo un riavvio, senza interventi su nodi o servizi.

## In sintesi

- I nodi AI della demo PAL girano tutti sul PC di controllo `ari-39c`, non sulla Jetson: dopo il riavvio risultano attivi lì. Il PC non ha CUDA: ha solo una GPU Intel.
- Non esiste un pacchetto `demo_base`. La demo PAL di default è `welcome_demo`, avviata dalle liste di `pal_startup_base`.
- La Jetson è una AGX Orin e all'accensione non lancia nodi AI: parte solo il sistema NVIDIA più un container PAL di diagnostica, che resta bloccato senza mai collegarsi a ROS. Di fatto è inattiva: GPU 0%, CPU 99,5% idle, 0 nodi ROS.
- Il PC è invece vicino al limite: CPU occupata al 75% circa, load average 26 su 16 thread, 3,6 GB di RAM disponibili.
- Nella configurazione PAL, l'unica app che richiede la Jetson è `person_pose_detector`, che non è in nessuna lista di avvio e non è installata né sul PC né sulla Jetson.

Questo documento non considera `~/Github/MultiEngagement-ARI`, che non è una repo PAL.

## Macchine del robot

| Host | IP | Ruolo | Stato |
|---|---|---|---|
| `ari-39c` | `10.68.0.1` | PC di controllo: i7-10700, 16 thread, 15 GB RAM, GPU Intel | circa 117 nodi ROS 1 |
| `ari-39r` | `10.68.0.223` | Raspberry: `raspicam_node`, `ari_eyes_ros_driver` | 2 nodi ROS 1 |
| `ari-39j` | `10.68.0.222` | Jetson AGX Orin: 8 core, 29 GB RAM, GPU integrata | 0 nodi ROS 1, GPU allo 0%, 0,9 GB di RAM usati |
| `ari-39j2` | `10.68.0.221` | seconda voce in `/etc/hosts` | non risponde (ping e ARP falliti) |

## Avvio PAL

Le liste sono in `/opt/pal/gallium/share/pal_startup_base/config/`:

- `control/*.yaml`: gruppi di app del PC di controllo.
- `apps/*.yaml`: comando e dipendenze di ogni app.
- `multimedia/core.yaml`: solo utility. Il robot dichiara `number_of_computers: 1`.

Le app si avviano e si fermano con i servizi `/pal_startup_control/start` e `/pal_startup_control/stop`.

| Lista | Contenuto principale |
|---|---|
| `core` | bringup, deployer, diagnostica, web commander |
| `ari` | dispositivi, audio, `respeaker_ros`, occhi, gaze, attenzione, Chrome |
| `ari_specific` | camera frontale, `hri_fullbody_no_depth` |
| `social_perception` | `hri_face_detect`, `hri_face_identification`, `hri_person_manager`, `hri_visualization` |
| `speech_processing` | `asr`, `chatbot`, `soft_wakeup_word_monitor` |
| `reasoning` | `knowledge_base`, `kb_rest`, `people_facts` |
| `welcome` | `welcome_demo`, `interactive_guessing_game` |
| `navigation`, `navigation_laser`, `docking` | navigazione, localizzazione, ricarica |

Questo elenco dice cosa è configurato. Dopo il riavvio i nodi delle liste `social_perception`, `speech_processing` e `welcome` risultano attivi, insieme a `knowledge_core` e `people_facts`. Non ho verificato le altre app una per una.

Gli override in `~/.pal/pal_startup/` non aggiungono nulla di AI: contengono solo una voce `nav_app` e una lista vuota.

## Nodi AI della demo PAL

"Stato" è la situazione dopo il riavvio. Il comando `rosnode kill` nel `README.md` del repo ferma molti di questi nodi: è il motivo per cui possono mancare in una sessione di lavoro.

| Funzione | App | Tecnologia | Modello | Stato |
|---|---|---|---|---|
| Rilevamento volti | `hri_face_detect` | YuNet, MediaPipe FaceMesh | FaceMesh 1,2-2,4 MB | attivo |
| Identificazione volti | `hri_face_identification` | dlib ResNet | 22 MB | attivo |
| Corpo e scheletro | `hri_fullbody_no_depth` | MediaPipe Holistic | posa 6,2 MB | attivo |
| Fusione persone | `hri_person_manager` | non verificata | n/d | attivo |
| Riconoscimento vocale | `asr` | Vosk | `small` 16 MB | attivo |
| Chatbot | `chatbot` | RASA 3.5, DIET, TED, TensorFlow | `en_GB` 44 MB | `pal_chatbot`, `rasa_server` e `rasa_actions_server` attivi |
| Sintesi vocale | `pal_tts` | Acapela (`pal-acapela-bin` 10.0.1) | voce britannica installata | `tts_server` attivo |

Girano in CPU perché i modelli pesano pochi MB e la CPU è desktop.

### Carico di `ari-39c` con tutti i nodi attivi

Due serie di campioni di `top` a 10 secondi, nell'arco di circa 2 minuti, con 3 volti tracciati. I valori per processo vengono da un singolo campione. Il valore 100% corrisponde a un thread intero.

| Voce | Valore |
|---|---|
| CPU | 75% circa occupata (56% utente, 19% sistema), 24% idle |
| Load average | 25-26 su 16 thread |
| RAM | 3,6 GB disponibili su 15 GB, swap assente |

| Processo | CPU | RAM |
|---|---|---|
| `hri_visualization` | 132% | 144 MB |
| `hri_face_detect` | 119% | 266 MB |
| `hri_fullbody` | 112% | 495 MB |
| `vosk_recognizer` | 96% | 194 MB |
| nodelet RealSense | 73% | 149 MB |
| `republish` della camera | 66% | 109 MB |
| `expressive_eyes` | 54% | 225 MB |
| `deployer` (controllo robot) | 42% | 486 MB |

Il processo più pesante è `hri_visualization`, che disegna un overlay e non fa inferenza. Il load sopra il numero di thread indica processi in coda, e il kernel è `PREEMPT_RT`: aggiungere altri nodi AI su questo PC è rischioso. La misura è stata presa pochi minuti dopo l'avvio e non copre una conversazione in corso.

Di Vosk risulta installato solo il modello `en_US` small.

## Dove sono i sorgenti

Non c'è un sorgente completo sul robot: i pacchetti sono installati come `.deb` dal repository PAL, `packages.pal-robotics.com`, senza voci `deb-src`.

| Componente | Percorso | Accesso | Licenza dichiarata |
|---|---|---|---|
| `welcome_demo` | `/opt/pal/gallium/lib/python3/dist-packages/welcome_demo/application_controller.py` | Python leggibile, 341 righe | Proprietary |
| `interactive_guessing_game` | `/opt/pal/gallium/share/interactive_guessing_game` | non analizzato | non verificata |
| `demo_utils` (PAL) | `/opt/pal/gallium/lib/libdemo_utils.so` | solo libreria compilata | TODO |
| `hri_fullbody` | `/opt/pal/gallium/lib/python3/dist-packages/hri_fullbody/fullbody_detector.py` | Python leggibile | BSD |
| `hri_face_detect` | `/opt/pal/gallium/lib/hri_face_detect/detect` | Python leggibile, YuNet in un `.so` | BSD |
| `hri_face_identification` | `/opt/pal/gallium/lib/hri_face_identification/` | solo binari | BSD |
| `hri_person_manager` | `/opt/pal/gallium/lib/hri_person_manager/` | non analizzato | BSD |
| `vosk_asr` | `/opt/pal/gallium/lib/vosk_asr/vosk_recognizer.py` | leggibile | LuxAI S.A. |
| `pal_chatbot_wrapper` | `/opt/pal/gallium/lib/python3/dist-packages/pal_chatbot_wrapper/` | leggibile | Proprietary |

`demo_utils` di PAL è un pacchetto diverso dalla cartella `demo_utils/` di questo repo.

Modelli:

- MediaPipe: `/usr/lib/python3/dist-packages/mediapipe/modules/`
- dlib: `/opt/pal/gallium/share/hri_face_identification/share/dlib_face_recognition_resnet_model_v1.dat`
- Vosk: `/opt/pal/gallium/share/vosk_language_models/en_US/small/`
- RASA: modello `~/.pal/chatbot_cfg/rasa-chatbots/en_GB/models/en_GB.tar.gz`, addestrato da PAL nel 2023, pre-addestrato e caricato all'avvio. Dati dei bot (`basic_commands`, `chitchat`, `diagnostics`) e azioni in `~/.pal/chatbots-enabled/`. Solo `en_GB` ha un modello: `it_IT` ha la configurazione ma nessuna cartella `models/`. `rasa_server` occupa circa 1,2 GB di RAM

Sorgenti pubblici confermati su GitHub:

- <https://github.com/ros4hri/hri_fullbody>
- <https://github.com/ros4hri/hri_face_identification>

Per `hri_face_detect` e `hri_person_manager` la verifica è andata in timeout. Le versioni installate (`hri_face_detect` 1.5.3, `hri_fullbody` 0.1.8) possono differire dai branch pubblici.

### Modificare un nodo

Non modificare `/opt/pal`: la presenza di `/media/root-ro` fa pensare a un filesystem di base in sola lettura, quindi le modifiche potrebbero sparire al riavvio. Per i pacchetti con sorgente pubblico, clona in un workspace catkin che abbia la precedenza su quello installato. Per quelli proprietari controlla prima i termini di licenza.

## Software di questo repo

Sul robot il compose di `dockers/` avvia due servizi con `network_mode: host` e `ROS_DOMAIN_ID=1`:

| Servizio | Ruolo | Dove gira |
|---|---|---|
| `ros2-humble-respeaker` | ReSpeaker e TTS Piper ONNX (`ari_tts_action_server`) | `ari-39c`, non attivo dopo il riavvio |
| `ros_bridge` | bridge ROS 1 / ROS 2 | `ari-39c`, non attivo dopo il riavvio |

Questi container non partono da soli: dopo il riavvio `docker ps -a` è vuoto, il compose non ha una policy `restart` e va rilanciato a mano. All'avvio gira quindi lo stack audio PAL, compreso `/audio/respeaker_node`.

`dockers/README.md` parla di una Jetson Xavier NX, ma i percorsi del compose puntano a `/home/pal` e il container gira su `ari-39c`.

## La Jetson

Accesso da `ari-39c`: `ssh pal@10.68.0.222`.

| Voce | Valore |
|---|---|
| Sistema | JetPack 5.1.1, Ubuntu 20.04.6, L4T R35.3.1, kernel `5.10.104-tegra` |
| Scheda portante | probabilmente Auvidea, non verificato sull'hardware: device tree compilato in `/home/auvidea/...` e due Ethernet Realtek via PCIe, anche se la scheda si dichiara `p3737` |
| Disco | eMMC da 57 GB con 37 GB liberi. In più un NVMe Transcend da 128 GB senza partizioni e non montato |
| Power mode | `MODE_30W` (l'ID 0 è `MAXN`) |
| CUDA e Docker | CUDA 11.4 sull'host; runtime `nvidia` disponibile in Docker, ma non è quello di default |
| ROS sull'host | assente, niente `/opt/ros`. ROS Noetic è solo dentro il container di diagnostica |
| Pacchetti PAL | solo certificato e chiave del repository, confermato sull'intero disco |
| Immagini Docker | solo quella di diagnostica |
| Modelli | su tutto il disco solo gli esempi NVIDIA in `/usr/src/tensorrt` e `/usr/src/jetson_multimedia_api`, nessun modello applicativo. `~` occupa 134 MB |
| Periferiche | nessun `/dev/video*` e nessun dispositivo USB collegato |

### Cosa parte all'accensione

- Servizi di sistema Ubuntu e `gdm`.
- Servizi NVIDIA: `nvargus-daemon`, `nvfancontrol`, `nvpmodel`, `nvpower` e simili.
- `jtop.service`: monitoraggio di GPU e carico.
- Servizi PAL abilitati: `jetson_diagnostics_docker`, `system_date_control`, `system_pal_packages_updater`.
- Container `jetson-diagnostics`, immagine `jetson_diagnostics:jetson_stats` di PAL (1,21 GB). Lancia `ros_jetson_stats` con `ROS_MASTER_URI=http://control:11311`.

Le altre voci di avvio controllate (crontab di `pal`, `/etc/rc.local`, autostart) sono vuote.

### Il container di diagnostica è bloccato

Il container è l'unico software PAL attivo, ma non fa diagnostica: `roslaunch --wait` aspetta un master che non riesce a trovare.

- `ROS_MASTER_URI` punta a `http://control:11311`, ma `control` non è in `/etc/hosts` della Jetson e `getent hosts control` fallisce, sia sull'host sia nel container.
- La Jetson prova a risolvere il nome verso `8.8.8.8`, senza risposta.
- `10.68.0.1:11311` è invece raggiungibile, ma il container non ha nessuna connessione aperta verso il master.
- `/etc/network/interfaces.d/interfaces` imposta `dns-nameserver 10.68.0.1`, ma quel DNS sembra non venire applicato. Sul PC gira `named`: usarlo come DNS potrebbe risolvere `control`, ma non ho verificato che risponda.
- Sul master non c'è nessun nodo della Jetson: `rosnode machine` elenca solo `ari-39c` e `ari-39r`.

Il container esegue `roslaunch` e la shell che lo lancia, con CPU sotto l'1%. Non è stato provato il rimedio, cioè aggiungere `control` a `/etc/hosts` della Jetson: la conferma definitiva sarebbe vedere comparire il nodo.

Due stranezze che non sono guasti:

- `jetson_diagnostics_docker.service` risulta `inactive (dead)` perché è uno script che lancia il container con `--rm` e termina. Il container viene quindi ricreato a ogni avvio.
- `docker ps` mostra `Up 3 years` e il journal riporta 2023-03-27 perché all'avvio l'orologio della Jetson è indietro e viene corretto dopo. Il processo è partito con il boot attuale. Il `docker pull` dello script fallisce per mancanza di DNS, quindi usa l'immagine locale.

### Conseguenze per chi aggiunge nodi AI

- La Orin è libera, ma va usata esplicitamente: ogni nodo deve essere installato e avviato da zero.
- Un container con GPU deve usare `--runtime=nvidia`, che non è il default.
- Le immagini devono arrivare via rete, perché sulla Jetson non è collegata nessuna camera.
- Serve una configurazione ROS adatta, dato che l'host non ha ROS e `control` non si risolve: usa l'IP `10.68.0.1` o aggiungi il nome a `/etc/hosts`.
- Per le massime prestazioni va valutato il power mode: ora è a 30 W.
- Per modelli e immagini Docker conviene usare l'NVMe, che va prima partizionato e montato.

### Cosa potrebbe richiedere la Jetson

| Elemento | Perché | Certezza |
|---|---|---|
| `person_pose_detector` | dichiara `Hardware: Jetson`. Lancia `pal_person_pose_detector`, che non è installato né su `ari-39c` né sulla Jetson | dichiarato da PAL, ma oggi non può partire e non è in nessuna lista |
| Nodi di `src/demo_launch/launch/ai_nodes.launch.py` | face detection, ASD, gaze, soft biometrics, object detector, due nodi mano, ASR. I pacchetti sono in `PepperDemo/ros2_ws/src/ai_nodes/`, non in questo repo | previsto: la Jetson deve eseguire `demo_launch.launch.py` di PepperDemo in un container |
| `demo_utils/image_utils` e `demo_utils/tensorrt` | usano torch e onnxruntime; `image_utils` ha `device="cuda"` di default e usa CUDA solo se disponibile | possibile: `demo_utils` viene montato nel container, ma nessun import in `src/`. Le sottocartelle `hand_detector`, `object_detector` e `soft_biometrics` fanno pensare ai nodi di `ai_nodes.launch.py` |

Niente nelle liste di avvio PAL del PC di controllo dipende dalla Jetson, e nessun altro file di `apps/` la dichiara.

### Container della demo sulla Jetson

Sulla Jetson va eseguito `PepperDemo/ros2_ws/src/demo_launch/launch/demo_launch.launch.py`. Il Dockerfile originale, `Dockerfile-jetson`, parte da una base r36 (JetPack 6) e non è supportato su r35. Per restare su JetPack 5.1.1 c'è una variante nella stessa cartella: `Dockerfile-jetson-r35`, con `requirements-r35.txt` ed `entrypoint-r35.bash`.

| Componente | `Dockerfile-jetson` | `Dockerfile-jetson-r35` |
|---|---|---|
| Base | r36.4, Ubuntu 22.04 | `dustynv/ros:humble-pytorch-l4t-r35.3.1`, Ubuntu 20.04 |
| Python | 3.10 | 3.8 |
| CUDA | 12.6 | 11.4 |
| PyTorch | 2.7 | 2.0.0 |
| onnxruntime | r36 | 1.16.1 con CUDA e TensorRT |
| transformers | 4.53.2 | 4.46.3 |
| mediapipe | ultima versione | 0.10.9 |

L'immagine non è ancora stata costruita né provata. Va costruita su una macchina arm64 con internet e caricata sulla Jetson con `docker save` e `docker load`, perché la Jetson non esce su internet. La cartella dati di Docker conviene spostarla sull'NVMe.

### Aggiornare JetPack

Il rischio maggiore è che la Jetson non torni in rete. ARI dovrebbe partire comunque, perché nessuna app di avvio del PC dipende dalla Jetson, ma non è stato provato e `robot_config.yaml` dichiara `has_jetson: True`. I problemi qui sotto sono previsioni: nessun aggiornamento è stato tentato.

| Problema | Situazione attuale | Effetto possibile all'accensione |
|---|---|---|
| Scheda portante non standard | device tree Auvidea, non quello NVIDIA | con il BSP standard Ethernet, PCIe, USB o ventola possono non funzionare, e il boot può bloccarsi |
| Rete | l'IP su `br0` viene dal pacchetto PAL `jetson-network-interface-config`, il boot usa `net.ifnames=0` | dopo un reflash manca l'IP fisso, quindi niente SSH dal PC |
| Nessun rollback | rootfs A/B disattivato | un aggiornamento fallito si recupera solo con un reflash |
| Accesso fisico | oggi si entra solo via Ethernet dal PC | servono modalità recovery e console seriale, la cui accessibilità nel robot non è verificata |
| Ventola e temperatura | `nvfancontrol` attivo, power mode `MODE_30W` | una ventola ferma causa throttling o spegnimento. `MAXN` assorbe di più e il limite dell'alimentazione non è noto |
| Orologio | al boot la data è 2023-03-27 e viene corretta dopo, forse da `system_date_control` (script non letto) | senza quel servizio TLS, `apt` e Docker possono fallire |
| Pacchetti PAL | repository PAL solo per `focal`, più `system_pal_packages_updater` (script non letto) | su Ubuntu 22.04 restano senza aggiornamenti e possono non installarsi |
| Docker e diagnostica | `tx2-docker` ha i device GPU scritti a mano, toolkit e `jtop` sono legati alla versione attuale | il container fallisce, senza danni perché oggi non fa nulla. `jtop` può dare errori di versione |

Il rischio dipende dal salto di versione:

- **JetPack 5.1.x (r35):** l'aggiornamento via `apt` è possibile, ma può sostituire il device tree Auvidea con quello NVIDIA e aggiornare il bootloader.
- **JetPack 6 o successivi:** in pratica è un reflash completo, con cambio di Ubuntu e kernel. Si perdono le configurazioni PAL di rete, data, pacchetti e diagnostica.

Prima di aggiornare:

1. Chiedere a PAL e Auvidea se esiste un BSP per la versione voluta. Senza BSP l'aggiornamento è sconsigliato.
2. Valutare se serve davvero: per un CUDA o un torch più recenti si possono provare i container o lo stack CUDA aggiornabile di NVIDIA, verificando che coprano JetPack 5.1.1.
3. Fare un backup completo: immagine del disco, device tree, `/etc/network/interfaces.d/`, script PAL in `/usr/bin` ed elenco dei pacchetti.
4. Provare console seriale e modalità recovery.
5. Accendere ARI a Jetson spenta, per capire cosa comporta `has_jetson: True`.

## Punti aperti

1. Disponibilità pubblica di `hri_face_detect` e `hri_person_manager`: anche il nuovo controllo da `ari-39c` non ha avuto risposta da GitHub.
2. Chi pubblica `/img/compressed` su ARI: il bridge espone `/head_front_camera/color/image_raw/compressed`, con nome e tipo diversi.
