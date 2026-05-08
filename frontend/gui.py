import customtkinter as ctk
from frontend.styles import COLORS, FONTS, SETTINGS
from config import config
from PIL import Image, ImageTk
import os
import ctypes


class LokiGUI(ctk.CTk):
    def __init__(self, on_send_callback=None):
        super().__init__()
        self.on_send_callback = on_send_callback

        self.title("LOKI - Asistente Virtual")
        self.geometry("700x500")
        self.configure(fg_color=COLORS["background"])

        try:
            myappid = 'loki.asistente.v1'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except Exception:
            pass

        icon_path = os.path.join(os.path.dirname(__file__), "assets", "loki_icon.ico")
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                # Fallback for other platforms or if iconbitmap fails
                img = Image.open(icon_path)
                self.icon_photo = ImageTk.PhotoImage(img)
                self.after(200, lambda: self.iconphoto(True, self.icon_photo))

        self.user_prefs = config.get_user_preferences_data()
        self.intereses_lista = self.user_prefs.get("interests", [])

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.setup_sidebar()
        
        self.view_container = ctk.CTkFrame(self, fg_color="transparent")
        self.view_container.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.view_container.grid_columnconfigure(0, weight=1)
        self.view_container.grid_rowconfigure(0, weight=1)

        self.frames = {}
        self.setup_views()
        
        self.show_view("chat")

    def setup_sidebar(self):
        """Barra de navegación lateral"""
        self.sidebar = ctk.CTkFrame(self, fg_color=COLORS["sidebar"], width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        logo_path = os.path.join(os.path.dirname(__file__), "assets", "loki_logo_no_bg.PNG")
        if os.path.exists(logo_path):
            self.logo_img = ctk.CTkImage(
                light_image=Image.open(logo_path),
                dark_image=Image.open(logo_path),
                size=(140, 140)
            )
            ctk.CTkLabel(self.sidebar, image=self.logo_img, text="").pack(pady=20)
        else:
            ctk.CTkLabel(self.sidebar, text="LOKI", font=FONTS["title"], text_color=COLORS["accent"]).pack(pady=30)

        nav_items = [
            ("Chat Principal", "chat"),
            ("Telemetría", "telemetry"),
            ("Configuración", "config")
        ]

        self.sidebar_buttons = {}
        for text, view_id in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, text=text, fg_color="transparent", 
                anchor="w", hover_color=COLORS["border"],
                height=40, font=FONTS["main"],
                command=lambda v=view_id: self.show_view(v)
            )
            btn.pack(fill="x", padx=10, pady=5)
            self.sidebar_buttons[view_id] = btn

    def setup_views(self):
        """Inicializa las tres vistas principales"""
        
        chat_f = ctk.CTkFrame(self.view_container, fg_color="transparent")
        chat_f.grid_columnconfigure(0, weight=1)
        chat_f.grid_rowconfigure(0, weight=1)
        
        self.terminal = ctk.CTkTextbox(
            chat_f, fg_color=COLORS["container"], border_color=COLORS["border"],
            border_width=SETTINGS["border_width"], font=FONTS["terminal"]
        )
        self.terminal.grid(row=0, column=0, sticky="nsew", pady=(0, 15))
        
        self.terminal.insert("0.0", ">>> Iniciando los sistemas de Loki...\n")
        self.terminal.configure(state="disabled")
        
        input_area = ctk.CTkFrame(chat_f, fg_color="transparent")
        input_area.grid(row=1, column=0, sticky="ew")
        input_area.grid_columnconfigure(0, weight=1)
        
        self.cmd_input = ctk.CTkEntry(input_area, placeholder_text="Habla con Loki...", height=45)
        self.cmd_input.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.send_btn = ctk.CTkButton(input_area, text="Enviar", width=80, height=45, fg_color=COLORS["accent"], text_color="#000", command=self.on_send_click)
        self.send_btn.grid(row=0, column=1)
        self.frames["chat"] = chat_f

    def set_input_state(self, state):
        """Habilita o deshabilita la entrada de texto y el botón de enviar"""
        self.cmd_input.configure(state=state)
        self.send_btn.configure(state=state)
        if state == "normal":
            self.cmd_input.focus()

        tele_f = ctk.CTkFrame(self.view_container, fg_color=COLORS["container"])
        ctk.CTkLabel(tele_f, text="MODULO DE TELEMETRÍA", font=FONTS["title"]).pack(pady=50)
        ctk.CTkLabel(tele_f, text="[ UNDER CONSTRUCTION ]", text_color=COLORS["accent"]).pack()
        self.frames["telemetry"] = tele_f

        conf_f = ctk.CTkScrollableFrame(self.view_container, fg_color="transparent")
        self.setup_config_ui(conf_f)
        self.frames["config"] = conf_f

    def setup_config_ui(self, parent):
        """Estructura CRUD de la configuración"""
        ctk.CTkLabel(parent, text="PREFERENCIAS", font=FONTS["title"]).pack(pady=(0, 20))

        self.agent_entry = self.create_field(parent, "Nombre del Agente:", self.user_prefs.get("agentName"))
        self.user_entry = self.create_field(parent, "Nombre de Usuario:", self.user_prefs.get("userName"))
        
        ctk.CTkLabel(parent, text="País:", font=FONTS["main"]).pack(pady=(10,0))
        self.country_menu = ctk.CTkOptionMenu(
            parent, 
            values=["República Dominicana", "España", "USA", "México"], 
            fg_color=COLORS["container"]
        )
        self.country_menu.set(self.user_prefs.get("location_context", "República Dominicana"))
        self.country_menu.pack(pady=5)

        ctk.CTkLabel(parent, text="Gestión de Intereses:", font=FONTS["main"]).pack(pady=(20, 0))
        
        int_input_frame = ctk.CTkFrame(parent, fg_color="transparent")
        int_input_frame.pack(fill="x", padx=50, pady=10)
        
        self.int_entry = ctk.CTkEntry(int_input_frame, placeholder_text="Añadir interés...")
        self.int_entry.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        ctk.CTkButton(int_input_frame, text="+", width=40, fg_color=COLORS["accent"], text_color="#000", command=self.add_interest).pack(side="right")

        self.int_display = ctk.CTkScrollableFrame(parent, height=180, fg_color=COLORS["container"])
        self.int_display.pack(fill="x", padx=50, pady=10)
        
        self.render_interests()

        ctk.CTkButton(parent, text="GUARDAR PREFERENCIAS", fg_color=COLORS["accent"], text_color="#000", height=40, command=self.save_all).pack(pady=20)

    def terminal_msg(self, msg):
        self.terminal.configure(state="normal") 
        self.terminal.insert("end", f"\n>>> {msg}\n")
        self.terminal.configure(state="disabled") 
        self.terminal.see("end")

    def create_field(self, parent, label, initial_value=""):
        ctk.CTkLabel(parent, text=label, font=FONTS["main"]).pack(pady=(10, 0))
        entry = ctk.CTkEntry(parent, width=300)
        entry.insert(0, initial_value if initial_value else "")
        entry.pack(pady=5)
        return entry

    def add_interest(self):
        val = self.int_entry.get().strip()
        if val and val not in self.intereses_lista:
            self.intereses_lista.append(val)
            self.render_interests()
            self.int_entry.delete(0, "end")

    def render_interests(self):
        for w in self.int_display.winfo_children(): w.destroy()
        for i, item in enumerate(self.intereses_lista):
            row = ctk.CTkFrame(self.int_display, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=f"• {item}").pack(side="left", padx=10)
            ctk.CTkButton(row, text="Eliminar", width=60, height=20, fg_color=COLORS["danger"], command=lambda idx=i: self.remove_interest(idx)).pack(side="right", padx=5)
            ctk.CTkButton(row, text="Editar", width=60, height=20, fg_color=COLORS["border"], command=lambda idx=i, v=item: self.edit_interest(idx, v)).pack(side="right", padx=5)

    def remove_interest(self, idx):
        self.intereses_lista.pop(idx)
        self.render_interests()

    def edit_interest(self, idx, val):
        self.int_entry.delete(0, "end")
        self.int_entry.insert(0, val)
        self.remove_interest(idx)

    def show_view(self, view_id):
        """Muestra la vista seleccionada y oculta las demás"""
        for name, frame in self.frames.items():
            if name == view_id:
                frame.grid(row=0, column=0, sticky="nsew")
                if name in self.sidebar_buttons:
                    self.sidebar_buttons[name].configure(fg_color=COLORS["secondary"], text_color="#000")
            else:
                frame.grid_forget()
                if name in self.sidebar_buttons:
                    self.sidebar_buttons[name].configure(fg_color="transparent", text_color=COLORS["text"])

    def save_all(self):
        new_data = {
            "agentName": self.agent_entry.get(),
            "userName": self.user_entry.get(),
            "location_context": self.country_menu.get(),
            "education_level": self.user_prefs.get("education_level", "Universitario"),
            "interests": self.intereses_lista
        }
        
        if config.save_user_preferences(new_data):
            self.user_prefs = new_data
            print("Configuración guardada exitosamente.")
        else:
            print("Error al guardar la configuración.")

    def on_send_click(self):
        text = self.cmd_input.get().strip()
        if text:
            self.cmd_input.delete(0, "end")
            self.terminal_msg(f"Usuario: {text}")
            
            if self.on_send_callback:
                self.on_send_callback(text)

if __name__ == "__main__":
    app = LokiGUI()
    app.mainloop()