import sys
import os
import streamlit as st
import requests


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from api.fetch_weather import get_weather   


API_URL = "http://127.0.0.1:8000"   



st.title("🌦️ WeatherApp")

if "user" not in st.session_state:
    st.session_state["user"] = None


def login_user(username, password):
    res = requests.post(f"{API_URL}/login", json={
        "username": username,
        "password": password
    })
    if res.status_code == 200:
        return res.json()
    return None


def register_user(username, password):
    res = requests.post(f"{API_URL}/register", json={
        "username": username,
        "password": password
    })
    return res.status_code == 200



if st.session_state["user"] is None:

    menu = st.radio("Izaberi opciju:", ["Login", "Register"])

    username = st.text_input("Username:")
    password = st.text_input("Password:", type="password")

    if menu == "Login":
        if st.button("Login"):
            user = login_user(username, password)
            if user:
                st.session_state["user"] = user
                st.success(f"Ulogovan kao {user['username']}")
                st.rerun()
            else:
                st.error("Pogrešan username ili password.")

    else:  
        if st.button("Registruj se"):
            if register_user(username, password):
                st.success("Registracija uspješna, sada se uloguj!")
            else:
                st.error("Username već postoji.")

    st.stop()



st.sidebar.title(f"👤 {st.session_state['user']['username']}")
page = st.sidebar.radio("Navigacija:", ["Pretraga vremena", "Moji gradovi", "Logout"])


if page == "Logout":
    st.session_state["user"] = None
    st.rerun()



if page == "Pretraga vremena":

    city = st.text_input("Unesite grad")

    if st.button("Prikaži vrijeme"):
        weather = get_weather(city)

        if "error" in weather:
            st.error(weather["error"])
        else:
            st.subheader(f"Vrijeme u {weather['city']}")
            icon_url = f"http://openweathermap.org/img/wn/{weather['icon']}@2x.png"
            st.image(icon_url, width=120)

            st.write(f"🌡️ Temp: {weather['temperature']} °C")
            st.write(f"⬆ Max: {weather['temp_max']} °C")
            st.write(f"⬇ Min: {weather['temp_min']} °C")
            st.write(f"💧 Vlažnost: {weather['humidity']} %")
            st.write(f"💨 Vjetar: {weather['wind_speed']} m/s")
            st.write(f"🌈 Stanje: {weather['condition']}")


if page == "Moji gradovi":
    st.info("Funkcija spremanja gradova stiže odmah kada dodamo Cities tabelu u backend!")
