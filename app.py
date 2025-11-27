import sys
import os
import streamlit as st
import requests
import sqlite3


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from api.fetch_weather import get_weather   


API_URL = "http://127.0.0.1:8001"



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


def init_db():
    conn = sqlite3.connect("gradovi.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS Cities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT NOT NULL,
            name TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def spremi_grad(user, grad_ime):
    conn = sqlite3.connect("gradovi.db")
    c = conn.cursor()
    c.execute("INSERT INTO Cities (user, name) VALUES (?, ?)", (user, grad_ime))
    conn.commit()
    conn.close()


def dohvati_gradove(user):
    conn = sqlite3.connect("gradovi.db")
    c = conn.cursor()
    c.execute("SELECT name FROM Cities WHERE user=?", (user,))
    gradovi = c.fetchall()
    conn.close()
    return [g[0] for g in gradovi]



init_db()

if page == "Moji gradovi":
    st.header("Dodaj novi grad")


    novi_grad = st.text_input("Unesi ime grada:")
    if st.button("Spremi grad"):
        if novi_grad.strip() != "":
            spremi_grad(st.session_state['user']['username'], novi_grad.strip())
            st.success(f"Grad '{novi_grad}' je uspješno spremljen!")
        else:
            st.error("Molimo unesite ime grada!")

    st.subheader("Vaši spremljeni gradovi")
    gradovi = dohvati_gradove(st.session_state['user']['username'])

    if gradovi:

        for grad in gradovi:
            if st.button(f"Prikaži vrijeme za {grad}"):
                weather = get_weather(grad)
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
    else:
        st.info("Još nemate spremljenih gradova.")
