import face_recognition
import cv2
import os
import pyttsx3
import threading
import speech_recognition as sr
from time import sleep

# ---------------------- TEXT TO SPEECH (NON-BLOCKING) ----------------------

engine = pyttsx3.init()

def speak(text):
    def _speak():
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=_speak).start()


# ---------------------- FACE RECOGNITION MODULE ----------------------

def recognize_voter():
    print("=== Loading known faces ===")
    known_encodings = []
    known_names = []

    # Load known voter images
    for file in os.listdir("voters"):
        path = f"voters/{file}"
        print("Loading:", path)

        image = face_recognition.load_image_file(path)
        encodings = face_recognition.face_encodings(image)

        if len(encodings) == 0:
            print("❌ No face found in", file)
            continue

        print("✔ Face encoded:", file)
        known_encodings.append(encodings[0])
        known_names.append(file.split(".")[0])

    if len(known_encodings) == 0:
        speak("No valid registered voter images found.")
        print("❌ No encodable faces in voters folder.")
        exit()

    # Open webcam with CAP_DSHOW for Windows stability
    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    speak("Please look at the camera for face verification")

    attempts = 0

    while attempts < 200:     # approx. 8–10 seconds
        ret, frame = cam.read()

        if not ret:
            print("❌ Could not read camera frame")
            attempts += 1
            continue

        cv2.imshow("Face Verification", frame)
        cv2.waitKey(1)
        print(f"Scanning frame... ({attempts})")

        face_encodings = face_recognition.face_encodings(frame)

        if len(face_encodings) == 0:
            print("⚠ No face detected in this frame")
        else:
            print("✔ Face detected")
            for face in face_encodings:
                matches = face_recognition.compare_faces(known_encodings, face)

                if True in matches:
                    index = matches.index(True)
                    name = known_names[index]
                    print("✔ MATCH FOUND:", name)

                    cam.release()
                    cv2.destroyAllWindows()
                    return name

        attempts += 1

    cam.release()
    cv2.destroyAllWindows()
    speak("Unable to recognize your face. Please try again.")
    print("❌ Face recognition timeout")
    exit()


# ---------------------- VOICE RECOGNITION MODULE ----------------------

def get_vote():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        speak("Listening for your vote")
        print("Listening...")
        audio = r.listen(source)

    try:
        text = r.recognize_google(audio).lower()
        print("You said:", text)
        return text
    except:
        print("❌ Could not understand voice")
        return ""


# ---------------------- MAIN PROGRAM ----------------------

print("=== Program Started ===")
speak("Welcome to the smart voting system designed for physically impaired users")
sleep(1)

print("=== Calling recognize_voter() ===")
voter = recognize_voter()
print("=== Face Recognition Completed ===")

speak(f"Voter {voter} authenticated successfully")

# Prevent duplicate voting
if voter in open("voted.txt").read():
    speak("You have already voted")
    exit()

speak("The candidates are Candidate One and Candidate Two. Please speak your vote now.")

vote = get_vote()

if "one" in vote:
    os.system("vote_logic.exe CandidateOne")
    speak("Your vote for Candidate One has been recorded")

elif "two" in vote:
    os.system("vote_logic.exe CandidateTwo")
    speak("Your vote for Candidate Two has been recorded")

else:
    speak("Invalid vote detected")
    print("❌ Invalid voice command")
    exit()

# Mark voter as already voted
with open("voted.txt", "a") as f:
    f.write(voter + "\n")

speak("Thank you for voting")
print("=== Voting Completed Successfully ===")
