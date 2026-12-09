# Backup e ripristino della Jetson di ARI

Procedura per la Jetson AGX Orin interna di ARI (`ari-39j`, `10.68.0.222`), con JetPack 5.1.1 e L4T R35.3.1. Il contesto è in [ARI_AI_STACK.md](ARI_AI_STACK.md).

Il backup viene eseguito sulla Jetson accesa e salvato sul PC di controllo `ari-39c`. Non serve accesso fisico. Il ripristino completo invece richiede accesso fisico e un PC esterno.

**Stato della procedura:** il formato dell'archivio è stato provato su una cartella di prova, ma né il backup completo né il ripristino sono mai stati eseguiti su questo robot. Considera il backup affidabile solo dopo il controllo della sezione 7.

## 1. Cosa viene salvato

| Parte | Come | Salvata |
|---|---|---|
| Sistema operativo, configurazioni PAL, immagine Docker di diagnostica | archivio `tar` di `/` | sì |
| Partizioni eMMC non montate (kernel, device tree, recovery, ESP) | `dd` | sì |
| Tabella delle partizioni | `sgdisk` | sì |
| Elenco pacchetti e informazioni di sistema | file di testo | sì |
| **Bootloader nella QSPI** | non leggibile da Linux: non esiste `/dev/mtd*` | **no** |
| NVMe da 128 GB | vuoto e non montato | no |

Il bootloader è la parte critica: viene scritto da un reflash, e se la scheda portante è Auvidea può contenere configurazioni specifiche. Per questo **il backup da solo non basta a ripristinare la Jetson da zero: serve anche il BSP corretto** (sezione 3).

## 2. Prima di iniziare

- Tieni ARI fermo e in carica: durante il backup la Jetson non deve spegnersi.
- Il backup aggiunge carico di rete e disco al PC, già occupato al 75% circa. Evita di farlo durante una demo.
- Salva solo in `/home`. Sul PC la radice `/` è un overlay da 8 GB che si perde al riavvio.
- Servono almeno 25 GB liberi in `/home`. Il sistema occupa 17 GB prima della compressione. Il controllo è al passo 4.1.

**Il backup contiene dati sensibili:** `/etc/shadow`, chiavi SSH e lo script PAL con le credenziali del registry Docker. Non metterlo in questo repository e non condividerlo.

## 3. Da recuperare prima di aggiornare o reflashare

Questi elementi non si possono ricavare dal backup. Procurali prima di toccare la Jetson:

1. Il BSP per L4T R35.3.1 adatto a questa scheda portante, da chiedere ad Auvidea o PAL. Il device tree in uso è stato compilato in `/home/auvidea/.../Jetpack_5_1_1/Linux_for_Tegra`.
2. Il nome della configurazione di flash della scheda, indicato sotto come `<board-config>`.
3. Il manuale della scheda portante: posizione del pulsante recovery e della porta USB di flash.
4. Un PC x86 con Ubuntu 20.04 e un cavo USB adatto. Non usare il PC del robot.

## 4. Eseguire il backup

Tutti i comandi di questa sezione vanno lanciati sulla Jetson, nella stessa sessione. Se la sessione cade, il comando in corso si interrompe: ripeti il passo dall'inizio.

### 4.1 Preparazione

Dal PC, entra sulla Jetson e diventa root. Ti verrà chiesta la password:

```bash
ssh pal@10.68.0.222
sudo -i
```

Controlla che la data sia corretta. All'avvio la Jetson parte da una data del 2023 e la corregge dopo:

```bash
date
```

Imposta le variabili e apri una sola connessione verso il PC, che chiede la password una volta sola:

```bash
set -o pipefail
DEST=/home/pal/backups/ari-39j/$(date +%Y%m%d)
PC=pal@10.68.0.1
SOCK=/run/jetson-backup.sock
ssh -fNM -S "$SOCK" "$PC"
pc() { ssh -S "$SOCK" "$PC" "$@"; }

pc "mkdir -p $DEST && chmod 700 /home/pal/backups && df -BG /home"
```

Controlla che in `/home` ci siano almeno 25 GB disponibili.

### 4.2 Informazioni di sistema

```bash
{
  date
  uname -a
  cat /etc/nv_tegra_release
  nvpmodel -q 2>/dev/null
  cat /proc/cmdline
  lsblk -b -o NAME,SIZE,TYPE,PARTLABEL,MOUNTPOINT
  lspci
  lsusb
  ip -br addr
  ip route
} | pc "cat > $DEST/info.txt"

dpkg -l | pc "cat > $DEST/dpkg-list.txt"
apt-mark showmanual | pc "cat > $DEST/apt-manual.txt"

sgdisk --backup=/tmp/gpt.bin /dev/mmcblk0
pc "cat > $DEST/gpt.bin" < /tmp/gpt.bin
```

