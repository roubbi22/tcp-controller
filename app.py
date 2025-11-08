import socket
import threading
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import queue

HOST = "0.0.0.0"
PORT = 65433

# === Server Manager Singleton ===
class TCPServerManager:
    def __init__(self):
        self.clients = {}
        self.messages = queue.Queue()
        self.lock = threading.Lock()
        self.running = False

    def start_server(self):
        if self.running:
            return
        self.running = True
        threading.Thread(target=self._run_server, daemon=True).start()

    def _run_server(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        self.messages.put(f"Server started on {HOST}:{PORT}")
        while True:
            conn, addr = server.accept()
            self.messages.put(f"New connection from {addr}")
            with self.lock:
                self.clients[addr] = conn
            threading.Thread(target=self._handle_client, args=(conn, addr), daemon=True).start()

    def _handle_client(self, conn, addr):
        with conn:
            try:
                while True:
                    data = conn.recv(1024)
                    if not data:
                        break
                    msg = data.decode().strip()
                    self.messages.put(f"Received from {addr}: {msg}")
                    conn.sendall(f"Echo: {msg}\n".encode())
            except Exception as e:
                self.messages.put(f"Error with {addr}: {e}")
            finally:
                with self.lock:
                    if addr in self.clients:
                        del self.clients[addr]
                self.messages.put(f"Disconnected: {addr}")

    def clear_disconnected_clients(self):
        """Remove clients with closed connections"""
        with self.lock:
            disconnected = []
            for addr, conn in self.clients.items():
                try:
                    # Try to send a small test message to check if connection is alive
                    conn.settimeout(0.1)
                    conn.send(b'')  # Empty message to test connection
                except:
                    disconnected.append(addr)
                finally:
                    conn.settimeout(None)
            
            for addr in disconnected:
                try:
                    self.clients[addr].close()
                except:
                    pass
                del self.clients[addr]
                self.messages.put(f"Removed disconnected client: {addr}")
    
    def get_client_count(self):
        """Get current number of connected clients"""
        with self.lock:
            return len(self.clients)

# === Ensure one instance across reruns ===
@st.cache_resource
def get_server_manager():
    return TCPServerManager()

server = get_server_manager()
server.start_server()

# === Streamlit UI ===
st.title("Profilprojekt Intelligente Mobilität")
st_autorefresh(interval=2000, key="refresh")

st.subheader("Verbundene Fahrzeuge")

# Manual refresh and cleanup controls
col1, col2, col3 = st.columns([2, 1, 1])
with col2:
    if st.button("🔄 Refresh", help="Scan for new devices"):
        st.rerun()

with col3:
    if st.button("🧹 Clean Up", help="Remove disconnected devices"):
        # Test each connection and remove dead ones
        with server.lock:
            disconnected = []
            for addr, conn in list(server.clients.items()):
                try:
                    # Try to send a small test message to check if connection is alive
                    original_timeout = conn.gettimeout()
                    conn.settimeout(0.5)  # 500ms timeout for test
                    conn.send(b'PING\n')  # Send a small test message
                    conn.settimeout(original_timeout)  # Reset timeout
                except:
                    # Connection is dead, mark for removal
                    disconnected.append(addr)
            
            # Remove disconnected clients
            for addr in disconnected:
                try:
                    server.clients[addr].close()
                except:
                    pass
                del server.clients[addr]
                server.messages.put(f"Removed disconnected client: {addr}")
        
        if disconnected:
            st.success(f"Removed {len(disconnected)} disconnected device(s)")
        else:
            st.info("All devices are still connected")
        st.rerun()

# Display connected clients
with server.lock:
    clients_list = list(server.clients.keys())

# Show connection status
client_count = len(clients_list)
st.info(f"Connected devices: {client_count}")

if clients_list:
    selected_client = st.selectbox("Fahrzeug-IP auswählen", clients_list, format_func=lambda x: f"{x[0]}:{x[1]}")
else:
    selected_client = None
    st.write("Keine Fahrzeuge verbunden")

# selected_object = st.selectbox("Getränk", ("Wasser", "Cola", "Spezi", "Apfelschorle"), index=None, placeholder="Bitte Auswahl treffen")

if selected_client:
    st.subheader("Motor Control")
    
    col1, col2, col3 = st.columns(3)
    
    # STOP command
    if col1.button("STOP", type="primary"):
        try:
            with server.lock:
                server.clients[selected_client].sendall("STOP".encode())
            st.success("Motor stopped")
        except Exception as e:
            st.error(f"STOP command failed: {e}")
    
    # SPEED_UP command  
    if col2.button("SPEED UP", type="secondary"):
        try:
            with server.lock:
                server.clients[selected_client].sendall("SPEED_UP".encode())
            st.success("Speed increased by 10%")
        except Exception as e:
            st.error(f"SPEED_UP command failed: {e}")
    
    # SPEED_DOWN command
    if col3.button("SPEED DOWN", type="secondary"):
        try:
            with server.lock:
                server.clients[selected_client].sendall("SPEED_DOWN".encode())
            st.success("Speed decreased by 10%")
        except Exception as e:
            st.error(f"SPEED_DOWN command failed: {e}")

    # st.subheader("Transport Task")
    # if st.button("Send Transport Task"):
    #     try:
    #         with server.lock:
    #             server.clients[selected_client].sendall(("TRANSPORT_TASK 1").encode())
    #         st.success(f"{selected_object} wird zugestellt")
    #     except Exception as e:
    #         st.error(f"Send failed: {e}")


