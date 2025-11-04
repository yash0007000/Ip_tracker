import tkinter as tk
from tkinter import scrolledtext, messagebox
import requests
import subprocess
import platform
import threading
import socket
from datetime import datetime

class IPLookupTool:
    def __init__(self, root):
        self.root = root
        self.root.title("IP Address Lookup Tool")
        self.root.geometry("800x600")
        
        # IP Entry
        tk.Label(root, text="Enter IP Address:", font=("Arial", 12)).pack(pady=10)
        self.ip_entry = tk.Entry(root, width=20, font=("Arial", 12))
        self.ip_entry.pack()
        self.ip_entry.insert(0, "Enter IP here...")
        
        # Buttons
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Lookup IP Details", command=self.lookup_ip, bg="#4CAF50", fg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Ping IP", command=self.ping_ip, bg="#2196F3", fg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Check Open Ports", command=self.check_ports, bg="#FF9800", fg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Clear", command=self.clear_output, bg="#f44336", fg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # Output Area
        self.output = scrolledtext.ScrolledText(root, width=90, height=30, font=("Consolas", 10))
        self.output.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        
        # Bind Enter key to lookup
        self.root.bind('<Return>', lambda event: self.lookup_ip())
    
    def lookup_ip(self):
        ip = self.ip_entry.get().strip()
        if ip == "Enter IP here..." or not ip:
            messagebox.showerror("Error", "Please enter a valid IP address.")
            return
        
        # Validate IP (basic)
        try:
            socket.inet_aton(ip)
        except socket.error:
            messagebox.showerror("Error", "Invalid IP address format.")
            return
        
        # Run in thread to avoid GUI freeze
        threading.Thread(target=self._fetch_ip_details, args=(ip,), daemon=True).start()
    
    def _fetch_ip_details(self, ip):
        self.output.insert(tk.END, f"\n--- IP Lookup for {ip} ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) ---\n")
        try:
            # Use free ip-api.com API
            response = requests.get(f"http://ip-api.com/json/{ip}", timeout=10)
            data = response.json()
            
            if data['status'] == 'success':
                self.output.insert(tk.END, f"Status: {data['status']}\n")
                self.output.insert(tk.END, f"IP: {data['query']}\n")
                self.output.insert(tk.END, f"ISP: {data.get('isp', 'N/A')}\n")
                self.output.insert(tk.END, f"Organization: {data.get('org', 'N/A')}\n")
                self.output.insert(tk.END, f"AS Number: {data.get('as', 'N/A')}\n")
                self.output.insert(tk.END, f"Country: {data.get('country', 'N/A')} ({data.get('countryCode', 'N/A')})\n")
                self.output.insert(tk.END, f"Region: {data.get('regionName', 'N/A')} ({data.get('region', 'N/A')})\n")
                self.output.insert(tk.END, f"City: {data.get('city', 'N/A')}\n")
                self.output.insert(tk.END, f"ZIP: {data.get('zip', 'N/A')}\n")
                self.output.insert(tk.END, f"Latitude: {data.get('lat', 'N/A')}\n")
                self.output.insert(tk.END, f"Longitude: {data.get('lon', 'N/A')}\n")
                self.output.insert(tk.END, f"Timezone: {data.get('timezone', 'N/A')}\n")
                self.output.insert(tk.END, f"Mobile: {'Yes' if data.get('mobile', False) else 'No'}\n")
                self.output.insert(tk.END, f"Proxy: {'Yes' if data.get('proxy', False) else 'No'}\n")
                self.output.insert(tk.END, f"Hosting: {'Yes' if data.get('hosting', False) else 'No'}\n")
            else:
                self.output.insert(tk.END, f"Error: {data.get('message', 'Unknown error')}\n")
        except Exception as e:
            self.output.insert(tk.END, f"Error fetching details: {str(e)}\n")
        
        self.output.see(tk.END)
        self.output.update()
    
    def ping_ip(self):
        ip = self.ip_entry.get().strip()
        if ip == "Enter IP here..." or not ip:
            messagebox.showerror("Error", "Please enter a valid IP address.")
            return
        
        self.output.insert(tk.END, f"\n--- Ping Results for {ip} ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) ---\n")
        
        def ping_thread():
            param = "-n" if platform.system().lower() == "windows" else "-c"
            command = ["ping", param, "4", ip]  # 4 pings
            try:
                result = subprocess.run(command, capture_output=True, text=True, timeout=20)
                self.output.insert(tk.END, result.stdout)
                if result.returncode != 0:
                    self.output.insert(tk.END, f"\nPing failed with return code: {result.returncode}\n")
            except subprocess.TimeoutExpired:
                self.output.insert(tk.END, "Ping timed out after 20 seconds.\n")
            except Exception as e:
                self.output.insert(tk.END, f"Ping error: {str(e)}\n")
            
            self.output.see(tk.END)
            self.output.update()
        
        threading.Thread(target=ping_thread, daemon=True).start()
    
    def check_ports(self):
        ip = self.ip_entry.get().strip()
        if ip == "Enter IP here..." or not ip:
            messagebox.showerror("Error", "Please enter a valid IP address.")
            return
        
        common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3389]  # FTP, SSH, Telnet, SMTP, DNS, HTTP, POP3, IMAP, HTTPS, IMAPS, POP3S, RDP
        
        self.output.insert(tk.END, f"\n--- Open Port Scan for {ip} ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) ---\n")
        self.output.insert(tk.END, "Scanning common ports... (This may take a moment)\n")
        
        def scan_thread():
            open_ports = []
            for port in common_ports:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((ip, port))
                if result == 0:
                    open_ports.append(port)
                sock.close()
            
            if open_ports:
                self.output.insert(tk.END, f"Open ports: {', '.join(map(str, open_ports))}\n")
            else:
                self.output.insert(tk.END, "No common open ports detected.\n")
            
            self.output.see(tk.END)
            self.output.update()
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def clear_output(self):
        self.output.delete(1.0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = IPLookupTool(root)
    root.mainloop()