### 4.3 Partizioni non montate

Salva tutte le partizioni tranne `APP`, che è il sistema in uso e viene salvata al passo successivo:

```bash
for p in $(ls /dev/disk/by-partlabel | grep -vx APP); do
  echo "== $p"
  dd if="/dev/disk/by-partlabel/$p" bs=1M status=none | pigz -6 \
    | pc "cat > $DEST/part-$p.img.gz" || echo "ERRORE su $p"
done
```

Non deve comparire nessun `ERRORE`.

### 4.4 Sistema operativo

Docker va fermato perché i suoi file siano coerenti. Il container di diagnostica viene eliminato, ma torna da solo al prossimo avvio. Non ha effetti sul robot, perché oggi non è collegato a ROS.

```bash
systemctl stop docker.socket docker containerd

tar --create --file=- --directory=/ \
    --one-file-system --numeric-owner --sparse \
    --acls --xattrs --xattrs-include='*' \
    --exclude='./tmp/*' --exclude='./var/tmp/*' \
    . | pigz -6 | pc "cat > $DEST/rootfs.tar.gz"
echo "esito: ${PIPESTATUS[*]}"

systemctl start docker
```

Leggi la riga `esito`:

| Esito | Significato |
|---|---|
| `0 0 0` | tutto a posto |
| `1 0 0` | accettabile: `tar` segnala file cambiati durante la lettura, come i log |
| qualsiasi altro valore | backup non valido: ripeti il passo |

Messaggi come `socket ignored` sono normali.

### 4.5 Chiusura

```bash
rm -f /tmp/gpt.bin
ssh -S "$SOCK" -O exit "$PC"
exit
exit
```

## 5. Verificare il backup

Da qui in poi i comandi vanno lanciati sul PC `ari-39c`. Imposta la cartella con la data del backup:

```bash
DEST=/home/pal/backups/ari-39j/AAAAMMGG
cd "$DEST"
ls -lh
```

Controlla l'integrità degli archivi. Non deve comparire nessun errore:

```bash
for f in *.gz; do pigz -t "$f" && echo "ok $f" || echo "ERRORE $f"; done
```

Controlla che i file più importanti siano nell'archivio:

```bash
tar -tzf rootfs.tar.gz > rootfs-list.txt
wc -l rootfs-list.txt
grep -cE '^\./boot/dtb/|^\./etc/network/interfaces\.d/interfaces$|^\./usr/bin/jetson_diagnostics_docker\.sh$|^\./usr/bin/tx2-docker$' rootfs-list.txt
```

Il primo numero dovrebbe avvicinarsi ai file del sistema, circa 224.000. Il secondo deve essere almeno 4.

Crea i checksum, che servono per verificare le copie:

```bash
sha256sum *.gz gpt.bin info.txt dpkg-list.txt apt-manual.txt > SHA256SUMS
```

## 6. Copiare il backup fuori dal robot

Una copia che resta solo sul PC del robot non protegge da un guasto del robot. Da un computer esterno collegato alla stessa rete:

```bash
rsync -a --partial --progress pal@<ip-di-ari>:/home/pal/backups/ari-39j/AAAAMMGG/ ./ari-39j-AAAAMMGG/
cd ari-39j-AAAAMMGG && sha256sum -c SHA256SUMS
```

Tutte le righe devono terminare con `OK`.

## 7. Provare che il backup sia utilizzabile

Estrai un file di configurazione sul PC, senza toccare la Jetson:

```bash
mkdir -p /tmp/prova-restore
tar -xzf "$DEST/rootfs.tar.gz" -C /tmp/prova-restore ./etc/network/interfaces.d/interfaces
cat /tmp/prova-restore/etc/network/interfaces.d/interfaces
rm -rf /tmp/prova-restore
```

Deve comparire l'indirizzo `10.68.0.222`. Questo dimostra che l'archivio si legge, non che un reflash riesca: l'unica prova completa è un ripristino reale.

## 8. Ripristino

Scegli il caso in base allo stato della Jetson:

| Stato della Jetson | Caso |
|---|---|
| Si avvia e risponde via SSH, sono danneggiati alcuni file | A |
| Non si avvia, non è raggiungibile o va riportata tutta allo stato salvato | B |

### Caso A: recuperare alcuni file

Non estrarre mai l'archivio intero su `/` con la Jetson accesa: sovrascriveresti il sistema in uso.

Sulla Jetson, come root, estrai in una cartella temporanea. Sostituisci `AAAAMMGG` e il percorso del file, che inizia sempre con `./`:

