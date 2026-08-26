
'''
# code to find pixel co-ordinates of your screen .
import pyautogui 
import time

time.sleep(7)
print(pyautogui.size())
print(pyautogui.position())

'''
import numpy as np
import librosa
import os
import pickle
import speech_recognition as sr
import pyttsx3

# Initialize text-to-speech engine
engine = pyttsx3.init('sapi5')
engine.setProperty('rate', 150)

def speak(audio):
    engine.say(audio)
    engine.runAndWait()

# Load or save user voice profile
voice_profile_path = "user_voice_profile.pkl"

def extract_features(audio_path):
    """
    Extract MFCC (Mel-frequency cepstral coefficients) from the given audio file.
    """
    try:
        audio, sr = librosa.load(audio_path, sr=None)
        mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
        mfcc = np.mean(mfcc.T, axis=0)  # Average MFCC coefficients across frames
        return mfcc
    except Exception as e:
        print(f"Error in feature extraction: {e}")
        return None
    
def takeCommand():

    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...") 
        r.adjust_for_ambient_noise(source)

        audio = r.listen(source,phrase_time_limit=3)

    try:
      print("Recognizing...")
      query = r.recognize_google(audio, language= 'en-in')
      print(f"User said: {query}\n")       

    except Exception as e :
        print("Say that again please...")    
        return "None"
    return query


def save_voice_profile(features):
    """
    Save the extracted voice profile to a file.
    """
    with open(voice_profile_path, 'wb') as f:
        pickle.dump(features, f)

def load_voice_profile():
    """
    Load the saved voice profile.
    """
    if os.path.exists(voice_profile_path):
        with open(voice_profile_path, 'rb') as f:
            return pickle.load(f)
    return None

def match_voice(input_audio_path, stored_features):
    """
    Compare the MFCC features of the recorded audio with the stored voice profile.
    Returns True if they match, False otherwise.
    """
    input_features = extract_features(input_audio_path)
    if input_features is None or stored_features is None:
        return False

    # Compare the features using Euclidean distance
    distance = np.linalg.norm(input_features - stored_features)
    if distance < 10:  # Threshold for voice match
        return True
    return False

def register_voice():
    """
    Function to register the voice by recording a sample.
    """
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        speak("Please say a few words to register your voice.")

        audio = recognizer.listen(source)
    
    # Save the audio to a file for feature extraction
    with open('user_voice.wav', 'wb') as f:
        f.write(audio.get_wav_data())
    
    features = extract_features('user_voice.wav')
    if features is not None:
        save_voice_profile(features)
        speak("Voice registered successfully.")
    else:
        speak("Failed to register voice. Please try again.")

def authenticate_voice():
    """
    Function to authenticate the voice by comparing with stored features.
    """
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        speak("Please speak to authenticate yourself.")
        audio = recognizer.listen(source)

    # Save the audio to a file for feature extraction
    with open('user_voice_auth.wav', 'wb') as f:
        f.write(audio.get_wav_data())

    stored_features = load_voice_profile()
    if stored_features is None:
        speak("No registered voice profile found. Please register your voice first.")
        return False

    print("Matching voice...")
    if match_voice('user_voice_auth.wav', stored_features):
        speak("Voice authenticated successfully.")
        return True
    else:
        speak("Voice authentication failed.")
        return False


if __name__ == "__main__":
    # Check if user has registered their voice profile
    stored_features = load_voice_profile()

    if stored_features is None:
        speak("No voice profile found. Let's register your voice.")
        register_voice()

    # Main loop for voice assistant tasks
    while True:
        query = takeCommand().lower()
        if 'jarvis' in query:
            print("Yes sir")
            speak("Yes sir")

            # Voice authentication
            if authenticate_voice():
                # Proceed with normal functionality, after authentication
                print("Voice authenticated, proceeding with tasks.")
                # Put all other voice assistant functionality below (your existing code)
                # Example:
                if "open notepad" in query:
                    open_notepad()
                    speak("What should I type sir?")
                    message = takeCommand()
                    type_message(message)
                elif "close notepad" in query:
                    os.system("taskkill /f /im notepad.exe")
                # Other commands go here...
            else:
                speak("Authentication failed, please try again.")
                continue

        elif 'end' in query:
            speak("Goodbye sir!")
            exit()

        elif "register my voice" in query:
            register_voice()

