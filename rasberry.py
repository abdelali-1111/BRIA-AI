import time
import requests
import cv2
from gpiozero import DistanceSensor
from picamera2 import Picamera2

# Capteur ultrason
sensor = DistanceSensor(echo=24, trigger=23, max_distance=2)

# Caméra Picamera2
camera = Picamera2()
config = camera.create_preview_configuration(main={"format": "BGR888", "size": (640, 480)})
camera.configure(config)
camera.start()

# URL serveur
URL_COLAB = "https://diploma-babies-hop-evanescence.trycloudflare.com/upload"

SEUIL_DETECTION = 0.4

print("✅ Système prêt. Preview active...")

try:
    while True:
        # 📺 Récupérer une frame pour preview
        frame = camera.capture_array()

        # Afficher la preview
        cv2.imshow("Preview Camera", frame)

        # Mesure distance
        distance_actuelle = sensor.distance

        # Si objet détecté
        if distance_actuelle < SEUIL_DETECTION:
            print(f"📦 OBJET DÉTECTÉ à {distance_actuelle*100:.1f} cm !")

            time.sleep(1)

            nom_image = "capture_colis.jpg"

            # 📸 Capture image
            camera.capture_file(nom_image)
            print("📸 Photo capturée.")

            # 🚀 Envoi au serveur
            try:
                with open(nom_image, 'rb') as f:
                    fichiers = {'file': f}
                    reponse = requests.post(URL_COLAB, files=fichiers, timeout=15)

                if reponse.status_code == 200:
                    print("🚀 Envoyé avec succès à l'IA !")
                else:
                    print(f"❌ Erreur serveur : {reponse.status_code}")

            except Exception as e:
                print(f"⚠️ Erreur de connexion : {e}")

            print("⏳ Attente 10s...")
            time.sleep(10)

        # Quitter si on appuie sur "q"
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(0.05)

except KeyboardInterrupt:
    print("\n🛑 Arrêt utilisateur.")

finally:
    cv2.destroyAllWindows()
    camera.stop()
