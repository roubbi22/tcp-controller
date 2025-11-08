import streamlit as st
from streamlit_autorefresh import st_autorefresh

from app import server
import socket

def send_command_to_server(addr, command):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(addr)
        s.sendall(command.encode())
        s.close()
        return True, None
    except Exception as e:
        return False, str(e)

st.header("test")
st_autorefresh(interval=2000, key="refresh")

st.subheader("Connected Clients")
with server.lock:
    clients_list = list(server.clients.keys())

if clients_list:
    selected_client = st.selectbox("Choose a client", clients_list, format_func=lambda x: f"{x[0]}:{x[1]}")
else:
    selected_client = None
    st.write("No clients connected")

command = "INCREASE MOTOR true"

# In your Streamlit button handler:
if st.button("increase Motor"):
    if selected_client:
        ok, err = send_command_to_server(selected_client, command)
        if ok:
            st.success(f"Sent to {selected_client}: {command}")
        else:
            st.error(f"Send failed: {err}")