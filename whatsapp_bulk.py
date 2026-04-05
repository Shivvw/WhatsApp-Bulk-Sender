import time
import webbrowser
import pyautogui  
import pyperclip   
import random
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime
import win32clipboard   
from io import BytesIO
from PIL import Image 
import os
import re
import csv # Replaced pandas with the built-in lightweight csv module

# Fail-Safe: Slam mouse to top-left corner to kill script
pyautogui.FAILSAFE = True

def copy_image_to_clipboard(image_path):
    try:
        image = Image.open(image_path)
        output = BytesIO()
        image.convert("RGB").save(output, "BMP")
        data = output.getvalue()[14:] 
        output.close()

        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()
        return True
    except Exception as e:
        print(f"Error copying image: {e}")
        return False

def spin_text(text):
    """
    Finds patterns like {Hi|Hello|Hey} and picks one randomly to make messages unique.
    """
    pattern = r'\{([^{}]*)\}'
    
    def replace(match):
        options = match.group(1).split('|')
        return random.choice(options)
        
    while re.search(pattern, text):
        text = re.sub(pattern, replace, text)
        
    return text

class WhatsAppSmartSenderUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Art Hub Creations - Smart Caption Sender")
        self.root.geometry("450x620") 
        
        try:
            # Note: This logo will only show on your computer unless you bundle it with PyInstaller!
            logo_img = tk.PhotoImage(file=r"D:\Programming\Python\arthub_logo.png")
            self.root.iconphoto(False, logo_img)
        except Exception as e:
            print(f"Could not load logo: {e}")
        
        self.csv_path = ""
        self.image_path = ""
        self.is_running = False 

        # --- UI Design ---
        tk.Label(root, text="Bulk Message Sender", font=("Arial", 12, "bold")).pack(pady=5)
        tk.Label(root, text="⚠️ Ensure WhatsApp Desktop/Web is OPEN and LOGGED IN.",font=("Arial", 8), fg="red").pack(pady=2)
        
        # 1. CSV Upload
        self.lbl_csv = tk.Label(root, text="1. Upload contacts.csv (Only needs 'Phone' column)", fg="gray")
        self.lbl_csv.pack(pady=5)
        tk.Button(root, text="📁 Select CSV", command=self.upload_csv, width=20).pack()
        
        # 2. Image Upload (Optional)
        self.lbl_image = tk.Label(root, text="2. Upload Promo Image (Optional)", fg="gray")
        self.lbl_image.pack(pady=10)
        tk.Button(root, text="🖼️ Select Image", command=self.upload_image, width=20).pack()

        # 3. Message Box
        tk.Label(root, text="3. Type your Message/Caption:\n(Use {Hi|Hello} for random words!)", fg="black").pack(pady=5)
        self.txt_message = tk.Text(root, height=5, width=40, font=("Arial", 10))
        self.txt_message.pack()
        
        # 4. Platform Selection
        tk.Label(root, text="4. Choose Sending Platform:", fg="black").pack(pady=5)
        self.platform_var = tk.StringVar(value="desktop") # Default to desktop
        
        frame_platform = tk.Frame(root)
        frame_platform.pack(pady=5)
        
        tk.Radiobutton(frame_platform, text="🖥️ Desktop App", variable=self.platform_var, value="desktop").pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(frame_platform, text="🌐 Web Browser", variable=self.platform_var, value="web").pack(side=tk.LEFT, padx=10)

        # 5. Action Buttons
        self.btn_send = tk.Button(root, text="🚀 Start Sending", command=self.run_automation, 
                                  width=25, bg="#25D366", fg="white", font=("Arial", 10, "bold"), state=tk.DISABLED)
        self.btn_send.pack(pady=5)

        self.btn_stop = tk.Button(root, text="🛑 Stop Sending", command=self.stop_automation, 
                                  width=25, bg="#FF3B30", fg="white", font=("Arial", 10, "bold"), state=tk.DISABLED)
        self.btn_stop.pack(pady=5)
        
        # Live Status
        self.lbl_status = tk.Label(root, text="Status: Waiting to start...", font=("Arial", 9, "bold"), fg="blue")
        self.lbl_status.pack()

        tk.Label(root, text="Developed by Shiv ❤️", font=("Arial", 7,"bold"), fg="Red").pack(side=tk.BOTTOM, pady=5)

    def upload_csv(self):
        self.csv_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if self.csv_path:
            self.lbl_csv.config(text=f"✅ CSV: {os.path.basename(self.csv_path)}", fg="green")
            self.btn_send.config(state=tk.NORMAL)

    def upload_image(self):
        self.image_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if self.image_path:
            self.lbl_image.config(text=f"✅ Image: {os.path.basename(self.image_path)}", fg="green")

    def log_status(self, message):
        with open("sent_log.txt", "a", encoding="utf-8") as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")

    def update_status(self, text):
        self.lbl_status.config(text=f"Status: {text}")
        self.root.update() 

    def wait_and_update(self, seconds):
        end_time = time.time() + seconds
        while time.time() < end_time:
            if not self.is_running:
                break
            self.root.update()
            time.sleep(0.1)

    def stop_automation(self):
        self.is_running = False
        self.update_status("Stopping... Please wait.")

    def run_automation(self):
        platform = self.platform_var.get()
        platform_name = "Desktop App" if platform == "desktop" else "Web Browser"
        
        if not messagebox.askyesno("Confirm", f"Ensure WhatsApp {platform_name} is ACTIVE.\n\nStart sending?"):
            return

        # --- NEW LIGHTWEIGHT CSV READER ---
        contacts = []
        try:
            self.update_status("Reading CSV file...")
            with open(self.csv_path, mode='r', encoding='utf-8-sig') as file:
                csv_reader = csv.reader(file)
                # Skip the header row
                next(csv_reader, None) 
                for row in csv_reader:
                    if row and row[0].strip(): # Make sure the row isn't blank
                        contacts.append(row[0].strip())
        except Exception as e:
            messagebox.showerror("Error", f"CSV Error: {e}")
            self.update_status("Error loading CSV.")
            return
        # ----------------------------------

        global_message = self.txt_message.get("1.0", tk.END).strip()
        global_image = self.image_path
        
        self.is_running = True
        self.btn_send.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        
        self.update_status("Starting in 3 seconds...")
        self.wait_and_update(3) 

        # --- UPDATED LOOP FOR LIST INSTEAD OF DATAFRAME ---
        for index, raw_phone in enumerate(contacts):
            if not self.is_running:
                self.log_status("PROCESS STOPPED BY USER.")
                self.update_status("Stopped by user.")
                break

            # --- PHONE NUMBER CLEANING LOGIC ---
            clean_phone = re.sub(r'[^\d+]', '', raw_phone)
            if clean_phone.startswith('0'):
                clean_phone = clean_phone.lstrip('0')
            if len(clean_phone) == 10 and not clean_phone.startswith('+'):
                clean_phone = '+91' + clean_phone
            elif not clean_phone.startswith('+'):
                clean_phone = '+' + clean_phone
            
            phone_number = clean_phone
            # -----------------------------------

            self.update_status(f"Opening {platform_name} chat for {phone_number}...")
            
            # --- PLATFORM SELECTION LOGIC ---
            if platform == "desktop":
                url = f"whatsapp://send?phone={phone_number}"
            else:
                url = f"https://web.whatsapp.com/send?phone={phone_number}"
                
            webbrowser.open(url)
            
            # 1. Randomize chat loading time
            load_time = random.uniform(10, 16) if platform == "web" else random.uniform(8, 14)
            self.wait_and_update(load_time) 
            if not self.is_running: break

            if global_image:
                self.update_status("Pasting image...")
                if copy_image_to_clipboard(global_image):
                    pyautogui.hotkey('ctrl', 'v')
                    
                    # 2. Randomize image preview wait time
                    preview_wait = random.uniform(3, 5)
                    self.update_status(f"Waiting for image preview ({int(preview_wait)}s)...")
                    self.wait_and_update(preview_wait) 
                    if not self.is_running: break
                    
                    if global_message:
                        self.update_status("Pasting caption...")
                        spun_message = spin_text(global_message)
                        pyperclip.copy(spun_message)
                        
                        # Micro-delay before pasting
                        self.wait_and_update(random.uniform(0.5, 1.5))
                        pyautogui.hotkey('ctrl', 'v')
                        
                        # 3. Simulate "reading/typing" time based on message length
                        read_time = min(len(global_message) * 0.05, 10) 
                        self.wait_and_update(random.uniform(1.5, 2.5) + read_time) 
                        if not self.is_running: break
                        
                    self.update_status("Sending message...")
                    self.wait_and_update(random.uniform(0.5, 1.5)) 
                    pyautogui.press('enter')
                    self.wait_and_update(random.uniform(1, 2)) 
                    
            elif global_message:
                self.update_status("Pasting text message...")
                spun_message = spin_text(global_message)
                pyperclip.copy(spun_message)
                
                self.wait_and_update(random.uniform(0.5, 1.5))
                pyautogui.hotkey('ctrl', 'v') 
                
                read_time = min(len(global_message) * 0.05, 10) 
                self.wait_and_update(random.uniform(1.5, 2.5) + read_time)
                if not self.is_running: break
                
                self.update_status("Sending message...")
                self.wait_and_update(random.uniform(0.5, 1.5))
                pyautogui.press('enter')
            
            self.log_status(f"SUCCESS: {phone_number} via {platform_name}")

            # 4. Massive, randomized wait times between messages
            wait_time = random.uniform(35, 85) 
            self.update_status(f"Cooling down for {int(wait_time)} seconds...")
            self.wait_and_update(wait_time)

        self.btn_send.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED)
        
        if self.is_running:
            self.update_status("Completed!")
            messagebox.showinfo("Done", "Completed! Check sent_log.txt.")
        else:
            messagebox.showinfo("Stopped", "Sending process stopped.")

if __name__ == "__main__":
    root = tk.Tk()
    app = WhatsAppSmartSenderUI(root)
    root.mainloop()