```bash
DEST=/home/pal/backups/ari-39j/AAAAMMGG
mkdir -p /root/restore
ssh pal@10.68.0.1 "cat $DEST/rootfs.tar.gz" \
  | tar -xzpf - --numeric-owner --acls --xattrs --xattrs-include='*' \
        -C /root/restore ./etc/network/interfaces.d/interfaces
```

Confronta il file con quello attuale e copialo solo se è quello giusto:

```bash
diff /root/restore/etc/network/interfaces.d/interfaces /etc/network/interfaces.d/interfaces
cp -a /root/restore/etc/network/interfaces.d/interfaces /etc/network/interfaces.d/interfaces
```

Per il device tree, salva prima quello attuale e controlla che il nome coincida con `FDT` in `/boot/extlinux/extlinux.conf`.

### Caso B: reflash completo

**Attenzione:** cancella tutta l'eMMC e riscrive il bootloader. Se il BSP è sbagliato la Jetson può non avviarsi. Procedi solo con gli elementi della sezione 3 a disposizione. Questi passi non sono stati provati su questa scheda: se la documentazione Auvidea dice altro, segui quella.

Tutti i comandi vanno lanciati sul PC esterno.

1. Estrai il BSP e controlla le dipendenze:

   ```bash
   tar xpf <bsp>.tbz2
   cd Linux_for_Tegra
   sudo ./tools/l4t_flash_prerequisites.sh
   ```

2. Svuota la cartella `rootfs` ed estrai il backup. Va fatto come root per conservare proprietari e permessi. Non lanciare `apply_binaries.sh`, perché il backup contiene già i componenti NVIDIA:

   ```bash
   sudo rm -rf rootfs
   sudo mkdir rootfs
   sudo tar -xzpf /percorso/rootfs.tar.gz -C rootfs \
        --numeric-owner --acls --xattrs --xattrs-include='*'
   ```

3. Controlla che il device tree del BSP sia quello della scheda. `flash.sh` copia kernel e device tree del BSP dentro il sistema, **sovrascrivendo quelli del backup**. Se il BSP è NVIDIA standard, il device tree Auvidea viene perso:

   ```bash
   ls -l kernel/dtb/ | grep p3701-0004
   ```

4. Spegni ARI. Collega il cavo USB tra PC esterno e porta di flash della Jetson.

5. Metti la Jetson in modalità recovery seguendo il manuale della scheda. Sul PC esterno deve comparire un dispositivo NVIDIA:

   ```bash
   lsusb | grep -i 0955
   ```

6. Avvia il flash. `mmcblk0p1` indica l'eMMC come disco di sistema:

   ```bash
   sudo ./flash.sh <board-config> mmcblk0p1
   ```

7. A flash finito, scollega il cavo USB e riavvia ARI.

I file `part-*.img.gz` non vanno riscritti: quelle partizioni vengono ricreate dal flash. Servono come riferimento, per esempio per estrarre il device tree originale.

### Controlli dopo il ripristino

Dal PC `ari-39c`:

```bash
ping -c3 10.68.0.222
ssh pal@10.68.0.222
```

Se SSH segnala che la chiave dell'host è cambiata, verifica di aver ripristinato il backup giusto. Solo allora rimuovi la vecchia voce con `ssh-keygen -R 10.68.0.222`.

Sulla Jetson:

```bash
cat /etc/nv_tegra_release          # deve indicare R35, REVISION 3.1
ip -br addr                        # br0 con 10.68.0.222
lspci | grep -i ethernet           # due controller Realtek
lsblk | grep nvme                  # NVMe visibile
systemctl is-active nvfancontrol   # deve essere active
date                               # data corretta
docker images                      # immagine di diagnostica presente
docker ps                          # container jetson-diagnostics attivo
nvpmodel -q | head -1              # MODE_30W
```

Controlla anche che la ventola giri davvero sotto carico.

## 9. Se la Jetson non torna in rete

- Collega la console seriale per vedere dove si ferma l'avvio. La Jetson usa `ttyTCU0` e `ttyAMA0` a 115200 baud.
- Verifica che ARI si avvii comunque: nessuna app di avvio del PC dipende dalla Jetson, ma questo non è mai stato provato con la Jetson guasta.
- Se il problema è la rete, verifica la presenza del file `/etc/network/interfaces.d/interfaces` e del parametro `net.ifnames=0` in `extlinux.conf`.

## Riferimenti

- [Jetson Linux R35.3.1](https://developer.nvidia.com/embedded/jetson-linux-r3531): BSP e guida per sviluppatori NVIDIA. Il BSP standard è valido solo per la scheda di sviluppo NVIDIA.
